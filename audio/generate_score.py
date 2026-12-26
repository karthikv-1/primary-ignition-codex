"""Primary Ignition. Continuous stereo synthesis at film time, no sample library."""
import json
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR=48000
rng=np.random.default_rng(11771)
master=np.zeros((140*SR,2),np.float32)
TAU=np.pi*2

def ramp(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)

def axis(length):
    return np.arange(round(SR*length))/SR

def put(at,y,gain,attack=.03,release=.25,pan=0):
    i=round(at*SR)
    a=y[:len(master)-i]*gain
    n=min(len(a),round(attack*SR))
    a[:n]*=ramp(np.arange(n)/n)
    n=min(len(a),round(release*SR))
    a[-n:]*=ramp(np.arange(n)[::-1]/n)
    master[i:i+len(a),0]+=a*np.sqrt(.5-.48*pan)
    master[i:i+len(a),1]+=a*np.sqrt(.5+.48*pan)

def band(t,lo,hi):
    sos=signal.butter(3,[lo,hi],fs=SR,btype='band',output='sos')
    a=signal.sosfilt(sos,rng.standard_normal(len(t)))
    return a/a.std()

def rumble(start,end,lo,hi,gain,attack,release):
    t=axis(end-start)
    for side in (-1,1):
        n=band(t,lo,hi)*(.8+.18*np.sin(t*2.6+side)+.09*np.sin(t*6.9))
        put(start,n,gain,attack,release,side)

def hit(at,power):
    t=axis(4)
    phase=TAU*(30*t+7*(1-np.exp(-t*17)))
    y=np.sin(phase)+.36*np.sin(2*phase)+.15*np.sin(3*phase)
    put(at,y*np.exp(-t*1.48),power,.004)
    put(at,band(t,53,890)*np.exp(-t*4),power*.29,.003)

# Suspended open fifths with moving upper partials and independent stereo beating.
for k,hz in enumerate([52.36,78.51,104.78,157,235.4,313.8,471.2,631.1]):
    t=axis(18.4)
    for side in [-1,1]:
        y=np.sin(TAU*(hz+side*.126)*t+.28*np.sin(.82*t+k))
        put(0,y*(.65+.28*np.sin(.7*t+.8*k)),.133/(1+.29*k),2+.51*k,7,side)
rumble(0,14,260,2140,.012,4,5)
for k in [1,2,3,5,8,13]:
    t=axis(41.8)
    put(10.8,np.sin(TAU*35*k*t+.26*np.sin(t*2.7*k)),.233/k,2.25,4.3)
rumble(10.96,37,40,186,.098,2,4)
for j,at in enumerate([11.6,13.8,16.14,19.66,21.39,23.9,26.1,31.3,34.75]):
    t=axis(2.33)-1.12
    d=np.sqrt(.044+t*t)
    y=band(t,182,1650)+np.sin(TAU*(147*t-62*d))
    put(at-1.12,y/(1+9*d*d),.174,.34,.49,(-1)**j*np.tanh(5*t))
for i in range(11):
    t=axis(3.5)
    y=np.sin(803*t+2*np.sin(53*t))+np.sin(1281*t)*.41+band(t,820,1710)*.19
    put(23.1+i*1.22,y*np.exp(-1.7*t),.125,.017,.33,np.sin(i*2.3))
rumble(34.8,51.8,74,332,.067,3,2)
rumble(48.8,55,32,172,.183,1.4,1.1)
for at in (49.1,52.1,54.2,56.3,58):
    t=axis(2.38)
    put(at,band(t,381,1810)*(.77+.23*np.cos(t*124)),.055,.39,.51)
for at in (55.1,57.03,58.84):
    hit(at,.86)
    t=axis(2.65)
    clank=band(t,2300,7900)*np.exp(-32*t)
    for hz in [171,321,746,1175,1814,2864]:
        clank+=.27*np.sin(TAU*hz*t)*np.exp(-t*(1.7+hz*.0017))
    for dt,gain,pan in [(0,.37,0),(.154,.123,-.86),(.39,.06,.82)]:
        put(at+dt,clank,gain,.001,.2,pan)
