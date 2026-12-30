# buoys.py FOLDER OUTPUT: the records of the buoys as one table with a row for each minute from one hour before the
# earthquake to 30 hours after it. The same steps for every buoy:
# 1. the level is the residual column of NOAA, which is the record minus the tide that NOAA fitted on the whole deployment;
# 2. records marked 9999 are left out;
# 3. the records of one minute (up to four) become their mean;
# 4. the mean of the 12 hours before the earthquake is taken away.
import glob,os,re,sys,html,math
folder,out=sys.argv[1:]
page=open(folder+'/page.html',errors='replace').read()
page=re.sub(r'<!--.*?-->','',page,flags=re.S)
words=html.unescape(re.sub(r'<[^>]+>',' ',page)).split()
place={}
for i,w in enumerate(words[:-4]):
    if re.fullmatch(r'\d{5}',w):
        try: d,la,lo=float(words[i+1]),float(words[i+2]),float(words[i+3])
        except ValueError: continue
        if 1000<d<9000 and abs(la)<=90 and abs(lo)<=180 and w not in place: place[w]=(d,la,lo)
place['55023']=(4595.0,-14.8,153.58)  # the page has the longitude 53.58, in Madagascar. The data buoy center has the station at 153.5 east
origin=69+(5*3600+46*60+24)/86400+1  # day of the year, where 1 January is 1
table={}; stations=[]
for f in sorted(glob.glob(folder+'/dart*meter.txt')):
    name=os.path.basename(f)[4:9]; bins={}; before=[]; text=open(f,errors='replace').read()
    if text.startswith('<'): print(name,'has no file at NOAA'); continue
    for l in text.splitlines():
        p=l.split()
        if len(p)<10 or not re.fullmatch(r'[\d.]+',p[0]): continue
        level=float(p[9])
        if abs(level)>90 or abs(float(p[7]))>9000: continue
        day=int(p[3]) if p[2]=='3' else None
        if day is None: continue
        t=((day+59)*86400+int(p[4])*3600+int(p[5])*60+float(p[6])-origin*86400)/60
        if -720<=t<0: before.append(level)
        m=round(t)
        if -60<=m<=1800: bins.setdefault(m,[]).append(level)
    if not before or not bins: print(name,'has no records'); continue
    zero=sum(before)/len(before); noise=math.sqrt(sum((x-zero)**2 for x in before)/len(before))
    table[name]={m:sum(v)/len(v)-zero for m,v in bins.items()}
    stations.append((name,)+place[name]+(noise,len(table[name])))
# out/records/NAME.csv and NAME-noise.csv are for the comparison only. out/data/stations.csv has the places and nothing measured.
with open(out+'/records/tohoku.csv','w') as f:
    f.write('# Level of the sea at deep-ocean buoys after the earthquake of 11 March 2011, 05:46:24 UTC, in metres, without the tide.\n# NOAA National Centers for Environmental Information, https://www.ngdc.noaa.gov/hazard/dart/2011honshu_dart.html\n')
    f.write('minute,'+','.join(s[0] for s in stations)+'\n')
    for m in range(-60,1801): f.write(str(m)+','+','.join('%.4f'%table[s[0]][m] if m in table[s[0]] else '' for s in stations)+'\n')
with open(out+'/records/tohoku-noise.csv','w') as f:
    f.write('# Root mean square of the level in the 12 hours before the earthquake, and minutes with a record. Only the comparison reads this.\nbuoy,noise_m,minutes\n')
    for s in stations: f.write('%s,%.4f,%d\n'%(s[0],s[4],s[5]))
with open(out+'/data/stations.csv','w') as f:
    f.write('# Where the buoys are, from https://www.ngdc.noaa.gov/hazard/dart/2011honshu_dart.html\n# The page has the longitude 53.58 for 55023, in Madagascar. The National Data Buoy Center has the station at 153.5 east.\nbuoy,latitude,longitude\n')
    for s in stations: f.write('%s,%g,%g\n'%(s[0],s[2],s[3]))
print(len(stations))
