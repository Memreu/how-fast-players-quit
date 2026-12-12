import json,pandas as pd
raw=json.load(open('veri/ham/raw_series.json')); meta=pd.read_csv('veri/meta.csv',dtype={'appid':str})
rows=[]
for _,m in meta.iterrows():
    s=[r for r in raw[m.appid]['series'] if r[0]>=m.cikis_ay]
    first6=[r for r in s[:6] if r[1]]
    pk=max(first6,key=lambda r:r[1])
    idx=s.index(pk); after=len(s)-1-idx
    rows.append(dict(appid=m.appid,oyun=m.oyun,grup=m.grup,tur=m.cikis_turu,ilk=s[0][0],zirve_ay=pk[0],zirve=round(pk[1]),ay_sonra=after))
d=pd.DataFrame(rows)
d['dahil']=(d.tur=='Tam')&(d.zirve>=10000)&(d.ay_sonra>=24)
pd.set_option('display.width',200); print(d.to_string()); print(d[d.dahil].grup.value_counts())
d.to_csv('veri/screening.csv',index=False)
