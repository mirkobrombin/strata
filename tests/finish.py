import statistics
import sys

frame = sys.stdin.buffer.read()
scale = 2 if len(frame) == 1920 * 1080 else 1
if len(frame) != 960 * 540 * scale * scale:
    sys.exit("Missing final trial frame")
shoulder = [frame[y*960*scale+x] for y in range(330*scale,520*scale) for x in range(60*scale,300*scale)]
contrast = statistics.pstdev(shoulder)
print("Finish shoulder luminance deviation",round(contrast,2))
if contrast < 8:
    sys.exit("No terrain detail at finish")
