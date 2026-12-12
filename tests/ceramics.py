import json
import math
import os
import struct
from pathlib import Path

w = Path(os.environ["TMPDIR"])
payload = bytearray()
views = []
accessors = []
parts = []


def add_view(data, **options):
    offset = len(payload)
    payload.extend(data)
    views.append(dict(buffer=0, byteLength=len(data), byteOffset=offset, **options))
    return len(views)-1


def accessor(view, count, shape, component=5126, **options):
    accessors.append(dict(bufferView=view, count=count, type=shape, componentType=component, **options))
    return len(accessors)-1


def vessel(x, z, height, radius, ribs, material, neck):
    rings = [(0, .05), (0, .58), (.016, .59), (.03, .57)]
    for j in range(25):
        t = j/24
        rings.append((.035+t*.76, .58+.43*math.sin(math.pi*t)**.77 - (.58-neck)*t*t))
    rings.extend([(.84, neck*.91), (.945, neck*.91), (.957, neck), (.98, neck), (1, neck*1.04),
                  (1, neck*.86), (.98, neck*.82), (.84, neck*.81), (.78, neck*.88), (.74, .01)])
    n = 160
    points = []
    vertex = bytearray()
    for j, (y, r) in enumerate(rings):
        for i in range(n+1):
            u = i/n
            a = math.tau*u
            ripple = .042*math.sin(a*ribs+y*3)*math.sin(math.pi*y/.84)**2 if y < .84 else 0
            rho = radius*(r+ripple)
            prev = rings[max(0, j-1)]
            nxt = rings[min(j+1, len(rings)-1)]
            dr = (nxt[1]-prev[1])*radius
            dh = (nxt[0]-prev[0])*height
            twist = .042*ribs*math.cos(a*ribs+y*3)*math.sin(math.pi*y/.84)**2/r if y < .84 else 0
            normal = (dh*(math.cos(a)+twist*math.sin(a)), -dr, dh*(math.sin(a)-twist*math.cos(a)))
            p = (x+rho*math.cos(a), height*y, z+rho*math.sin(a))
            points.append(p)
            vertex.extend(struct.pack("<8f", *p, *(k/math.hypot(*normal) for k in normal), u, y))
    v = add_view(vertex, byteStride=32, target=34962)
    attrs = dict(POSITION=accessor(v, len(points), "VEC3", min=list(map(min, zip(*points))), max=list(map(max, zip(*points)))),
                 NORMAL=accessor(v, len(points), "VEC3", byteOffset=12),
                 TEXCOORD_0=accessor(v, len(points), "VEC2", byteOffset=24))
    for band in [False, True]:
        indices = bytearray()
        for j in range(len(rings)-1):
            if (j in (1, 2, 29, 31, 32, 33, 34)) != band:
                continue
            for i in range(n):
                a = j*(n+1)+i
                b = a+n+1
                indices.extend(struct.pack("<6H", a, b, a+1, b, b+1, a+1))
        v = add_view(indices, target=34963)
        parts.append(dict(attributes=attrs, indices=accessor(v, len(indices)//2, "SCALAR", 5123),
                          material=3 if band else material))


vessel(-1.45, -.8, 2.45, .79, 24, 0, .34)
vessel(-.18, .64, 3.65, .9, 36, 1, .47)
vessel(1.34, .25, 1.74, .87, 30, 2, .63)
for suffix, matte in [("glaze", False), ("matte", True)]:
    materials = []
    for color, metal, rough in [([.69,.55,.41],0,.22), ([.014,.18,.17],.16,.19),
                                ([.043,.061,.099],.22,.26), ([.97,.53,.15],1,.23)]:
        materials.append(dict(pbrMetallicRoughness=dict(baseColorFactor=color+[1],
                              metallicFactor=0 if matte else metal, roughnessFactor=.95 if matte else rough)))
    doc = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0)],
               buffers=[dict(byteLength=len(payload))], bufferViews=views, accessors=accessors,
               materials=materials, meshes=[dict(primitives=parts)])
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    blob = (struct.pack("<4sIIII", b"glTF", 2, 28+len(header)+len(payload), len(header), 0x4e4f534a)
            + header + struct.pack("<II", len(payload), 0x004e4942) + payload)
    (w/(suffix+".glb")).write_bytes(blob)
