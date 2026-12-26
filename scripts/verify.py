"""Check the delivered media, including the decoded AAC overlap windows."""
import json
import subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.io import wavfile
film=Path('previews_v2/animatic_v2.mp4')
info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_format','-show_streams',film]))
v,a=info['streams']
assert v['codec_name']=='h264' and v['nb_frames']=='1440' and v['r_frame_rate']=='24/1'
assert (v['width'],v['height'])==(640,268)
assert a['sample_rate']=='48000' and a['channels']==2
assert all(float(s['duration'])==60 for s in [v,a,info['format']])
assert film.stat().st_size<15000000
print(film.stat().st_size,'bytes, 1440 frames')
with Image.open('previews_v2/directors_contact_sheet.png') as board:
    assert board.size==(4000,3900)
    board.verify()
def check_gate(y):
    a,b=936000,960000
    live=np.any(y!=0,axis=1)
    left=np.flatnonzero(live[:948000])[-1]+1
    right=np.flatnonzero(live[948000:])[0]+948000
    print('Gate',left,right,'samples',right-left)
    assert (left,right)==(a,b)
    assert not y[2879400:2880000].any()
    print('Shock peak',np.max(np.abs(y[1992000:1996800])))
rate,y=wavfile.read('audio/master.wav')
assert rate==48000 and y.shape==(2880000,2)
check_gate(y)
pcm=sp.check_output(['ffmpeg','-v','error','-i',film,'-vn','-f','f32le','-'])
check_gate(np.frombuffer(pcm,np.float32).reshape(-1,2))
for path in ['audio/master.wav',film]:
    log=sp.run(['ffmpeg','-nostats','-hide_banner','-i',path,'-vn','-af',
        'loudnorm=I=-16:TP=-1.5:LRA=23:print_format=json','-f','null','-'],check=True,capture_output=True,text=True).stderr
    m=json.loads(log[log.rfind('{'):log.rfind('}')+1])
    print(path,m['input_i'],'LUFS',m['input_tp'],'dBTP')
    assert abs(float(m['input_i'])+16)<.2 and float(m['input_tp'])<=-1.5
