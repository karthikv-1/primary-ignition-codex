"""Build Primary Ignition. All transforms are baked, no runtime callbacks."""
import sys
from pathlib import Path
import math
from math import sin, cos, pi, exp, radians
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Quaternion
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from fracture import cells, solid, unit
from shaders import Graph, animate, earth, lava, atmosphere, space

rng = np.random.default_rng(7134)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.frame_start, s.frame_end, s.render.fps = 1, 360, 24
s.render.engine = 'CYCLES'
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 804, 100
s.render.use_motion_blur = True
s.render.motion_blur_shutter = .5
s.render.use_persistent_data = True
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.compression = 18
s.cycles.device = 'CPU'
s.cycles.samples = 40
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = .085
s.cycles.denoising_prefilter = "FAST"
s.cycles.denoising_quality = "BALANCED"
s.cycles.adaptive_min_samples = 4
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu = False
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = s.cycles.glossy_bounces = s.cycles.transmission_bounces = 2
s.cycles.transparent_max_bounces = 4
s.cycles.volume_bounces = 0
s.cycles.sample_clamp_indirect = 4
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'
s.world = space()
s.world.cycles.sampling_method = 'NONE'


def key(obj, field, f, val):
    setattr(obj, field, val)
    obj.keyframe_insert(field, frame=f)


def smooth(a,b,x):
    t = min(1,max(0,(x-a)/(b-a)))
    return t*t*(3-2*t)


def sphere(name, radius, material, sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=radius)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(material)
    ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons),dtype=bool))
    return ob


def light(name, kind, position, power, color):
    bpy.ops.object.light_add(type=kind, location=position)
    ob = bpy.context.object
    ob.name = name
    ob.data.energy = power
    ob.data.color = color
    ob.rotation_euler = (-Vector(position)).to_track_quat('-Z','Y').to_euler()
    return ob.data


sun = light('Sol', 'SUN', (7,-5,4), 7.2, (1,.932,.81))
sun.angle = radians(.5)
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
cam.name = 'A • 2.39 scope'
cam.data.clip_start = .06
cam.data.clip_end = 700
cam.data.dof.use_dof = True
cam.data.dof.aperture_ratio = 1.7
cam.rotation_mode = 'QUATERNION'


def eye(f):
    a = -.475 + .00164*f + .07*smooth(155,275,f)
    pitch = .165 + .06*sin(.016*f) - .23*smooth(212,325,f)
    distance = 110 - 8*sin(f*.014) + 15*smooth(84,184,f) + 52*smooth(175,309,f)
    return Vector((sin(a)*cos(pitch), -cos(a)*cos(pitch), sin(pitch)))*distance


for f in range(0,363):
    pos = eye(f)
    kick = sum(power*exp((start-f)/decay) for start,power,decay in
               [(84,.31,4),(182,.24,7),(240,1.34,5)] if f>=start)
    target = Vector((-4.2 + 4.2*smooth(64,204,f),0,.18*sin(f*.031)))
    target += Vector((sin(f*2.3),0,cos(f*1.6)))*kick
    q = (target-pos).to_track_quat('-Z','Y')
    roll = 5*smooth(175,275,f) + kick*sin(f*1.7)
    key(cam, 'location', f, pos)
    key(cam, 'rotation_quaternion', f, q @ Quaternion((0,0,1), radians(roll)))
    key(cam.data,'lens',f,65 - 6*smooth(84,181,f) - 14*smooth(179,288,f))
    key(cam.data.dof,'focus_distance',f,pos.length - 8 - 95*smooth(260,329,f))
    key(cam.data.dof,'aperture_fstop',f,16-13.2*smooth(255,295,f))

bpy.ops.object.empty_add()
axis = bpy.context.object
axis.name = 'Sidereal rotation'
for f in [0,42,84,126,175,215,360]:
    key(axis,'rotation_euler',f,(0,0,.00145*(min(f,175)-84)))
mats = [earth(), lava()]
chip_mat = lava(chip=True)
plates = []
seams = []
for i, (seed,boundary) in enumerate(cells(rng)):
    ob = solid('Lithosphere %02d'%i,seed,boundary,mats)
    ob.parent = axis
    plates.append(ob)
    for j in range(4):
        k = rng.integers(len(boundary))
        u = rng.uniform(.12,.88)
        seams.append(unit(boundary[k]*u+boundary[k-1]*(1-u)))
