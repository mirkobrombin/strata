import statistics
import sys

frame = sys.stdin.buffer.read()
if len(frame) != 960 * 540:
    sys.exit("Missing final trial frame")
shoulder = [frame[y*960+x] for y in range(330,520) for x in range(60,300)]
contrast = statistics.pstdev(shoulder)
print("Finish shoulder luminance deviation",round(contrast,2))
if contrast < 8:
    sys.exit("No terrain detail at finish")
