import struct


def decode(raw, frame):
    start = frame * 67560
    words = struct.unpack_from("<16888i", raw, start + 8)
    grid = {}
    i = 0
    while i < len(words):
        count = words[i + 7]
        assert count in (0, 2)
        i += 8
        if not count:
            continue
        for j in range(6):
            pos = tuple(v / 4096 for v in words[i+3*j:i+3*j+3])
            offset = i + 18 + j * 5 + j // 3
            uv = tuple(v // 4096 for v in words[offset:offset+2])
            assert grid.setdefault(uv, pos) == pos
        i += 50
    assert len(grid) == 289
    return grid
