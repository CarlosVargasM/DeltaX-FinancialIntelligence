"""World Bank WDI series from the official API. The bulk archive rejects automated downloads (HTTP 403)."""
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

COUNTRIES = ('DOM', 'PAN', 'PER', 'SLV')
METRICS = ('AG.LND.AGRI.ZS', 'AG.PRD.CROP.XD', 'AG.YLD.CREL.KG', 'NV.AGR.TOTL.CD', 'NV.AGR.TOTL.KD.ZG', 'NV.AGR.TOTL.ZS', 'SL.AGR.EMPL.ZS')
API = 'https://api.worldbank.org/v2/country/'
OUT = Path(__file__).resolve().parents[1] / 'docs/data/wdi-snapshot.json'


def observations(payload):
    meta, rows = json.loads(payload)
    if int(meta['pages']) != 1:
        raise ValueError('Unexpected pagination')
    found = {c: {} for c in COUNTRIES}
    for row in sorted(rows, key=lambda r: r['date']):
        if row['value'] is not None:
            value = float(row['value'])
            if not math.isfinite(value):
                raise ValueError('Invalid WDI value')
            found[row['countryiso3code']][row['date']] = value
    return found


def main():
    now, evidence, values = datetime.now(timezone.utc), [], {}
    for metric in METRICS:
        with urlopen(f"{API}{';'.join(COUNTRIES)}/indicator/{metric}?format=json&source=2&date=2014:{now.year}&per_page=5000", timeout=60) as r:
            evidence.append(r.read())
        values[metric] = observations(evidence[-1])
    coverage = {m: {c: len(v) for c, v in a.items()} for m, a in values.items()}
    print(json.dumps(coverage))
    if not all(n for a in coverage.values() for n in a.values()):
        raise RuntimeError('Incomplete WDI coverage')
    old = json.loads(OUT.read_text(encoding='utf-8'))['values']
    lost = [(m, c, y) for m in METRICS for c in COUNTRIES for y in old.get(m, {}).get(c, {}) if y not in values[m][c]]
    if lost:
        raise RuntimeError('Published observations missing in the source: ' + str(lost[:5]))
    changed = [(m, c, y) for m in METRICS for c in COUNTRIES for y, v in values[m][c].items() if old.get(m, {}).get(c, {}).get(y) != v]
    print(len(changed), 'new or revised observations', changed[:10])
    if changed:
        OUT.write_text(json.dumps({'source': 'World Bank WDI official API', 'url': API, 'retrievedAt': now.isoformat(),
                                   'sha256': hashlib.sha256(b'\n'.join(evidence)).hexdigest(), 'values': values, 'coverage': coverage}), encoding='utf-8')


if __name__ == '__main__':
    main()
