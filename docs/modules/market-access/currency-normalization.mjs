function normalizeOriginalCurrency(observation,fx=null){
 const {value,currency,period,unit,source}=observation;
 if(!Number.isFinite(value)||value<0||!currency||!period||!unit||!source)throw Error('Invalid original observation');
 const original={...observation};
 if(currency==='USD'||currency==='PAB')return {...original,usdValue:value,fx:{localPerUSD:1,period,source:currency==='USD'?'USD identity':'PAB USD statutory parity'},conversionStatus:'converted'};
 if(!fx)return {...original,usdValue:null,fx:null,conversionStatus:'missing_fx'};
 if(fx.currency!==currency||fx.period!==period||!Number.isFinite(fx.localPerUSD)||fx.localPerUSD<=0||!fx.source)throw Error('FX currency, period, rate or provenance mismatch');
 return {...original,usdValue:value/fx.localPerUSD,fx:{...fx},conversionStatus:'converted'};
}

export function normalizeCurrency(observation,fx=null){const r=normalizeOriginalCurrency(observation,fx);return {...r,betriaxDollarValue:r.usdValue,betriaxDollarUnit:'dólar (Banco Mundial NO Betriax)',referenceCurrency:'USD'};}
