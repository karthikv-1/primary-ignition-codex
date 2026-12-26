"""Primary Ignition | 48 kHz procedural sound design."""
import json, subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from numpy import exp,sin,pi
rng=np.random.default_rng(42017)
sr=48000
mix=np.zeros((60*sr,2))
Path('.cache').mkdir(exist_ok=True)
def clock(d):
    return np.arange(round(d*sr))/sr

def filt(y,lo,hi,order=3):
    return signal.sosfilt(signal.butter(order,[lo,hi],fs=sr,btype='bandpass',output='sos'),y)

def air(x,lo,hi):
    y=filt(rng.standard_normal(x.size),lo,hi)
    return y/(np.std(y)+1e-9)

def phase(x,hz):
    return 2*pi*np.cumsum(x*0+hz)/sr

def fade(x,attack,release):
    return np.sin(.5*pi*np.clip(x/attack,0,1))**2*np.sin(.5*pi*np.clip((x[-1]-x)/release,0,1))**2

def pan(start,y,p=0):
    i=round(start*sr)
    for j,sign in enumerate((-1,1)):
        mix[i:i+len(y),j]+=y*np.sqrt(1+sign*p)

def pressure(start,power,decay,pitch):
    x=clock(decay*4)
    a=phase(x,24+(pitch-24)*exp(-x*.98/decay*6)+1.44*sin(21*x))
    y=np.tanh(1.68*sin(a+.18*sin(a*1.49))+.33*air(x,31,99))
    pan(start,power*fade(x,.008,.22)*exp(-x/decay)*y)
    pan(start,.21*power*fade(x,.004,.2)*exp(-x*5/decay)*air(x,77,369))

def sparks(start,duration,count,level,pitch):
    for _ in range(count):
        at=rng.uniform(start,start+duration)
        d=rng.uniform(.026,.24)
        x=clock(d)
        y=air(x,pitch*rng.uniform(.22,.61),pitch*rng.uniform(1,2.8))
        y*=fade(x,.0015,d*.58)*exp(-x*6/d)
        pan(at,y*level*rng.uniform(.24,1),rng.uniform(-.87,.87))

# Distant machinery. Sweep between overlapping resonant bands of a pink source.
for start,d,vol in [(0,19.5,.25),(42,18,.062)]:
    x=clock(d)
    for side in [-.76,.76]:
        w=rng.standard_normal(len(x))
        freq=np.fft.rfftfreq(len(x),1/sr)
        pink=np.fft.irfft(np.fft.rfft(w)/np.sqrt(np.maximum(18,freq)))
        a=.5+.5*sin(x*.84+side*2.)
        v=0
        for low,high,weight in [(34,57,1-a),(55,85,a),(78,110,.23*a if not start else 0)]:
            y=filt(pink,low,high)
            v+=weight*y/np.std(y)
        for hz in (31.1,46.6,62.1,92.7) if not start else (42,62.5,83):
            v+=.3*sin(phase(x,hz+side*.44+.32*sin(x*1.5+hz)))
        pan(start,vol*fade(x,2.1,4.7 if start else .008)*(.72+.2*sin(x*.66))*v,side)

# Long metal bends, inharmonic resonances excited by a hydraulic shudder.
for start,d,hz,vol in [(1,6,44,.07),(6.6,8.8,57,.134),(10.7,4.9,38,.16),(44,6,36,.033),(50,7,34,.024)]:
    x=clock(d)
    rate=hz*(1.1-.21*x/d+.019*sin(x*3.4)+.003*air(x,1,6))
    y=sum(sin(phase(x,rate*k)+.38*sin(17*x+k))/k for k in [1,1.027,2.03,3.23,4.61,6.82])
    pan(start,fade(x,d*.36,d*.53)*vol*(y+.57*air(x,45,161)),.44*sin(x*.8))
pressure(14.44,.68,.56,81)

# Eight arc relays and the turbine spin-up.
x=clock(4.5)
k=x/4.5
for side in [-.66,.66]:
    a=phase(x,(42+77*k*k)+side*.72+.52*air(x,2,7))
    voices=sum(sin(a*h+.35*sin(a*.48)+.12*air(x,4,30))/h for h in (1.,1.51,2.01,3.05,4.08))
    jet=.22*air(x,155,790)+.072*air(x,660,3400)+.51*air(x,33,116)
    pan(15,fade(x,.65,.008)*(.12+.49*k**1.48)*(.57*voices+jet),side)
for i in range(8):
    at=15.12+i*.496
    sparks(at,.156,9,.149,2400)
    pressure(at,.34,.18,102)
sparks(18.07,1.16,46,.16,3150)

