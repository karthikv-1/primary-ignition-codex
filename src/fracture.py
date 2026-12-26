"""Closed spherical Voronoi shells. Subdivide each great-circle fan on the unit sphere."""
import math
import bmesh
import bpy
import numpy as np
from scipy.spatial import SphericalVoronoi
from mathutils import Vector


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def cells(rng, count=84):
    i = np.arange(count)
    z = 1 - (2*i + 1)/count
    a = np.pi*(3 - np.sqrt(5))*i
    r = np.sqrt(1 - z*z)
    seeds = unit(np.stack([r*np.cos(a), r*np.sin(a), z], axis=1)
                 + rng.normal(0, .058, (count, 3)) - [.115, 0, 0])
    diagram = SphericalVoronoi(seeds)
    diagram.sort_vertices_of_regions()
    assert abs(sum(diagram.calculate_areas()) - 4*np.pi) < 1e-8
    for i, region in enumerate(diagram.regions):
        yield seeds[i], diagram.vertices[region]


def solid(name, seed, boundary, materials, steps=10):
    # Share all fan edges and use the same interpolation on both sides of every seam.
    directions, lookup, rim, triangles = [], {}, [], []
    def index(v):
        k = tuple(np.round(v, 9))
        if k not in lookup:
            lookup[k] = len(directions)
            directions.append(v)
        return lookup[k]

    for a, b in zip(boundary, np.roll(boundary, -1, axis=0)):
        grid = {}
        for i in range(steps+1):
            for j in range(steps-i+1):
                v = (steps-i-j)*seed + i*a + j*b
                grid[i, j] = index(v)
                if i and j:
                    triangles.append((grid[i-1, j], grid[i-1, j-1], grid[i, j-1]))
                    triangles.append((grid[i-1, j], grid[i, j-1], grid[i, j]))
        triangles.extend((grid[i, steps-i], grid[i, steps-i-1], grid[i+1, steps-i-1])
                         for i in range(steps))
        rim.extend(grid[steps-i, i] for i in range(steps))

    d = unit(np.asarray(directions))
    n = len(d)
    # A narrow bevel below the lip keeps the top edges coincident at rest.
    bevel = 9.967*unit(d[rim]*.986 + .014*seed)
    xyz = np.vstack([10*d, 8.9*d, bevel])
    bm = bmesh.new()
    verts = [bm.verts.new(p) for p in xyz]
    def face(indices, slot):
        f = bm.faces.new([verts[k] for k in indices])
        f.material_index = slot
        f.smooth = slot == 0
    for tri in triangles:
        face(tri, 0)
        face([k+n for k in reversed(tri)], 1)
    for i, p in enumerate(rim):
        j = (i+1) % len(rim)
        q = rim[j]
        face([p, q, 2*n+j, 2*n+i], 1)
        face([2*n+i, 2*n+j, q+n, p+n], 1)
    assert all(e.is_manifold for e in bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    # Signed tetrahedral moments give the volume centroid, including the bevel.
    mesh.calc_loop_triangles()
    ijk = np.empty(3*len(mesh.loop_triangles), dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", ijk)
    a, b, c = xyz[ijk.reshape(-1, 3)].transpose(1, 0, 2)
    w = np.einsum('ij,ij->i', a, np.cross(b, c))
    assert w.sum() > 0
    center = np.average((a+b+c)/4, axis=0, weights=w)
    normals = [Vector(v.co).normalized() for v in mesh.vertices]
    mesh.normals_split_custom_set([normals[loop.vertex_index] if loop.vertex_index < n
                                   else (0, 0, 0) for loop in mesh.loops])
    attr = mesh.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
    attr.data.foreach_set('vector', np.asarray(xyz/10, dtype='f').ravel())
    mesh.vertices.foreach_set('co', np.asarray(xyz-center, dtype='f').ravel())
    for mat in materials:
        mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(center)
    obj['volume'] = w.sum()/6
    return obj