for i in range(20):
    t=axis(.117)
    hz=(862,1294,1726,1150)[i%4]
    put(61.31+i*.224,np.sin(TAU*hz*t+5*np.sin(99*t)),.073,.007,.068,np.sin(i*1.2)*.6)
for i in range(3):
    t=axis(.29)
    put(65.22+i*.245,np.sin(TAU*1580*t),.091,.01,.18)
# Continuous turbine phase through every targeting cut.
t=axis(18.27)
for k in [1,2,3,4,7,11]:
    phase=TAU*k*(42*t+.49*t**2+.39*t**3)
    put(60.23,np.sin(phase+.23*np.sin(t*(5+k)))*(.44+.74*(t/18.27)**2),.243/k**.88,2,.033,np.sin(t*.7)*.4)
rumble(65.38,78.5,71,480,.13,4,.03)
rumble(70.1,78.5,865,4230,.045,6,.035)
hit(79,1.36)
t=axis(9.4)
p=TAU*(61*t+21*(1-np.exp(-t*9)))+.06*np.sin(t*73)
for i in [1,2,3,5,8,12,17,23]:
    put(79,np.sin(p*i),.4/i**.72,.007,2.7,np.sin(i)*.47)
rumble(79,87.5,128,4500,.193,.008,2.5)
rumble(84.91,100,29,161,.28,1.45,2.1)
rumble(85.18,100.4,142,1160,.157,1.38,1.9)
for at in (86.04,88.3,91.72,93.57,96.95,99.31,100.74):
    hit(at,.84 if at<99 else 1.6)
rumble(97.23,112.07,47,399,.281,2.44,.73)
rumble(99.22,112,316,4915,.202,.13,4.1)
t=axis(11.19)
put(100.74,np.sin(TAU*(24*t+14*np.log1p(t)))*np.exp(-.21*t),.91,.04,1.2)
for i in range(43):
    t=axis(.5)
    put(99.2+rng.random()*11.6,band(t,670,3050)*np.exp(-18*t),.25,.004,.12,rng.uniform(-1,1))
for hz,level,side in [(41,.047,0),(62.1,.022,.22),(981,.008,-.87),(981.44,.007,.91),(1468,.003,-.51)]:
    t=axis(28.98)
    put(110.91,np.sin(TAU*hz*t+.16*np.sin(t*.56)),level,1.25,8,side)
rumble(111.17,139.74,76,316,.005,2.9,8)
# Smooth crest control keeps two-pass loudnorm linear and preserves the wide dynamics.
master[:]=np.tanh(master*1.41)
gap=slice(785*SR//10,79*SR)
assert not np.any(master[gap])
base=Path(__file__).resolve().parents[1]
cache=base/'.cache'
cache.mkdir(exist_ok=True)
wavfile.write(cache/'mix.wav',SR,master)
def measure(path,filter_str,out):
    cmd=['ffmpeg','-hide_banner','-nostats','-y','-i',str(path),'-af',filter_str+':print_format=json']
    result=subprocess.run(cmd+out,check=True,capture_output=True,text=True).stderr
    return json.loads(result[result.rfind('{'):result.rfind('}')+1])
target='loudnorm=I=-16:TP=-1.7:LRA=35'
m=measure(cache/'mix.wav',target,['-f','null','-'])
settings=target+':measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**m)
print(measure(cache/'mix.wav',settings,['-ar','48000','-c:a','pcm_f32le',str(cache/'normal.wav')]))
_,pcm=wavfile.read(cache/'normal.wav')
pcm=pcm[:140*SR]
assert pcm.shape==master.shape
pcm[gap]=0
# Envelopes reach zero exactly at the gate. Interpolate the adjacent half steps.
pcm[gap.start-1]=pcm[gap.start-2]*.25
pcm[gap.stop]=pcm[gap.stop+1]*.25
pcm[-480:]=0
out=base/'audio/master.wav'
wavfile.write(out,SR,pcm)
print(measure(out,target,['-f','null','-']))
