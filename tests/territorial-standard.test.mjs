import test from 'node:test';import assert from 'node:assert/strict';import {boundaryMeta,normalized,climateRows} from '../docs/territories/territorial-engine.mjs';
test('historical El Salvador levels not renamed as current official',()=>{assert.match(normalized('SLV','ADM2','municipality','2007'),/histórico/);assert.equal(normalized('PAN','ADM3','corregimiento','2023'),'Cantón')});
test('missing weather not zero',()=>{let r=climateRows({properties:{parameter:{PRECTOTCORR:{20261201:0},WS2M:{20261201:-999}}}})[0];assert.equal(r.rain,0);assert.equal(r.wind,null)});
test('metadata prevents cross-country mismatch',()=>assert.throws(()=>boundaryMeta({boundaryISO:'PER'},'SLV','ADM1')));

import {boundaries,climate} from '../docs/territories/territorial-engine.mjs';
test('additional country and all returned units, with caller cancellation',async()=>{
 const signal=new AbortController().signal;
 const features=Array.from({length:301},(_,i)=>({properties:{shapeName:'Unit '+i,shapeID:String(i)},geometry:{type:'Polygon'}}));
 const result=await boundaries('COL','ADM1',async(url,options)=>{assert.equal(options.signal,signal);return {ok:true,json:async()=>url.includes('/api/')?{boundaryISO:'COL',boundaryType:'ADM1',boundaryID:'COL1',simplifiedGeometryGeoJSON:'https://raw.githubusercontent.com/example/geo/main/data.json'}:{type:'FeatureCollection',features}}},{signal});
 assert.equal(result.features.length,301);
});
test('custom climate dates transmitted and invalid dates rejected',async()=>{
 const signal=new AbortController().signal;
 await climate(1,2,async(url,options)=>{const p=new URL(url).searchParams;assert.equal(p.get('start'),'20260101');assert.equal(p.get('end'),'20260331');assert.equal(options.signal,signal);return {ok:true,json:async()=>({properties:{parameter:{WS2M:{},PRECTOTCORR:{}}}})}},{startDate:'2026-01-01',endDate:'2026-03-31',signal});
 await assert.rejects(climate(1,2,()=>{throw Error('unexpected fetch')},{startDate:'2026-04-01',endDate:'2026-03-31'}),/Período inválido/);
});
