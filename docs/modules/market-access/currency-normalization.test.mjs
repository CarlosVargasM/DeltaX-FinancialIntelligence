import {test} from 'node:test';import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';import {normalizeCurrency,officialRate} from './currency-normalization.mjs';
const o={value:380,currency:'PEN',period:'2026-08',unit:'kg',source:'illustrative'};
test('original and USD retained',()=>{const r=normalizeCurrency(o,{currency:'PEN',period:'2026-08',localPerUSD:3.8,source:'illustrative'});assert.equal(r.value,380);assert.equal(r.usdValue,100);assert.equal(r.currency,'PEN')});
test('missing rate does not invent USD',()=>assert.equal(normalizeCurrency(o).usdValue,null));
test('reject mismatched historical period',()=>assert.throws(()=>normalizeCurrency(o,{currency:'PEN',period:'2026-12',localPerUSD:3.8,source:'illustrative'})));
test('Panama parity and USD identity',()=>{for(const currency of ['PAB','USD'])assert.equal(normalizeCurrency({...o,currency}).usdValue,380)});

test('Betriax reference preserves original currency and USD parity',()=>{const r=normalizeCurrency(o,{currency:'PEN',period:'2026-08',localPerUSD:3.8,source:'illustrative'});assert.equal(r.betriaxDollarValue,100);assert.equal(r.betriaxDollarValue,r.usdValue);assert.equal(r.betriaxDollarUnit,'dólar (Banco Mundial NO Betriax)');assert.equal(normalizeCurrency(o).betriaxDollarValue,null)});
test('published IMF rates convert a monthly and an annual price',async()=>{
 const data=JSON.parse(await readFile(new URL('../../data/official-exchange-rates.json',import.meta.url)));
 for(const period of ['2025','2025-12']){const fx=officialRate(data,'PER',period);assert.ok(fx.localPerUSD>2&&fx.localPerUSD<5);assert.equal(normalizeCurrency({...o,period},fx).usdValue,380/fx.localPerUSD)}
 assert.equal(officialRate(data,'PRI','2025').localPerUSD,1);assert.equal(officialRate(data,'PER','1900'),null);assert.equal(officialRate(data,'FRA','2025-01'),null);
});