assert 1200 < sum(o['volume'] for o in plates) < 1250
print('Closed plates',len(plates),'Volume',sum(o['volume'] for o in plates),flush=True)

# Select near-camera slabs to cross at grazing angles while retaining radial launch.
near = sorted(plates,key=lambda o: (o.location.normalized()-eye(318).normalized()).length)
for ob in plates:
    rest = ob.location.copy()
    normal = rest.normalized()
    theta = math.acos(-normal.x)/pi
    unlock = 84 + 66*theta**1.36
    swell = (1.94-1.58*theta)*rng.uniform(.72,1)
    launch = 176 + 16*theta
    speed = (.56-.24*theta)*rng.uniform(.67,1.37)
    spin = Vector(unit(rng.normal(size=3)))
    omega = rng.uniform(.014,.052)*rng.choice([-1,1])
    ob.rotation_mode = 'QUATERNION'
    drift = Vector(rng.normal(size=3))*.036
    if ob in near[:3]:
        j = near.index(ob)
        cross = [334,307,351][j]
        speed = (eye(cross).length-11)/(cross-launch-7)
        end = eye(cross) + Vector([(-5,0,1),(6,0,-1),(1,0,4)][j])
        drift = (Quaternion((0,0,1),-.00145*91) @ end-rest)/(cross-launch-7)-normal*speed
    for f in sorted(set([1,84,360,*range(85,361,4)])):
        heave = smooth(unlock,176+theta*7,f)
        dt = max(0,f-launch)
        # Constant force for 14 frames, then ballistic coast.
        t = dt*dt/28 if dt<14 else dt-7
        key(ob,'location',f,rest + normal*(heave*swell) + (normal*speed+drift)*t)
        key(ob,'rotation_quaternion',f,Quaternion(spin,omega*(t+heave*1.8)))

# Dust shed along the wake of the nearest fragments. Sample the same trajectories
# with a small lag so the plumes stay in world space while the slabs spin.
g = Graph('Entrained ash')
p = g.coords()
n = g.noise(p,4.5,4,.66,.32)
radius = g.node('VectorMath',{0:p,1:(.5,.5,.5)},operation='DISTANCE').outputs['Value']
taper = g.math('MULTIPLY',g.math('SUBTRACT',.5,radius),3,True)
density = g.mul(g.math('MAXIMUM',0,g.math('SUBTRACT',n,.475)),taper,.63)
scatter = g.node('VolumeScatter',{'Color':(.53,.44,.38,1),'Density':density,'Anisotropy':.13})
g.plug(g.output.inputs['Volume'],scatter.outputs[0])
for i, plate in enumerate(near[:11]):
    dust = sphere('Ash wake %02d'%i,1,g.mat,3)
    dust.parent = axis
    curves = [c for c in plate.animation_data.action.fcurves if c.data_path=='location']
    for f in [1,205,220,244,278,310,336,360]:
        size = smooth(205,258,f)
        center = Vector([c.evaluate(f-5*size) for c in curves])
        key(dust,'location',f,center)
        key(dust,'scale',f,(2.1*size,6*size,2.5*size))
        key(dust,'rotation_euler',f,(.002*f,0,-.06+.013*i))
    key(dust,'hide_render',205,True)
    key(dust,'hide_render',206,False)

# A family of irregular convex rock meshes with independently baked trajectories.
library = []
for j in range(29):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=1 if j%3 else 2,radius=1)
    for v in bm.verts:
        v.co *= rng.uniform(.65,1.32)
        v.co.z *= .42
        v.co.y *= .73
    data = bpy.data.meshes.new('Clinker %02d'%j)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(chip_mat)
    library.append(data)
