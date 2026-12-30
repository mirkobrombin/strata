# cut.py HEIGHTS OUTPUT: the part of data/etopo5.i16 that the calculation reads, from 100 to 290 degrees east and from 76 degrees south to 66 north:
# 2280 by 1704 little-endian i16, metres, from the south-west corner to the east and then to the north.
import sys
wide, west, south = 4320, 100 * 12, (90 - 76) * 12
raw = open(sys.argv[1], 'rb').read()
with open(sys.argv[2], 'wb') as f:
    for row in range(south, south + 1704): f.write(raw[(row * wide + west) * 2:(row * wide + west + 2280) * 2])
