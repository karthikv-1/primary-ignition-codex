"""Linear-light Cycles materials. All noise is sampled in the rest frame of the mesh."""
import bpy


def animate(socket, keys):
    for f, v in keys:
        socket.default_value = v
        socket.keyframe_insert('default_value', frame=f)
    return socket


class Graph:
    def __init__(self, name, world=False):
        self.mat = (bpy.data.worlds if world else bpy.data.materials).new(name)
        self.mat.use_nodes = True
        self.tree = self.mat.node_tree
        self.tree.nodes.clear()
        self.output = self.node('OutputWorld' if world else 'OutputMaterial')

    def plug(self, socket, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.tree.links.new(v, socket)
        else:
            socket.default_value = v

    def node(self, kind, inputs=None, **attrs):
        node = self.tree.nodes.new('ShaderNode'+kind)
        for k, v in attrs.items():
            setattr(node, k, v)
        for k, v in (inputs or {}).items():
            self.plug(node.inputs[k], v)
        return node

    def finish(self, surface, transparent=False, additive=False):
        if transparent is not False:
            clear = self.node('BsdfTransparent').outputs[0]
            if additive:
                surface = self.node('AddShader', {0:clear, 1:surface}).outputs[0]
            else:
                surface = self.node('MixShader', {0:transparent, 1:clear, 2:surface}).outputs[0]
        self.plug(self.output.inputs[0], surface)
        # Position nodes by distance from the output.
        levels, rows = {}, {}
        def place(n, depth):
            if levels.get(n, -1) >= depth:
                return
            levels[n] = depth
            for inp in n.inputs:
                for link in inp.links:
                    place(link.from_node, depth+1)
        place(self.output, 0)
        for node, depth in levels.items():
            node.location = (380-depth*300, -rows.get(depth, 0))
            rows[depth] = rows.get(depth, 0) + 180 + 25*len(node.inputs)
        return self.mat

    def math(self, op, a, b=0, clamp=False):
        return self.node('Math', {0:a, 1:b}, operation=op, use_clamp=clamp).outputs[0]

    def mul(self, *args):
        v = args[0]
        for b in args[1:]:
            v = self.math('MULTIPLY', v, b)
        return v

    def keys(self, keys):
        return animate(self.node('Value').outputs[0], keys)

    def ramp(self, fac, stops):
        node = self.node('ValToRGB', {0:fac})
        e = node.color_ramp.elements
        e.remove(e[1])
        for i, (x, rgb) in enumerate(stops):
            p = e.new(x) if i else e[0]
            p.position = x
            p.color = (*rgb, 1)
        return node.outputs[0]

    def noise(self, p, scale, detail=4, rough=.62, warp=0):
        return self.node('TexNoise', {'Vector':p,'Scale':scale,'Detail':detail,
                                      'Roughness':rough,'Distortion':warp}).outputs[0]

    def coords(self, kind='Generated'):
        return self.node('TexCoord').outputs[kind]

    def emit(self, color, strength):
        return self.node('Emission', {0:color, 1:strength}).outputs[0]

    def facing(self):
        return self.node('LayerWeight', {0:.5}).outputs['Facing']


def earth():
    g = Graph('01 • Archipelagos | immobile crust coordinates')
    p = g.node('Attribute', attribute_name='rest').outputs['Vector']
    h = g.noise(p, 2.15, 9, .63, .38)
    micro = g.noise(p, 90, 4, .66)
    lat = g.math('ABSOLUTE', g.node('SeparateXYZ', {0:p}).outputs['Z'])
    land = g.ramp(h, [(0,(.001,.004,.016)),(.43,(.004,.027,.087)),(.508,(.011,.072,.17)),
                      (.519,(.028,.19,.22)),(.522,(.25,.21,.107)),(.532,(.061,.098,.044)),
                      (.56,(.117,.139,.069)),(.59,(.29,.21,.122)),(.63,(.43,.35,.23)),
                      (.68,(.8,.8,.72))])
    ice = g.math('MULTIPLY', g.math('SUBTRACT',g.math('ADD',lat,g.mul(.29,h)),1.018),32,True)
    color = g.node('MixRGB',{0:ice,1:land,2:(.8,.89,.96,1)}).outputs[0]
    dry = g.keys([(1,0),(169,0),(208,.49),(263,.94)])
    rock = g.ramp(micro,[(.29,(.004,.003,.003)),(.55,(.056,.039,.028)),(.73,(.21,.15,.105))])
    color = g.node('MixRGB',{0:dry,1:color,2:rock}).outputs[0]
    mask = g.math('GREATER_THAN',h,.52)
    relief = g.math('ADD',g.math('MAXIMUM',.52,h),g.mul(.026,g.math("MAXIMUM",dry,mask),micro))
    normal = g.node('Bump',{'Height':relief,'Strength':.43,'Distance':.16}).outputs[0]
    rough = g.math('ADD',.235,g.mul(.56,g.math("MAXIMUM",dry,mask)))
    return g.finish(g.node('BsdfPrincipled',{'Base Color':color,'Roughness':rough,
                       'Normal':normal,'Emission Color':color,'Emission Strength':.048}).outputs[0])


def lava(core=False, chip=False):
    g = Graph('02 • Mantle' if core else '03 • Cooling scoria' if chip else '04 • Basalt fault')
    p = g.coords()
    h = g.noise(p, 5 if core else 7, 6, .68, .5)
    col = g.ramp(h,[(.22,(.001,0,0)),(.42,(.014,.0004,0)),(.505,(.2,.014,.0003)),
                    (.56,(1,.17,.008)),(.635,(1,.59,.18)),(.74,(1,.92,.69))])
    if not chip:
        crust = g.noise(p, 24, 4, .65, .35)
        mask = g.math('MULTIPLY',g.math('SUBTRACT',crust,.424 if core else .47),10,True)
        col = g.node('MixRGB',{0:mask,1:(.0008,.00004,0,1),2:col}).outputs[0]
    if core:
        power = [(84,0),(101,5),(154,15),(174,26),(182,90),(192,34),(212,10),(245,2.5),(283,.48),(326,.04),(360,0)]
    elif chip:
        power = [(130,0),(151,5),(185,17),(243,6),(302,2),(360,.1)]
    else:
        power = [(84,0),(103,12),(157,32),(184,50),(202,10),(239,2.8),(293,1.6),(340,.6),(360,0)]
    normal = g.node('Bump',{'Height':h,'Strength':.7,'Distance':.095}).outputs[0]
    strength = g.keys(power)
    if chip:
        strength = g.mul(strength, g.math('POWER',g.facing(),1.6))
    return g.finish(g.node('BsdfPrincipled',{'Base Color':(.023,.011,.007,1),'Roughness':.83,
                       'Normal':normal,'Emission Color':col,'Emission Strength':strength}).outputs[0])


def atmosphere(cloud=False):
    g = Graph('05 • Cyclonic deck' if cloud else '06 • Blue scattering')
    p = g.coords()
    x = g.node('SeparateXYZ',{0:p}).outputs[0]
    front = g.keys([(84,-.09),(94,.065),(117,.36),(148,.86),(171,1.12)])
    keep = g.math('MULTIPLY',g.math('SUBTRACT',x,front),14,True)
    if cloud:
        q = g.node('VectorMath',{0:p,1:(1,1,1.9)},operation='MULTIPLY').outputs[0]
        bands = g.noise(q, 5.1, 8, .64, 1.15)
        fine = g.noise(p, 52, 5, .59, .34)
        h = g.math('ADD',bands,g.mul(.47,fine))
        cover = g.math('MULTIPLY',g.math('SUBTRACT',h,.724),6.8,True)
        surf = g.node('BsdfDiffuse',{0:(.81,.87,.97,1)}).outputs[0]
        return g.finish(surf, g.mul(cover,keep))
    face = g.facing()
    blue = g.math('POWER',face,3.4)
    # Soften the exterior silhouette and boost the optical path near the solid limb.
    fall = g.math('MULTIPLY',g.math('SUBTRACT',1,face),5,True)
    light = g.math('ADD',.09,g.mul(1.46,x))
    return g.finish(g.emit((.105,.44,1,1),g.mul(blue,keep,fall,light,1.48,g.keys([(84,1),(117,.78),(151,0)]))),True,True)


def space():
    g = Graph('Deep sky', True)
    p = g.coords('Normal')
    stars = g.node('TexVoronoi', {0:p,'Scale':92},distance='EUCLIDEAN')
    radius = stars.outputs['Distance']
    star = g.math('MULTIPLY',g.math('SUBTRACT',.038,radius),48,True)
    weight = g.math('POWER', stars.outputs['Color'], 4)
    # Camera-only stars avoid sampling bright points as world lighting.
    vis = g.node('LightPath').outputs['Is Camera Ray']
    power = g.math('ADD',.001,g.mul(star,weight,vis,8))
    return g.finish(g.node('Background',{0:(.67,.81,1,1),1:power}).outputs[0])