# Magnetic exhaust with turbulence, a coherent sub-impact and passing air.
pressure(20,2.46,.92,55)
pressure(20.135,1.1,.63,87)
for side in [-.7,.7]:
    x=clock(8.4)
    a=phase(x,52+6*sin(x*2.7)+3.1*air(x,1,17)+side*2.)
    roar=np.tanh(sin(a+.79*sin(a*2.38))+.7*air(x,33,174)+.42*air(x,187,655))
    y=.83*roar+.14*air(x,480,2380)+.057*air(x,2100,8100)
    pan(20,fade(x,.008,1.96)*(.67+.65*exp(-x*4)+.12*sin(5*x+side))*y,side)
    for at in [20.2,21.65,23.52,25.21]:
        x=clock(1.45)
        a=phase(x,150-48*np.tanh((x-.62)*6)+11*air(x,2,11))
        pan(at,.31*fade(x,.67,.78)*(.69*air(x,120,1200)+.42*sin(a+.65*sin(a*1.51))),side*sin(3*x))
sparks(20,6.8,155,.19,3000)

# Faults, grinding, and two pressure fronts.
pressure(27.5,2.21,1.25,93)
for side in (-.68,.68):
    x=clock(14.5)
    rubble=air(x,25,95)+.27*air(x,93,314)
    rumble=np.tanh(rubble*1.7+.25*sin(phase(x,39+air(x,3,9))))
    y=(.72+.22*sin(x*4+side))*(.7*rumble+.53*rubble)
    y+=.11*air(x,263,985)+.035*air(x,730,4200)
    pan(27,y*fade(x,.58,.29)*(.49+.32*x/14.5+.54*exp(-abs(x-.6)*1.4)),side)
for i in range(21):
    at=27.54+rng.uniform(0,10.1)
    sparks(at,.27,15,.42,1800)
    pressure(at,.65,.34,rng.uniform(64,135))
pressure(38,2.37,1.17,67)
pressure(40,2.28,.96,99)
sparks(38,2.9,176,.33,3400)
x=clock(3.5)
pan(38,fade(x,.55,.03)*(x/3.5)**3*(1.41*air(x,33,84)+.37*air(x,200,1400)))
pressure(41.5,3.15,.69,101)
for side in (-.56,.56):
    x=clock(2.1)
    y=air(x,70,284)+.77*air(x,287,1880)+.46*air(x,1670,8250)
    pan(41.5,1.76*y*fade(x,.002,.42)*exp(-x*4.7),side)
sparks(41.5,.22,34,.84,4000)

# Dark hall, diffuse tail plus discrete steel reflections.
for i in range(2):
    x=clock(3.8)
    ir=(air(x,47,650)*exp(-x*1.62)+.58*air(x,660,3300)*exp(-x*3.15))*fade(x,.073,.65)
    ir/=np.linalg.norm(ir)
    for delay in [.043,.069,.121,.181,.234,.356]:
        ir[round(sr*(delay+rng.uniform(-.004,.004)))]+=.52*exp(-delay*4)
    mix[:,i]+=.142*signal.fftconvolve(mix[:,i],ir)[:len(mix)]
mix=signal.sosfilt(signal.butter(3,21,'highpass',fs=sr,output='sos'),mix,axis=0)
x=clock(60)
duck=np.interp(x,[0,41.68,42.04,43,45,60],[1,1,.18,.16,1,1])
mix=np.tanh(mix*duck[:,None]*.43)*.82
def gate(y):
    a,b=936000,960000
    ramp=np.arange(1,385)/384
    y[a-384:a]*=ramp[::-1,None]
    y[a:b]=0
    y[b:b+384]*=ramp[:,None]
    y[-sr*4:]*=np.linspace(1,0,sr*4)[:,None]**2
    y[-2400:]=0
gate(mix)
raw='.cache/dry.wav'
wavfile.write(raw,sr,mix.astype('f'))
command=['ffmpeg','-y','-hide_banner','-nostats','-i',raw,'-af']
target='loudnorm=I=-16:TP=-2.0:LRA=23:print_format=json'
log=subprocess.run(command+[target,'-f','null','-'],capture_output=True,text=True,check=True).stderr
m=json.loads(log[log.rfind('{'):log.rfind('}')+1])
print(m,flush=True)
opts=target+':linear=true:measured_I={input_i}:measured_LRA={input_lra}:measured_TP={input_tp}:measured_thresh={input_thresh}:offset={target_offset}'.format(**m)
subprocess.run(command+[opts,'-ar','48000','-c:a','pcm_f32le','.cache/norm.wav'],check=True)
_,master=wavfile.read('.cache/norm.wav')
master[936000:960000]=0
master[-2400:]=0
wavfile.write('audio/master.wav',sr,master)
