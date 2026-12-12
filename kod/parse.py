"""1) SteamCharts sayfalarını indirir (veri/ham/html/), 2) aylık tabloları veri/ham/raw_series.json'a yazar.
Kullanım: python kod/parse.py [--indir]"""
import sys, os, csv, time, urllib.request
if '--indir' in sys.argv:
    os.makedirs('veri/ham/html', exist_ok=True)
    for row in csv.DictReader(open('veri/meta.csv', encoding='utf-8')):
        p = f"veri/ham/html/{row['appid']}.html"
        if not os.path.exists(p):
            req = urllib.request.Request(f"https://steamcharts.com/app/{row['appid']}", headers={'User-Agent': 'Mozilla/5.0'})
            open(p, 'wb').write(urllib.request.urlopen(req).read()); time.sleep(1)
import re,glob,os,json,html
from datetime import datetime
out={}
for f in glob.glob('veri/ham/html/*.html'):
    s=open(f,encoding='utf-8').read()
    name=html.unescape(re.search(r'<title>(.*?) - Steam Charts',s).group(1))
    rows=re.findall(r'<td class="month-cell left">\s*(\w+ \d{4})\s*</td>\s*<td class="right num-f">([\d.]+|-)</td>.*?<td class="right num">(\d+|-)</td>',s,re.S)
    ser=[]
    for m,a,p in rows:
        d=datetime.strptime(m,'%B %Y')
        ser.append((d.strftime('%Y-%m'),float(a) if a!='-' else None,int(p) if p!='-' else None))
    ser.sort()
    out[os.path.basename(f)[:-5]]={'name':name,'series':ser}
json.dump(out,open('veri/ham/raw_series.json','w'))
for k,v in sorted(out.items(),key=lambda x:x[1]['series'][0][0]):
    s=v['series']; mx=max(s,key=lambda r:r[1] or 0)
    print(k,v['name'][:30].ljust(30),s[0][0],s[-1][0],len(s),'peakAvg',round(mx[1]),mx[0])
