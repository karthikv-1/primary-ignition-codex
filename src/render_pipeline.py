"""Run with Blender -b scene/primary_ignition.blend -P src/render_pipeline.py -- heroes|animatic."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import time
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'previews_v3'
OUT.mkdir(exist_ok=True)
TEMP = Path('/tmp/blender_frames')
SCENE = Path(bpy.data.filepath)
PASS = sys.argv[sys.argv.index('--')+1]
assert PASS in ('heroes', 'animatic')
HEROES = {18:'Orbital approach',96:'First contact',156:'Crustal heave',
          210:'Core rupture',246:'Wave passage',318:'Aftermath'}
BENCH = list(range(205,211))
s = bpy.context.scene
assert s.render.engine == 'CYCLES' and s.cycles.use_denoising
assert s.cycles.denoiser == 'OPENIMAGEDENOISE' and s.cycles.device == 'CPU'
if PASS == 'heroes':
    frames = BENCH + [f for f in HEROES if f not in BENCH]
    s.render.resolution_x,s.render.resolution_y = 1920,804
    s.cycles.samples = 40
else:
    frames = list(range(1,361))
    s.render.resolution_x,s.render.resolution_y = 640,268
    s.cycles.samples = 12
    s.cycles.adaptive_min_samples = 2
    s.cycles.adaptive_threshold = .148
    assert (ROOT/'audio/master.wav').is_file(), 'Generate the soundtrack first'

TEMP.mkdir(exist_ok=True)
manifest = TEMP/'pass.json'
signature = [PASS,hashlib.sha256(SCENE.read_bytes()).hexdigest(),bpy.app.version_string]
if manifest.exists():
    job = json.loads(manifest.read_text())
    assert job['signature']==signature, 'Temporary frames are from a different scene or pass'
else:
    assert not list(TEMP.iterdir()), 'Unexpected files in scratch directory'
    job = dict(signature=signature, seconds={})
    manifest.write_text(json.dumps(job))
def filename(f):
    return TEMP/f'{f:04}.png'

def render(f):
    dest = filename(f)
    if str(f) in job['seconds'] and dest.exists():
        with Image.open(dest) as image:
            image.verify()
        return
    s.frame_set(f)
    s.render.filepath = str(dest)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt = time.perf_counter()-t0
    print(f'FRAME {f:03}  {dt:.3f} s',flush=True)
    job['seconds'][str(f)] = round(dt,6)
    scratch = manifest.with_suffix('.new')
    scratch.write_text(json.dumps(job))
    scratch.replace(manifest)


def proof():
    width, height, gap, margin = 1920,804,24,48
    sheet = Image.new('RGB',(2*width+gap+margin*2,3*(height+84)+172),'#090c10')
    draw = ImageDraw.Draw(sheet)
    def font(size):
        return ImageFont.truetype('DejaVuSansMono.ttf',size)
    draw.text((margin,40),'PRIMARY IGNITION   /   PLANETARY RUPTURE',font=font(46),fill='#f5ede1')
    draw.text((sheet.width-margin,54),'V3    /    CYCLES CPU    /    40 SPP    /    24 FPS',anchor='ra',
              font=font(26),fill='#98acbf')
    for i,(f,label) in enumerate(HEROES.items()):
        x = margin+(i%2)*(width+gap)
        y = 126+(i//2)*(height+84)
        with Image.open(filename(f)) as im:
            assert im.size == (width,height)
            sheet.paste(im,(x,y))
        draw.text((x,y+height+17),f'F{f:03}',font=font(30),fill='#ffab6b')
        draw.text((x+120,y+height+17),label.upper(),font=font(30),fill='#dce4ea')
        draw.text((x+width,y+height+17),f'00:00:{(f-1)//24:02}:{(f-1)%24:02}',
                  anchor='ra',font=font(28),fill='#98acbf')
    dest = OUT/'directors_contact_sheet.png'
    sheet.save(dest)
    Image.open(dest).verify()
    measured = {str(f):job['seconds'][str(f)] for f in BENCH}
    (OUT/'benchmark.json').write_text(json.dumps(dict(
        blender=bpy.app.version_string, samples=40, resolution=[1920,804],
        wall_seconds=measured, estimated_hours=sum(measured.values())/60),indent=2)+'\n')


def encode():
    dest = OUT/'animatic_v3.mp4'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','24','-start_number','1',
                    '-i',str(TEMP/'%04d.png'),'-i',str(ROOT/'audio/master.wav'),
                    '-c:v','libx264','-crf','16','-preset','slow','-maxrate','6M','-bufsize','8M',
                    '-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',
                    '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(dest)],check=True)
    meta = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dest)]))
    v,a = meta['streams']
    assert (v['width'],v['height'],v['nb_frames'],v['r_frame_rate']) == (640,268,'360','24/1')
    assert float(v['duration']) == float(a['duration']) == 15 and dest.stat().st_size < 15000000


for f in frames:
    render(f)
(proof if PASS=='heroes' else encode)()
for f in frames:
    filename(f).unlink()
manifest.unlink()
TEMP.rmdir()
