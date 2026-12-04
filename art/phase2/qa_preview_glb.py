#!/usr/bin/env python3
"""QA interno rapido (nao e evidencia): importa GLBs e renderiza miniatura Cycles de 2 vistas.
Uso: blender -b -P art/phase2/qa_preview_glb.py -- out.jpg a.glb [b.glb ...]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out = Path(argv[0])
glbs = argv[1:]
tmp = []
for gi, g in enumerate(glbs):
    for view in range(2):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=g)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'
        sc.cycles.samples = 12
        sc.cycles.use_denoising = False
        sc.render.resolution_x = 420
        sc.render.resolution_y = 420
        sc.view_settings.view_transform = 'AgX'
        w = bpy.data.worlds.new('W')
        sc.world = w
        w.use_nodes = True
        w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.42, 0.5, 1)
        w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
        ld = bpy.data.lights.new('Sun', 'SUN')
        ld.energy = 4.0
        lo = bpy.data.objects.new('Sun', ld)
        lo.rotation_euler = (math.radians(50), 0, math.radians(-35))
        sc.collection.objects.link(lo)
        mn = Vector((1e9,) * 3)
        mx = Vector((-1e9,) * 3)
        for o in sc.objects:
            if o.type == 'MESH':
                for c in o.bound_box:
                    p = o.matrix_world @ Vector(c)
                    mn = Vector(map(min, mn, p))
                    mx = Vector(map(max, mx, p))
        ctr = (mn + mx) / 2
        size = max(mx - mn)
        cd = bpy.data.cameras.new('C')
        cam = bpy.data.objects.new('C', cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
        ang = -0.55 if view == 0 else 2.2
        cam.location = ctr + Vector((math.sin(ang) * size * 1.7, -math.cos(ang) * size * 1.7, size * 0.35))
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cd.lens = 50
        p = out.parent / f'_qa_{gi}_{view}.png'
        sc.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        tmp.append(p)

# monta folha com numpy via imagens Blender
import numpy as np
imgs = []
for p in tmp:
    im = bpy.data.images.load(str(p))
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    imgs.append(a)
rows = [np.concatenate(imgs[i:i + 2], axis=1) for i in range(0, len(imgs), 2)]
sheet = np.concatenate(rows[::-1], axis=0)
h, wd = sheet.shape[:2]
ni = bpy.data.images.new('sheet', wd, h)
ni.pixels.foreach_set(sheet.ravel())
ni.filepath_raw = str(out)
ni.file_format = 'JPEG'
ni.save()
for p in tmp:
    p.unlink()
print('QA sheet', out)
