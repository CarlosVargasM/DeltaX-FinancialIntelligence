"""Precios de alimentos por mercado y mes, sin agrupar (DeltaX-FinancialIntelligence docs/data/wfp). Genera fuentes/precios_mercado.json."""
import csv,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]; W=R.parent/'repos/_contenido/DeltaX-FinancialIntelligence/docs/data/wfp'; o={}; n=0
for k,f in(('SV','slv'),('PA','pan'),('PE','per'),('DO','dom')):
    G={}
    for r in csv.DictReader((W/f'{f}.csv').open()):
        if not r['usdprice']: continue
        G.setdefault((r['market'],r['commodity'],r['unit'],r['pricetype'],r['currency']),{})[r['date'][:7]]=(float(r['price']),float(r['usdprice'])); n+=1
    M=sorted({g[0] for g in G}); P=sorted({g[1:] for g in G}); L=[]
    for g,v in sorted(G.items()):
        ms=sorted(v); a=int(ms[0][:4])*12+int(ms[0][5:])-1; z=int(ms[-1][:4])*12+int(ms[-1][5:])-1; L.append([M.index(g[0]),P.index(g[1:]),ms[0],[v.get(f'{q//12}-{q%12+1:02d}',(None,None))[1] for q in range(a,z+1)]])
    o[k]={'m':M,'p':[list(p) for p in P],'s':L}
(R/"fuentes/precios_mercado.json").write_text(json.dumps(o,separators=(",",":"))); print("observaciones",n,"series",sum(len(q["s"]) for q in o.values()))
