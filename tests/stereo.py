import array
import math
import sys

samples = array.array('h', sys.stdin.buffer.read())
assert len(samples) == 48000 * 6 * 2
left, right = samples[::2], samples[1::2]
assert left != right
for channel in (left, right):
    peak = max(map(abs, channel))
    rms = math.sqrt(sum(x*x for x in channel) / len(channel))
    assert 500 < rms < 20000 and peak < 32767
    print("Decoded samples",len(channel),"peak",peak,"RMS",round(rms,2))
