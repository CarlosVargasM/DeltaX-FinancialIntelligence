import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {parseCsv} from '../csv.mjs';
import {comparableKey,fetchResources,mostRecentKey,priceRows,queryUrl} from '../hdx-prices.mjs';
test('resource discovery preserves provenance',async()=>{
 const u=new URL(queryUrl('El Salvador'));assert.equal(u.searchParams.get('id'),'wfp-food-prices-for-el-salvador');
 const entry={file:'slv.csv',resource_id:'x',name:'Prices',dataset:'fixture',source_url:'https://data.humdata.org/a.csv',last_date:'2026-11-15'};
 const answer=d=>async()=>({ok:true,json:async()=>d}),index={schema:'deltax.wfp-food-prices/1',source:'WFP / HDX',retrieved_at:'2026-12-26',countries:{'El Salvador':entry}};
 const r=await fetchResources('El Salvador',answer(index));
 assert.equal(r.resources.length,1);assert.equal(r.source,'WFP / HDX');assert.equal(r.resources[0].source_url,entry.source_url);assert.ok(r.resources[0].url.endsWith('/data/wfp/slv.csv'));
 await assert.rejects(fetchResources('Perú',answer(index)),/no reconocido/);
 await assert.rejects(fetchResources('El Salvador',answer({...index,countries:{'El Salvador':{...entry,file:'https://other.example/a.csv'}}})),/no reconocido/);
});
test('published files match their index and are readable',async()=>{
 const folder=new URL('../../../data/wfp/',import.meta.url),index=JSON.parse(await readFile(new URL('index.json',folder),'utf8')),iso={'El Salvador':'SLV','República Dominicana':'DOM','Perú':'PER','Panamá':'PAN'};
 assert.deepEqual(Object.keys(index.countries).sort(),Object.keys(iso).sort());
 for(const [name,c] of Object.entries(index.countries)){const raw=await readFile(new URL(c.file,folder));
  assert.equal(createHash('sha256').update(raw).digest('hex'),c.sha256,name);
  const rows=priceRows(parseCsv(raw.toString('utf8'),['date','market','commodity','unit','currency','pricetype','priceflag','price']),iso[name]);
  assert.ok(rows.length>0&&rows.length<=c.rows,name);assert.ok(rows.every(r=>r.date<=c.last_date))}
});
test('the series shown first is the most recent one',()=>{
 const r=(commodity,date)=>({commodity,unit:'KG',currency:'USD',priceType:'Retail',priceFlag:'actual',date});
 assert.equal(mostRecentKey([r('A','2019-11-15'),r('A','2019-10-15'),r('B','2026-11-15'),r('C','2026-11-15'),r('C','2026-10-15')]),comparableKey(r('C','')));
 assert.equal(mostRecentKey([]),null);
});
test('prices keep comparable dimensions separate',()=>{
 const r={countryiso3:'PER',date:'2026-01-01',market:'A',commodity:'maíz',unit:'KG',currency:'PEN',pricetype:'Retail',priceflag:'actual',price:'3'};
 assert.equal(priceRows([r],'PER')[0].price,3);assert.equal(priceRows([r],'DOM').length,0);
 assert.throws(()=>priceRows([r,r],'PER'),/duplicado/);
});
