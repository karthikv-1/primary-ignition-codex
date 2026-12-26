"""Primary Ignition • deterministic 48 kHz stereo Foley, plasma and pressure design."""
from pathlib import Path
import json
import subprocess
import numpy as np
from scipy import signal as dsp
from scipy.io import wavfile

DIR = Path(__file__).resolve().parent
RATE = 48000
N = 15*RATE
rng = np.random.default_rng(231216)
t = np.arange(N)/RATE
mix = np.zeros((N,2))


def rms(x):
    return np.sqrt(np.mean(x*x))


def filtered(x, lo, hi, order=3):
    sos = dsp.butter(order,(lo,hi),'bandpass',fs=RATE,output='sos')
    return dsp.sosfilt(sos,x)


def noise(n, lo, hi):
    x = filtered(rng.standard_normal(n),lo,hi)
    return x/(rms(x)+1e-10)


def smooth(a,b,x=t):
    u = np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)


def bed(envelope, lo, hi, width=.38):
    center = noise(N,lo,hi)
    side = noise(N,lo,hi)*width
    mix[:,0] += envelope*(center-side)
    mix[:,1] += envelope*(center+side)


def snap(at, amp, lo, hi, decay, pan=0, attack=.001):
    start = round(at*RATE)
    n = min(N-start,round(decay*RATE*8))
    u = t[:n]
    x = noise(n,lo,hi)
    env = (1-np.exp(-u/attack))*np.exp(-u/decay)
    mix[start:start+n] += (amp*env*x)[:,None]*np.sqrt([1-pan,1+pan])


def quake(at, scale):
    # Nonlinear, coupled resonances excited by a short burst of pressure.
    u = t[:int(2.4*RATE)]
    body = np.zeros_like(u)
    for freq, fall, amp in [(36,.52,.87),(53,.32,.85),(78,.201,.52),(119,.12,.21)]:
        pulse = noise(len(u),freq*.69,2.2*freq)*np.exp(-u/.016)
        resonance = dsp.lfilter(*dsp.iirpeak(freq,18,fs=RATE),pulse)
        body += amp*resonance/rms(resonance)*np.exp(-u/fall)
    off = round(at*RATE)
    mix[off:off+len(u)] += scale*np.tanh(body[:,None]*.54)
    snap(at,scale*.83,95,480,.142)
    snap(at,scale*.61,620,5400,.042)
    snap(at+.017,scale*.47,30,97,.38,attack=.021)
    for j in range(12):
        snap(at+.012+rng.exponential(.084),scale*rng.uniform(.055,.18),250,2800,
             rng.uniform(.018,.068),rng.uniform(-.85,.85))


# Orbital air: narrow low resonances, slow beating, minimal stereo bass.
opening = smooth(0,.57)*(1-smooth(2.77,3.34))
bed(.056*opening,38,75,.09)
bed(.009*opening,86,172,.31)
arrival = smooth(2.79,3.34)**1.7*(1-smooth(3.31,3.39))
bed(.38*arrival,62,315)
bed(.16*arrival,330,1900,.75)
bed(.047*arrival**2,1300,4600,.68)
quake(3.5,1.74)

# A noisy carrier, with independent phase and amplitude instability on each side.
beam = smooth(3.49,3.67)*(1-smooth(7.18,7.56))
for channel in range(2):
    modulation = 2*np.pi*np.cumsum(53 + 8*noise(N,1,8))/RATE
    carrier = 2*np.pi*np.cumsum(121 + 34*noise(N,5,29))/RATE
    plasma = np.sin(carrier + 3.9*np.sin(modulation) + .64*noise(N,43,390))
    roar = np.tanh(1.43*plasma*(1+.32*noise(N,3,36)))
    mix[:,channel] += .235*beam*filtered(roar,76,1480)
