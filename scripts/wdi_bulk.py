import csv,io,json,zipfile,urllib.request,datetime,pathlib,hashlib
codes={'SLV','PER','DOM','PAN'}
metrics={'NV.AGR.TOTL.ZS','NV.AGR.TOTL.CD','NV.AGR.TOTL.KD.ZG','AG.PRD.CROP.XD','AG.YLD.CREL.KG','SL.AGR.EMPL.ZS','AG.LND.AGRI.ZS'}
url='https://databank.worldbank.org/data/download/WDI_CSV.zip'
with urllib.request.urlopen(url,timeout=120) as r: raw=r.read()
now=datetime.datetime.now(datetime.timezone.utc)
values={m:{c:{} for c in sorted(codes)} for m in sorted(metrics)}
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 name=next(n for n in z.namelist() if n.rsplit('/',1)[-1]=='WDICSV.csv')
 with z.open(name) as f:
  for row in csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig')):
   c,m=row['Country Code'],row['Indicator Code']
   if c not in codes or m not in metrics:continue
   for y in range(2014,now.year+1):
    v=row.get(str(y),'').strip()
    if v:
     import math
     x=float(v)
     if not math.isfinite(x):raise ValueError('Invalid WDI value')
     values[m][c][str(y)]=x
coverage={m:{c:len(v) for c,v in a.items()} for m,a in values.items()}
print(json.dumps(coverage),flush=True)
if not all(n>0 for a in coverage.values() for n in a.values()):raise RuntimeError('Incomplete WDI coverage')
p=pathlib.Path('docs/data/wdi-snapshot.json')
old=json.loads(p.read_text(encoding='utf-8'))['values'] if p.exists() else {}
lost=[(m,c,y) for m,a in old.items() if m in metrics for c,v in a.items() if c in codes for y in v if y not in values[m][c]]
if lost:raise RuntimeError('Published observations missing in the new archive: '+str(lost[:5]))
if values==old:print('No changes in WDI')
else:p.write_text(json.dumps({'source':'World Bank WDI bulk CSV','url':url,'retrievedAt':now.isoformat(),'sha256':hashlib.sha256(raw).hexdigest(),'values':values,'coverage':coverage},ensure_ascii=False),encoding='utf-8')
