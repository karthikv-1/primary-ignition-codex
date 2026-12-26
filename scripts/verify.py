"""Test timing, levels and gate. Make a frame-accurate cut strip from the delivery encode."""
from pathlib import Path
import json
import subprocess
import numpy as np
from PIL import Image
from scipy.io import wavfile

root=Path(__file__).resolve().parents[1]
(root/'.cache').mkdir(exist_ok=True)
movie=root/'previews/animatic_preview.mp4'
sr,pcm=wavfile.read(root/'audio/master.wav')
assert sr==48000 and pcm.shape==(6720000,2)
a,b=157*sr//2,79*sr
assert not pcm[a:b].any() and pcm[a-1].any() and pcm[b].any()
assert not pcm[-480:].any()
print('Master gate samples per channel',b-a)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',movie]))
video,audio=info['streams']
for k,v in dict(nb_frames='3360',r_frame_rate='24/1',width=640,height=268,codec_name='h264').items():
    assert video[k]==v,video
assert audio['channels']==2 and audio['sample_rate']=='48000'
assert float(info['format']['duration'])==140 and movie.stat().st_size<20000000
print('Bytes',movie.stat().st_size,'duration',info['format']['duration'])
cuts=[288,576,864,1200,1488,1596,1704,1824,1896,2064,2352,2688]
def decode(*args):
    return subprocess.check_output(['ffmpeg','-v','error','-i',movie,*args,'-'])
sound=np.frombuffer(decode('-vn','-f','f32le'),np.float32).reshape(-1,2)
def db(x):
    return round(20*np.log10(max(1.e-12,float(x))),2)
print('Decoded AAC gate peak dBFS',db(abs(sound[a:b]).max()))
assert not sound[a:b].any() and sound[a-1].any() and sound[b].any(), 'AAC gate alignment changed'
for f in cuts:
    i=f*2000
    edge=abs(sound[i]-sound[i-1]).max()
    near=abs(np.diff(sound[i-200:i+200],axis=0)).max()
    print('Frame',f,'step / local max (dBFS)',db(edge),db(near))
frames=[f+j for f in cuts for j in [-7,-1,0,7]]
select='select='+ '+'.join('eq(n\\,%d)'%i for i in frames)
rgb=decode('-an','-vf',select+',scale=336:140','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo')
panels=np.frombuffer(rgb,np.uint8).reshape(len(cuts),4,140,336,3)
Image.fromarray(panels.transpose(0,2,1,3,4).reshape(-1,1344,3)).save(root/'.cache/cuts.jpg',quality=93)
for file in [root/'audio/master.wav',movie]:
    levels=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',file,'-vn','-af',
        'loudnorm=I=-16:TP=-1.5:LRA=35:print_format=json','-f','null','-'],check=True,capture_output=True,text=True).stderr
    m=json.loads(levels[levels.rfind('{'):levels.rfind('}')+1])
    print(file.name,m['input_i'],'LUFS',m['input_tp'],'dBTP')
    if file.suffix=='.wav':
        assert abs(float(m['input_i'])+16)<.1 and float(m['input_tp'])<=-1.5