for i,d in enumerate(seams):
    ob = bpy.data.objects.new('Ejecta %03d'%i, library[i%len(library)])
    s.collection.objects.link(ob)
    ob.parent = axis
    direction = Vector(d)
    t0 = int(131 + 40*math.acos(-d[0])/pi + rng.uniform(0,21))
    size = rng.uniform(.065,.36)
    velocity = (direction+Vector(rng.normal(0,.135,3)))*rng.uniform(.39,1.19)
    spin = Vector(rng.normal(0,.082,3))
    for f in [1,t0,t0+3,t0+6,360]:
        t = max(0,f-t0)
        key(ob,'scale',f,(size*smooth(0,5,t),)*3)
        key(ob,'location',f,direction*9.39 + t*velocity)
        key(ob,'rotation_euler',f,spin*t)
    for curve in ob.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = 'LINEAR'

core = sphere('Deep mantle • 8.70',8.7,lava(core=True),6)
tex = bpy.data.textures.new('Convection','CLOUDS')
tex.noise_scale = 3.65
tex.noise_depth = 3
mod = core.modifiers.new('Convection','DISPLACE')
mod.texture = tex
for f,v in [(1,0),(144,0),(175,2),(194,5),(230,7),(302,9)]:
    key(mod,'strength',f,v)
for f,v in [(1,1),(171,1),(186,1.24),(210,1.27),(238,1.12),(278,.65),(332,.05),(360,.001)]:
    key(core,'scale',f,(v,)*3)
clouds = sphere('Troposphere • 10.18',10.18,atmosphere(True))
clouds.parent = axis
halo = sphere('Rayleigh • 10.55',10.55,atmosphere())
halo.visible_shadow = False
for ob in (clouds,halo):
    for f,v in [(84,1),(121,1.015),(174,1.24)]:
        key(ob,'scale',f,(v,)*3)
    key(ob,'hide_render',171,False)
    key(ob,'hide_render',172,True)

# The leading cap travels the full 240 units, decelerating over the visible approach.
for i,(radius,col,power) in enumerate([(.108,(.76,1,.81,1),145),(.235,(.015,1,.176,1),18),(.48,(.004,.88,.175,1),3)]):
    g = Graph(['White lance','Ion sheath','Corona'][i])
    profile = g.math('SUBTRACT',1,g.facing())
    strength = g.keys([(67,0),(68,power),(84,1.6*power),(91,power),(163,.85*power),(177,0)])
    mat = g.finish(g.emit(col,g.mul(strength,profile) if i else strength),bool(i),bool(i))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=radius,depth=2,rotation=(0,pi/2,0))
    ob = bpy.context.object
    ob.name = mat.name
    ob.data.materials.append(mat)
    for poly in ob.data.polygons:
        poly.use_smooth = len(poly.vertices)==4
    ob.visible_shadow = False
    for f,tip in [(67,-250),(68,-33),(84,-10),(91,-8.45),(176,-8.45),(178,-8.45)]:
        width = smooth(66,68,f)*(1-smooth(166,178,f))
        key(ob,'location',f,((tip-250)/2,0,0))
        key(ob,'scale',f,(width,width,(tip+250)/2))
    for curve in ob.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = 'LINEAR'
    key(ob,'hide_render',177,False)
    key(ob,'hide_render',178,True)
entry = light('Plasma spill','POINT',(-11,0,.1),0,(.026,1,.24))
entry.shadow_soft_size = 1.3
for f,v in [(68,0),(80,90),(84,2400),(89,1200),(154,680),(177,0)]:
    key(entry,'energy',f,v)