bed(.19*beam,25,90,.09)
bed(.111*beam,135,477)
bed(.041*beam,460,2380,.67)
# Slow friction interrupted by uneven cascades of brittle failures.
grind = np.maximum(0, .45+.38*noise(N,1.3,6))
bed(.103*grind*beam,48,206,.32)
bed(.029*grind*beam,580,1720,.66)
for onset in [3.83,4.11,4.62,5.23,5.39,5.97,6.32,6.92,7.13,7.34]:
    pan = rng.uniform(-.77,.77)
    weight = rng.uniform(.21,1)
    count = rng.integers(4,18)
    snap(onset,.51*weight,47,rng.uniform(144,364),rng.uniform(.09,.31),pan,.006)
    for j in range(count):
        freq = rng.uniform(190,1050)
        snap(onset+rng.exponential(.079),weight*rng.uniform(.07,.29),freq,
             freq*rng.uniform(2.4,6),rng.uniform(.004,.063),pan*(1-j/count))
    snap(onset+.038,.15*weight,155,731,.17,-pan,.029)

# The initial core break gives way to a two-octave low-pressure swell.
quake(7.5,1.3)
swell = smooth(7.38,9.94)**1.4*(1-smooth(9.97,10.13))
bed(.48*swell,28,68,.06)
bed(.215*swell,70,183,.18)
bed(.118*swell**2,190,910,.56)
bed(.082*swell**4,870,3830,.68)
quake(10,3.32)
snap(10,.78,2600,8700,.023)
snap(10.03,1.4,42,112,.32)
snap(10.06,.62,211,1230,.21,.24)

# Diffuse dark stereo tail with a few discrete cavern reflections.
dry = mix.mean(axis=1)
u = t[:int(2.7*RATE)]
for ch in range(2):
    ir = noise(len(u),55,1760)*np.exp(-u/.56)*smooth(.018,.063,u)
    ir += .3*noise(len(u),80,470)*np.exp(-u/.95)
    ir /= np.linalg.norm(ir)
    for delay, gain in [(.039,.22),(.088,.18),(.154,.11)]:
        ir[int(RATE*(delay+rng.uniform(-.005,.005)))] += gain
    mix[:,ch] += .17*dsp.fftconvolve(dry,ir)[:N]

# Preserve the transients at 168000 and 480000. Duck the entire tail with the dry bus.
mix *= (1-.995*smooth(3.308,3.35)*(1-smooth(3.499,3.5)))[:,None]
mix *= (1-.9992*smooth(10.168,10.50))[:,None]
quiet = smooth(10.42,11.35)*(1-smooth(13.8,15))
bed(.0052*quiet,35,65,.12)
for at in [11.29,12.72,13.48]:
    snap(at,.009,45,103,.29,rng.uniform(-.68,.68),.083)
mix *= (1-smooth(14.09,14.99))[:,None]
mix = dsp.sosfilt(dsp.butter(3,23,'highpass',fs=RATE,output='sos'),mix,axis=0)
# Soft knee with stereo linked gain, followed by measured two-pass normalization.
peak = np.max(abs(mix),axis=1)
env = dsp.fftconvolve(peak,np.hanning(129)/64,mode='same')
mix /= np.sqrt(1+(env[:,None]/.85)**2)
mix = .92*np.tanh(mix/1.56)
premaster = DIR/'premaster.wav'
master = DIR/'master.wav'
wavfile.write(premaster,RATE,mix.astype('float32'))


def measure(path):
    report = subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',str(path),'-af',
        'loudnorm=I=-16:TP=-1.9:LRA=18:print_format=json','-f','null','-'],
        capture_output=True,text=True,check=True).stderr
    return json.loads(report[report.rindex('{'):report.rindex('}')+1])


m = measure(premaster)
norm = ('loudnorm=I=-16:TP=-1.9:LRA=18:linear=true'
        f":measured_I={m['input_i']}:measured_LRA={m['input_lra']}"
        f":measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}"
        f":offset={m['target_offset']}")
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(premaster),'-af',norm,
                '-ar',str(RATE),'-c:a','pcm_s24le',str(master)],check=True)
premaster.unlink()
print('Master',measure(master),flush=True)
