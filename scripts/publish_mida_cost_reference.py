"""Extract reviewed 2026–2027 MIDA total-cost tables from the existing acquisition artifact."""
import json,re,sys
from pathlib import Path
SOURCE = Path(sys.argv[1])
OUTPUT = Path(sys.argv[2])
manifest=json.loads((SOURCE/'manifest.json').read_text())
# File-name fragments, page, crop, system, reference cost column(s), phase.
spec=[
('normativo-de-arroz',1,'arroz','mecanizado en secano',[2454.66]),
('normativo-de-maiz',1,'maíz','mecanizado híbrido',[2565.98]),
('normativo-de-maiz',2,'maíz','chuzo con tecnología',[2049.86]),
('normativo-de-maiz',3,'sorgo','mecanizado híbrido',[2226.39]),
('de-leguminosas',1,'poroto','chuzo con tecnología',[1811.98]),
('de-leguminosas',2,'frijol vigna','normativo',[1083.87]),
('de-leguminosas',3,'guandú verde','chuzo con tecnología',[2646.48]),
('Cucurbitaceas',1,'melón','Galia y Piel de Sapo, goteo',[10636.24]),
('Cucurbitaceas',2,'melón','Cantaloupe, goteo',[9961.09]),
('Cucurbitaceas',3,'sandía','triploide sin semilla, goteo',[8997.25]),
('Cucurbitaceas',4,'sandía','Quetzaly, goteo acolchado',[8770.30]),
('Cucurbitaceas',5,'sandía','Quetzaly, goteo',[6342.95]),
('Cucurbitaceas',7,'zapallo','goteo',[4790.29]),
('Hortalizas',1,'cebolla','tierras altas',[12919.80]),
('Hortalizas',2,'cebolla','goteo',[19628.01]),
('Hortalizas',3,'cebolla','tradicional',[13316.68]),
('Hortalizas',4,'papa','normativo',[16888.42]),
('normativo-de-cafe',1,'café','robusta tecnificado asociado con plátano',[8152.71,3740.37,4165.55,4550.22,5303.23]),
('normativo-de-cafe',2,'café','robusta tecnificado',[7869.91,4297.17,5097.32,5506.17,6476.19]),
('normativo-de-cafe',3,'café','arábica alta densidad, tierras altas',[6811.82,4866.85,7220.16]),
('Platanos',1,'plátano','alta densidad con riego',[10061.91,5974.07,6475.20]),
('Platanos',2,'plátano','media densidad con riego',[8794.69,5432.77,5514.16]),
('Platanos',3,'plátano','tradicional',[3571.79,1379.45,1084.92]),
('Platanos',4,'plátano','Darién',[3611.41,1388.02,1388.02]),
('Raices-y-Tuberculos',1,'ñame','diamante secano',[6152.78]),
('Raices-y-Tuberculos',2,'yuca','secano',[3569.76]),
('Raices-y-Tuberculos',3,'otoe','secano',[5564.28]),
('Raices-y-Tuberculos',4,'jengibre','normativo',[4112.16]),
('Raices-y-Tuberculos',5,'camote','secano',[2459.13]),
('de-Pitahaya',1,'pitahaya','estimación 2026',[24160.61,3417.70,3046.55,2953.90]),
]
rows=[]
for fragment,page,crop,system,expected in spec:
    matches=[f for f in manifest['files'] if fragment.lower() in f['url'].lower() and '2026-2027' in f['url']]
    assert len(matches)==1,fragment
    f=matches[0]
    data=json.loads((SOURCE/(f['sha256']+'.json')).read_text())
    raw=next(r['text'] for r in data if r['page']==page)
    lines=[l for l in raw.splitlines() if 'COSTO TOTAL' in l.upper() and 'SEGURO' not in l.upper()]
    # Remove PDF extraction whitespace within grouped thousands, not between distinct columns.
    valid=[]
    for line in lines:
        line=re.sub(r'(\d)\s+(?=\d,\d{3}\.\d{2})',r'\1',line)
        line=re.sub(r'(\d)\s+,',r'\1,',line)
        vals=[float(v.replace(',','')) for v in re.findall(r'\d[\d,]*\.\d{2}',line)]
        if vals==expected:valid.append(vals)
    assert len(valid)==1,(fragment,page,lines,expected)
    rows.append({'crop':crop,'system':system,'cost_pab_ha_by_year':valid[0],
        'basis':'establishment_years' if len(expected)>1 else 'crop_cycle',
        'period':'2026' if crop=='pitahaya' else '2026-2027',
        'source_url':f['url'],'pdf_sha256':f['sha256'],'page':page})
OUTPUT.write_text(json.dumps({'schema':'deltax.mida-cost-reference/1','country_m49':'591','currency':'PAB','unit':'PAB/ha','source':'MIDA Dirección de Agricultura, Panamá','artifact_id':17855721174,'source_run_id':51802750022,'artifact_sha256':'a1074118e87b4af5fdd466e9cca15a651fd7d1ea3f77b8db65e56be35d6b4fba','rows':rows},ensure_ascii=False,indent=2)+'\n')
print(len(rows),'verified systems')