def wave(collar):
    # A continuous curved annulus with a narrow leading lip and turbulent wake.
    n = 768
    profile = [(0,0),(.18,.05),(.42,.24),(.62,.07),(.79,.65),(.89,.24),(.945,1),(.959,1),(1,0)]
    width = .093 if collar else .245
    vertices, faces, values = [], [], []
    for j,(u,bright) in enumerate(profile):
        for i in range(n):
            a = 2*pi*i/n
            noise = (sin(17*a)+.48*sin(41*a+u)+.24*sin(81*a+3*u))
            r = 1 - width*(1-u) + .009*(1-u)*noise
            z = (.0035*noise + .008*sin(5*a))*(1-u) + .002*sin(pi*u)
            vertices.append((r*cos(a),r*sin(a),z))
            values.append(bright)
            if j:
                k = i+j*n
                m = (i+1)%n+j*n
                faces.append((k-n,k,m,m-n))
    mesh = bpy.data.meshes.new('Pressure front')
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    attr = mesh.attributes.new('flux','FLOAT','POINT')
    attr.data.foreach_set('value',np.array(values,dtype='f'))
    ob = bpy.data.objects.new('Mach collar' if collar else 'Equatorial blast',mesh)
    s.collection.objects.link(ob)
    ob.visible_shadow = False
    g = Graph(ob.name)
    p = g.coords()
    h = g.noise(p,37,4,.64,.25)
    flux = g.node('Attribute',attribute_name='flux').outputs['Fac']
    fac = g.math('ADD',.38,g.facing())
    if collar:
        col = (.24,1,.49,1)
        keys = [(84,0),(87,32),(120,12),(162,5),(175,0)]
        ob.rotation_euler = (0,pi/2,0)
        for f in range(84,176):
            a = .04+2.58*((f-84)/91)**.85
            r = 10.54 + (f-84)*.014
            key(ob,'location',f,(-r*cos(a),0,0))
            key(ob,'scale',f,(r*sin(a),)*3)
    else:
        col = (1,.47,.154,1)
        keys = [(181,0),(184,55),(204,26),(236,12),(240,135),(242,12),(253,4),(285,0)]
        v = eye(240).normalized()
        normal = Vector((.18,0,1))
        normal.y = -(normal.x*v.x+v.z)/v.y
        ob.rotation_euler = normal.to_track_quat('Z','Y').to_euler()
        for f in [181,182,240,286]:
            r = max(.0001,(f-182)/58*eye(240).length/(1-.245*.047))
            key(ob,'scale',f,(r,)*3)
        for curve in ob.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = 'LINEAR'
    mat = g.finish(g.emit(col,g.mul(flux,fac,h,g.keys(keys))), True, True)
    mesh.materials.append(mat)
    key(ob,'hide_render',keys[0][0]-1,True)
    key(ob,'hide_render',keys[0][0],False)
    key(ob,'hide_render',keys[-1][0],True)


wave(True)
wave(False)

# Direct light sampling for the mantle and beam. Small emitters still contribute
# via BSDF paths without rebuilding a light tree for every chip and plate.
for mat in bpy.data.materials:
    if mat.name not in ('02 • Mantle','White lance'):
        mat.cycles.emission_sampling = 'NONE'
s.use_nodes = True
tree = s.node_tree
tree.nodes.clear()
def comp(name, x, source=None):
    node = tree.nodes.new('CompositorNode'+name)
    node.location = (x,0)
    if source:
        tree.links.new(source.outputs[0],node.inputs[0])
    return node

layers = comp('RLayers',0)
fog = comp('Glare',260,layers)
fog.glare_type = 'FOG_GLOW'
fog.quality = 'MEDIUM'
fog.inputs['Threshold'].default_value = 1.8
fog.inputs['Strength'].default_value = .22
fog.inputs['Size'].default_value = .44
flare = comp('Glare',540,fog)
flare.glare_type = 'STREAKS'
flare.quality = 'MEDIUM'
flare.inputs['Streaks'].default_value = 2
flare.inputs['Streaks Angle'].default_value = 0
flare.inputs['Threshold'].default_value = 3.5
flare.inputs['Iterations'].default_value = 4
flare.inputs['Fade'].default_value = .94
animate(flare.inputs['Strength'],[(1,.025),(82,.03),(84,.16),(97,.022),(181,.035),(238,.035),(240,.34),(244,.028)])
iris = comp('Exposure',820,flare)
animate(iris.inputs['Exposure'],[(1,.02),(80,.02),(86,-.47),(130,-.22),(175,-.62),(185,-1.55),(210,-.85),(235,-.23),(239,-.22),(240,-2.65),(242,-1.63),(249,-.27),(290,.25),(342,.43),(359,-9),(360,-20)])
comp('Composite',1050,iris)
for f,name in [(68,'Ingress'),(84,'Contact'),(176,'Rupture'),(182,'Wavefront'),(240,'Lens'),(343,'Fade')]:
    s.timeline_markers.new(name,frame=f)
s.frame_set(1)
s.render.filepath = '/tmp/blender_frames/'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'scene/primary_ignition.blend'),compress=True)
