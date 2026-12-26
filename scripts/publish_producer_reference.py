"""Publish the existing FAOSTAT producer-price artifact for shared applications."""
import argparse,json,math,hashlib
from pathlib import Path
from collections import defaultdict

def extract(lines,areas):
    result=defaultdict(dict)
    for line in lines:
        row=json.loads(line)
        area=str(row['areaM49']).zfill(3)
        if area not in areas or row['elementCode'] != '5532' or row['frequency'] not in ('A','annual') or row['marketLevel']!='producer' or row['unit']!='per tonne':
            continue
        obs=[]
        for value in row['observations']:
            if len(value['period'])!=4 or not value['period'].isdigit(): continue
            n=float(value['value'])
            if not math.isfinite(n) or n<0:continue
            # 5532 is reported USD, not a conversion. Local price requires a declared currency.
            currency='USD' if row['elementCode']=='5532' else value.get('currency')
            if not isinstance(currency,str) or len(currency)!=3:continue
            obs.append({'year':int(value['period']),'value':n,'currency':currency,'flag':value.get('flag')})
        if obs:
            item=result[area].setdefault(str(row['itemCode']).strip("'"),{})
            if row['elementCode'] in item:raise ValueError('Duplicate price series')
            item[row['elementCode']]=obs
    return dict(result)

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--run',required=True)
    p.add_argument('--areas',nargs='+',default=['214','222','591','604'])
    p.add_argument('--out',default='docs/data/faostat-producer-prices')
    a=p.parse_args();source=Path(a.input);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    with source.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    with source.open(encoding='utf-8') as f:records=extract(f,set(a.areas))
    if not records:raise ValueError('No annual prices')
    index={'schema':'deltax.faostat-producer-prices/1','source':'FAOSTAT Producer Prices',
           'source_url':'https://www.fao.org/faostat/en/#data/PP','artifact_run':a.run,
           'source_sha256':digest,'countries':{}}
    for country,items in records.items():
        file=country+'.json';index['countries'][country]={'file':file,'items':len(items)}
        (out/file).write_text(json.dumps({'schema':index['schema'],'area_m49':country,'source_sha256':digest,'items':items},separators=(',',':'))+'\n')
    (out/'index.json').write_text(json.dumps(index,indent=2)+'\n')
    print(json.dumps(index))
if __name__=='__main__':main()
