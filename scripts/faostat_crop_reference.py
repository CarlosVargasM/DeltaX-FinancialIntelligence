"""Central numerical FAOSTAT QCL crop production/harvested area archive.
No yield is inferred from incompatible units. Store one country file per country.
"""
import argparse,csv,hashlib,io,json,math,shutil,tempfile,zipfile
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen

FILE='Production_Crops_Livestock_E_All_Data_(Normalized).zip'
SOURCES=('https://bulks-faostat.fao.org/production/'+FILE,
         'https://fenixservices.fao.org/faostat/static/bulkdownloads/'+FILE)
DEFAULT_COUNTRIES=('El Salvador','Peru','Dominican Republic','Panama')

def extract(rows,countries):
    grouped=defaultdict(dict)
    names={}
    for row in rows:
        area=row['Area']
        if area not in countries: continue
        element=row['Element']
        if element not in ('Area harvested','Production'): continue
        if row['Unit'] != ('ha' if element=='Area harvested' else 't'): continue
        try: value=float(row['Value']);year=int(row['Year'])
        except (TypeError,ValueError): continue
        if not math.isfinite(value) or value<0:continue
        country=row['Area Code (M49)'].strip("'").zfill(3)
        item=row['Item Code'].strip("'")
        names[country]=area
        key=(country,item,year)
        record=grouped.setdefault(key,{'item':row['Item'],'values':{}})
        if record['item']!=row['Item']: raise ValueError('Conflicting item labels')
        val={'value':value,'flag':row.get('Flag','')}
        if element in record['values'] and record['values'][element]!=val:raise ValueError('Conflicting source observations')
        record['values'][element]=val
    result=defaultdict(dict)
    for (country,item,year),record in sorted(grouped.items()):
        series=result[country].setdefault(item,{'name':record['item'],'observations':[]})
        if series['name']!=record['item']:raise ValueError('Conflicting item labels')
        values=record['values']
        # Keep only crop item-years where harvested area and production are comparable.
        if 'Area harvested' in values and 'Production' in values and values['Area harvested']['value']>0:
            series['observations'].append({'year':year,'harvested_area_ha':values['Area harvested']['value'],
              'production_t':values['Production']['value'],'area_flag':values['Area harvested']['flag'],
              'production_flag':values['Production']['flag']})
    return {country:{'name':names[country],'items':{i:x for i,x in series.items() if x['observations']}}
             for country,series in result.items() if any(x['observations'] for x in series.values())}

def download(path):
    errors=[]
    for url in SOURCES:
        try:
            with urlopen(Request(url,headers={'User-Agent':'DeltaX FinancialIntelligence'}),timeout=180) as response,path.open('wb') as f:
                shutil.copyfileobj(response,f)
            if not zipfile.is_zipfile(path):raise ValueError('Not a ZIP archive')
            return url
        except Exception as exc:errors.append(str(exc))
    raise RuntimeError('; '.join(errors))

def main():
    p=argparse.ArgumentParser();p.add_argument('--countries',nargs='+',default=DEFAULT_COUNTRIES)
    p.add_argument('--out',default='docs/data/faostat-crops');p.add_argument('--zip')
    args=p.parse_args();out=Path(args.out)
    with tempfile.TemporaryDirectory() as temp:
        archive=Path(args.zip) if args.zip else Path(temp)/FILE
        source='local supplied FAOSTAT archive' if args.zip else download(archive)
        with archive.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        with zipfile.ZipFile(archive) as z:
            member=max((x for x in z.infolist() if x.filename.lower().endswith('.csv')),key=lambda x:x.file_size)
            with z.open(member) as raw:
                reader=csv.DictReader(io.TextIOWrapper(raw,encoding='latin-1'))
                required={'Area','Area Code (M49)','Item Code','Item','Element','Year','Unit','Value'}
                if not required.issubset(reader.fieldnames or []):raise ValueError('Unexpected QCL CSV schema')
                records=extract(reader,set(args.countries))
    if set(args.countries)!={v['name'] for v in records.values()}:raise ValueError('Missing requested country')
    out.mkdir(parents=True,exist_ok=True)
    index={'schema':'deltax.faostat-crops/1','source':source,'source_sha256':digest,
           'retrieved_at':datetime.now(timezone.utc).isoformat(),'countries':{}}
    for code,data in records.items():
        file=code+'.json'
        payload={'schema':index['schema'],'area_m49':code,'name':data['name'],'source_sha256':digest,'items':data['items']}
        (out/file).write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
        index['countries'][code]={'name':data['name'],'file':file,'items':len(data['items']),
                                 'observations':sum(len(x['observations']) for x in data['items'].values())}
    (out/'index.json').write_text(json.dumps(index,indent=2)+'\n')
    print(json.dumps(index))

if __name__=='__main__':main()
