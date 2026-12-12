import base64
import copy
import hashlib
import json
import os
import struct
import subprocess
import tempfile
from pathlib import Path

cook = Path(os.environ["TMPDIR"])/"cook"


def run(*args, fail=False):
    result = subprocess.run([cook, *args], stdout=subprocess.PIPE, timeout=15)
    if fail:
        assert result.returncode == 4 and not result.stdout, result.returncode
    else:
        result.check_returncode()
    return result.stdout


def pack(doc, payload):
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    payload += bytes(-len(payload) % 4)
    return (struct.pack("<4sIIII", b"glTF", 2, 28+len(header)+len(payload), len(header), 0x4e4f534a)
            + header + struct.pack("<II", len(payload), 0x004e4942) + payload)


def fixture(code, kind):
    body = b"".join(struct.pack("<8f", x, y, 0, 0, 0, 1, x, y) for x, y in ((-1, 0), (1, 0), (0, 1)))
    indices = struct.pack("<3"+kind, 0, 1, 2)
    doc = dict(asset=dict(version="2.0"), buffers=[dict(byteLength=len(body)+len(indices))],
               bufferViews=[dict(buffer=0, byteLength=len(body), byteStride=32),
                            dict(buffer=0, byteOffset=len(body), byteLength=len(indices))],
               accessors=[dict(bufferView=0, byteOffset=o, count=3, componentType=5126, type=t)
                          for o, t in [(0, "VEC3"), (12, "VEC3"), (24, "VEC2")]],
               materials=[dict(name="stone")],
               meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3, material=0)])])
    doc["accessors"].append(dict(bufferView=1, count=3, componentType=code, type="SCALAR"))
    return doc, body+indices


with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as tmp:
    root = Path(tmp)
    obj, glb = root/"a.obj", root/"a.glb"
    obj.write_text("v -1 0 0\nv 1 0 0\nv 0 1 0\nvt -1 0\nvt 1 0\nvt 0 1\nvn 0 0 1\nusemtl stone\nf 1/1/1 2/2/1 3/3/1\n")
    expected = run(obj)
    for code, kind in [(5121, "B"), (5123, "H"), (5125, "I")]:
        doc, data = fixture(code, kind)
        blob = pack(doc, data)
        glb.write_bytes(blob)
        assert run(glb) == expected
    run("--import", glb, "wall", root)
    assert (root/("glb3-"+hashlib.sha256(blob).hexdigest()+".key")).is_file()
    assert run("--read", "wall", root) == expected
    direct = copy.deepcopy(doc)
    del direct["meshes"][0]["primitives"][0]["indices"]
    glb.write_bytes(pack(direct, data))
    assert run(glb) == expected
    for collection, idx, field, value in [
        ("accessors", 0, "count", True), ("accessors", 0, "count", 3.5),
        ("accessors", 0, "byteOffset", 2), ("accessors", 1, "count", 2),
        ("accessors", 0, "normalized", True), ("accessors", 0, "sparse", {}),
        ("accessors", 3, "componentType", 5126), ("bufferViews", 1, "byteLength", 5),
        ("bufferViews", 0, "byteStride", 8), ("buffers", 0, "uri", "external.bin"),
        ("buffers", 0, "byteLength", 20000000)]:
        bad = copy.deepcopy(doc)
        bad[collection][idx][field] = value
        glb.write_bytes(pack(bad, data))
        run(glb, fail=True)
    for invalid in [blob[:-1], blob[:20], blob+b"extra", pack(doc, data[:-4]+struct.pack("<I", 3)),
                    pack(doc, struct.pack("<f", float("nan"))+data[4:])]:
        glb.write_bytes(invalid)
        run(glb, fail=True)
    run("--import", glb, "wall", root, fail=True)
    assert run("--read", "wall", root) == expected
    pbr = dict(baseColorFactor=[1, 0, .5, 1], metallicFactor=1, roughnessFactor=.25)
    doc["materials"][0]["pbrMetallicRoughness"] = pbr
    glb.write_bytes(pack(doc, data))
    shaded = run(glb)
    assert shaded[:-4] == expected[:-4]
    assert struct.unpack_from("<I", shaded, len(shaded)-4)[0] == 0x80000000 | 127 | 64<<14 | 31<<21 | 8<<26
    for field, value in [("metallicFactor", 1.1), ("roughnessFactor", True), ("baseColorFactor", [1,1,1]),
                         ("baseColorFactor", [0,1,0,.4]), ("baseColorTexture", {"index":0})]:
        bad = copy.deepcopy(doc)
        bad["materials"][0]["pbrMetallicRoughness"][field] = value
        glb.write_bytes(pack(bad, data))
        run(glb, fail=True)
    print("Packed linear RGB and surface factors, rejected five unsupported materials")
    print("Matched OBJ and four binary layouts, rejected 16 malformed inputs and preserved cached geometry")
    gltf = root/"a.gltf"
    for mime in ["application/octet-stream", "application/gltf-buffer"]:
        doc["buffers"][0]["uri"] = "data:"+mime+";base64,"+base64.b64encode(data).decode()
        gltf.write_text(" \t\n"+json.dumps(doc))
        assert run(gltf) == shaded
        run("--import", gltf, "wall", root)
        assert run("--read", "wall", root) == shaded
    doc["buffers"][0]["byteLength"] -= 1
    gltf.write_text(json.dumps(doc))
    run(gltf, fail=True)
    for uri in ["external.bin", "data:application/octet-stream;base64,?", "https://example.invalid/a.bin"]:
        doc["buffers"][0]["uri"] = uri
        gltf.write_text(json.dumps(doc))
        run(gltf, fail=True)
    print("Embedded glTF matched GLB in both supported media types")
