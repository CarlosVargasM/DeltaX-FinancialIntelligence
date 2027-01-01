"""Brecha 27: valor por kilo declarado en aduana (UN Comtrade, vista pública sin cuenta) de crustáceos y tilapia, año por año desde 2020. Es una referencia nacional, no el precio de la cooperativa. Uso: precio_pesca.py -> fuentes/precio_pesca.json"""
import json,requests,time
from pathlib import Path
R=Path(__file__).resolve().parents[1]; U='https://comtradeapi.un.org/public/v1/preview/C/A/HS'; o={}; fallo=[]
for c,r in(('SV',222),('PA',591)):
    for h in('0306','030431','030461'):
        for a in range(2020,2026):
            for _ in range(4):
                z=requests.get(U,params={'reporterCode':r,'period':a,'cmdCode':h,'partnerCode':0},timeout=25)
                if z.ok: break
                time.sleep(3)
            if not z.ok: fallo.append((c,h,a,z.status_code)); continue
            for d in z.json().get('data') or []:
                if d['netWgt'] and d.get('motCode',0)==0 and d.get('partner2Code',0)==0: o.setdefault(c,{}).setdefault(h,{}).setdefault(d['flowCode'],{})[a]=[round(d['primaryValue']),round(d['netWgt']),round(d['primaryValue']/d['netWgt'],3)]
            time.sleep(.6)
(R/'fuentes/precio_pesca.json').write_text(json.dumps({'fuente':'UN Comtrade, valor y peso declarados','v':o,'sin_consultar':fallo},separators=(',',':'))); print(fallo); [print(c,h,f,v) for c,q in o.items() for h,w in q.items() for f,v in w.items()]
