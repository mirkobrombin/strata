# places.py PAGE.html OUTPUT.csv ADDRESS: name, latitude and longitude of the buoys in the Pacific from the page of NOAA on an event, before any record is
# downloaded. It prints only how many there are.
import html
import re
import sys

page, output, address = sys.argv[1:]
text = re.sub(r'<!--.*?-->', '', open(page, errors='replace').read(), flags=re.S)
words = html.unescape(re.sub(r'<[^>]+>', ' ', text)).split()
place = {}
for i, word in enumerate(words[:-4]):
    if not re.fullmatch(r'\d{5}', word) or word in place:
        continue
    try:
        depth, latitude, longitude = (float(field) for field in words[i + 1:i + 4])
    except ValueError:
        continue
    if 1000 < depth < 9000 and -76 < latitude < 66 and 100 < longitude % 360 < 290:
        place[word] = latitude, longitude
with open(output, 'w') as file:
    file.write(f'# Where the buoys are, from {address}\nbuoy,latitude,longitude\n')
    for name in sorted(place):
        file.write('%s,%g,%g\n' % (name, *place[name]))
print(len(place))
