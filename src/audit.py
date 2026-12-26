"""Run via Blender's Python. Decode every delivered frame and both audio channels."""
import json
from pathlib import Path
import subprocess
import numpy as np

root = Path(__file__).resolve().parents[1]
clip = root/'previews_v3/animatic_v3.mp4'
metadata = json.loads(subprocess.check_output([
    'ffprobe','-v','error','-show_streams','-of','json',str(clip)]))
v,a = metadata['streams']
assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_frames']) == (
    'h264',640,268,'24/1','360')
assert a['channels'] == 2 and a['sample_rate'] == '48000'
assert float(v['duration']) == float(a['duration']) == 15 and clip.stat().st_size < 15000000


def decode(*options):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(clip),*options,'-'])


frames = np.frombuffer(decode('-an','-f','rawvideo','-pix_fmt','gray'),np.uint8).reshape(360,268,640)
luma = frames.mean(axis=(1,2))
delta = np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=(1,2))
print('Largest frame differences, by destination frame')
print([(int(i+2),round(float(delta[i]),3)) for i in np.argsort(delta)[-12:][::-1]])
print('Near lens hit',[(i,round(float(luma[i-1]),2)) for i in range(236,246)])
print('Fade',luma[-18:].round(2))
assert delta[:341].min()>0 and luma[-1]<1

audio = np.frombuffer(decode('-vn','-f','f32le','-ar','48000'),'<f4').reshape(-1,2)[:720000]
assert audio.shape == (720000,2)
for start, end in [(0,2.8),(2.8,3.35),(3.35,3.499),(3.5,3.7),(3.7,7.5),
                   (7.5,9.99),(10,10.2),(10.5,14),(14.97,15)]:
    x = audio[round(48000*start):round(48000*end)]
    print('%7.3f to %7.3f seconds  %6.2f dBFS RMS' % (start,end,10*np.log10(1e-14+np.mean(x*x))))
report = subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',str(clip),'-vn','-af',
    'loudnorm=I=-16:TP=-1.5:LRA=18:print_format=json','-f','null','-'],
    capture_output=True,text=True,check=True).stderr
stats = json.loads(report[report.rindex('{'):report.rindex('}')+1])
print('Decoded AAC', stats['input_i'],'LUFS,',stats['input_tp'],'dBTP')
assert abs(float(stats['input_i'])+16)<.3 and float(stats['input_tp'])<=-1.5
