import base64
import copy
import json
import math
import os
import struct
import subprocess
import zlib
from pathlib import Path

w = Path(os.environ["TMPDIR"])
source = (w/"glaze.glb").read_bytes()
length = struct.unpack_from("<I", source, 12)[0]
scene = json.loads(source[20:20+length])
binary = source[28+length:]


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))


def png(width, height, paint):
    pixels = bytearray()
    for y in range(height):
        pixels.append(0)
        for x in range(width):
            pixels.extend(paint(x, y))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def pack(doc, payload):
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    payload += b"\0" * (-len(payload) % 4)
    return (struct.pack("<4sIIII", b"glTF", 2, 28+len(header)+len(payload), len(header), 0x4e4f534a)
            + header + struct.pack("<II", len(payload), 0x004e4942) + payload)


def fixture(image, uri=False):
    doc = copy.deepcopy(scene)
    payload = binary
    if uri:
        doc["images"] = [dict(uri="data:image/png;base64,"+base64.b64encode(image).decode())]
    else:
        doc["images"] = [dict(bufferView=len(doc["bufferViews"]), mimeType="image/png")]
        doc["bufferViews"].append(dict(buffer=0, byteLength=len(image), byteOffset=len(payload)))
        payload += image
        doc["buffers"][0]["byteLength"] = len(payload)
    doc["textures"] = [dict(source=0)]
    for mat in doc["materials"][:3]:
        mat["pbrMetallicRoughness"]["baseColorTexture"] = dict(index=0)
    return doc, payload


def cook(name, data, valid=True):
    path = w/(name+".glb")
    path.write_bytes(data)
    result = subprocess.run([w/"cook", path], stdout=subprocess.PIPE)
    assert result.returncode == (0 if valid else 4), (name, result.returncode)
    return result.stdout


checker = png(4, 2, lambda x, y: (255*((x+y) % 2), 128, 0))
cooked = cook("grid", pack(*fixture(checker)))
assert cooked[:4] == b"BVH4" and cooked == cook("uri", pack(*fixture(checker, True)))
words = memoryview(cooked)[8:].cast("i")
table = words[6]
assert words[table] == 6 and list(words[table+2:table+13:2]) == [0,-1,0,-1,0,-1]
assert list(words[-13:]) == [4,2]+[221*1024+x for x in (0,1023,0,1023,1023,0,1023,0,512,512,512)]
print("RGB10 checker, shared image and data URI matched", flush=True)


def enamel(x, y):
    u = x/1024
    v = y/512
    a = 2*math.pi*(u*12+.15*math.sin(12*math.pi*v))
    b = 2*math.pi*v*5
    k = math.cos(a)+math.cos(b)+math.cos(a+b)
    if min(abs(y-p) for p in (66, 75, 414, 423)) < 2:
        return 246, 165, 77
    if y < 66 or y > 423:
        return 42, 75, 117
    if abs(k-.12) < .15:
        return 249, 191, 121
    if k < .12:
        return 36, 76+int(14*math.cos(b)), 132
    return 245, 249, 250


pattern = png(1024, 512, enamel)
(w/"enamel.bvh").write_bytes(cook("enamel", pack(*fixture(pattern))))
for image in [checker[:-12], png(3, 2, enamel), checker[:45]+bytes([checker[45]^1])+checker[46:]]:
    cook("invalid", pack(*fixture(image)), False)
for arr, key, bad in [("textures","source",1), ("textures","sampler",0), ("images","uri","file:///"),
                      ("images","mimeType","image/jpeg"), ("images","bufferView",10000)]:
    doc, payload = fixture(checker)
    doc[arr][0][key] = bad
    cook("invalid", pack(doc, payload), False)
print("Rejected eight malformed or unsupported texture sources")

doc, payload = fixture(checker)
wide = bytearray(payload)
for acc in doc["accessors"]:
    if acc["type"] != "VEC2":
        continue
    block = doc["bufferViews"][acc["bufferView"]]
    for i in range(acc["count"]):
        at = block.get("byteOffset", 0) + acc["byteOffset"] + i*block["byteStride"]
        u, v = struct.unpack_from("<ff", payload, at)
        struct.pack_into("<ff", wide, at, u*4096, v*4096)
tiny = cook("tiny", pack(doc, wide))
flat = bytearray(tiny)
for j in range(1,12):
    struct.pack_into("<i", flat, len(flat)-4*j, 221*1024+512)


def render(blob, ok=True):
    result = subprocess.run([w/"devices", "--mesh"], input=blob, stdout=subprocess.PIPE, timeout=30)
    assert result.returncode == (0 if ok else 1)
    assert len(result.stdout) == (960*540*4 if ok else 0)
    return result.stdout


assert render(tiny) == render(flat)
node = 0
while words[node+7] == 0:
    node += 8
slot = node + 8 + 9*words[node+7] + 15
for key, value in [(table, 0), (table, 2147483647), (slot, 6), (table+2, 1),
                   (table+4, -2), (table+13, 3), (table+14, 2048)]:
    corrupt = bytearray(cooked)
    struct.pack_into("<i", corrupt, 8+key*4, value)
    render(corrupt, False)
print("Minified 4096-repeat checker matched linear mean. Rejected seven corrupt archives.")
