// Public HDX CKAN discovery, not a guarantee of price coverage.
export const countries={'El Salvador':'el-salvador','República Dominicana':'dominican-republic','Perú':'peru','Panamá':'panama'};
export function queryUrl(country){
 if(!Object.hasOwn(countries,country))throw Error('País inválido');
 const u=new URL('https://data.humdata.org/api/3/action/package_show');
 u.searchParams.set('id','wfp-food-prices-for-'+countries[country]);return u.href;
}
// HDX redirects the files to a storage that only accepts its own website, so a browser cannot download them here.
// scripts/wfp_prices.py saves them as published, with their origin and hash.
export const INDEX=new URL('../../data/wfp/index.json',import.meta.url).href;
export async function fetchResources(country,fetcher=fetch){
 const query=queryUrl(country),r=await fetcher(INDEX,{signal:AbortSignal.timeout(20000)});
 if(!r.ok)throw Error('Precios WFP HTTP '+r.status);
 const d=await r.json(),c=d.countries?.[country];
 if(d.schema!=='deltax.wfp-food-prices/1'||!/^[a-z]{3}\.csv$/.test(c?.file??''))throw Error('Índice de precios WFP no reconocido');
 return {country,source:d.source,dataset:c.dataset,license:c.license??null,query,retrieved_at:d.retrieved_at,last_date:c.last_date,
  resources:[{id:c.resource_id,name:c.name,url:new URL(c.file,INDEX).href,source_url:c.source_url,kind:'prices',modified:c.modified??null}]};
}
export function priceRows(records,countryIso){
 const rows=[],seen=new Set();
 for(const r of records){
 if(r.countryiso3!==undefined&&r.countryiso3!==countryIso)continue;
 if(!/^\d{4}-\d{2}-\d{2}$/.test(r.date??'')||!r.market||!r.commodity||!r.unit||!r.currency||!r.pricetype||!r.priceflag||!r.price?.trim())continue;
 const price=Number(r.price);if(!Number.isFinite(price)||price<0)continue;
 const k=JSON.stringify([r.market_id||r.market,r.admin1,r.admin2,r.commodity,r.unit,r.currency,r.pricetype,r.priceflag,r.date]);
 if(seen.has(k))throw Error('Registro de precio duplicado: '+r.market+' '+r.date);
 seen.add(k);const coordinate=(value,limit)=>value!=null&&String(value).trim()!==''&&Number.isFinite(Number(value))&&Math.abs(Number(value))<=limit?Number(value):null;const lat=coordinate(r.latitude,90),lon=coordinate(r.longitude,180);rows.push({date:r.date,market:r.market,marketId:JSON.stringify([r.market_id||r.market,r.admin1??'',r.admin2??'']),admin1:r.admin1??'',admin2:r.admin2??'',lat,lon,commodity:r.commodity,unit:r.unit,currency:r.currency,priceType:r.pricetype,priceFlag:r.priceflag,price});
 }
 return rows;
}

export function previousMonth(month){if(!/^\d{4}-(0[1-9]|1[0-2])$/.test(month))return null;const [y,m]=month.split('-').map(Number);return m===1?(y-1)+'-12':y+'-'+String(m-1).padStart(2,'0')}
export function monthlyChange(current,prior){return Number.isFinite(current)&&Number.isFinite(prior)&&prior>0?100*(current/prior-1):null}
export function comparableKey(r){return JSON.stringify([r.commodity,r.unit,r.currency,r.priceType,r.priceFlag])}
// Series shown first: the one with the latest date and, among those, the one with most prices.
export function mostRecentKey(rows){
 const found=new Map();for(const r of rows){const k=comparableKey(r),x=found.get(k)??{last:'',n:0};if(r.date>x.last)x.last=r.date;x.n++;found.set(k,x);}
 return [...found].sort(([a,x],[b,y])=>y.last.localeCompare(x.last)||y.n-x.n||a.localeCompare(b))[0]?.[0]??null;
}
export function median(values){const a=values.filter(Number.isFinite).sort((a,b)=>a-b);return a.length?(a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2:null}
