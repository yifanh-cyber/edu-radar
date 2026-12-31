#!/usr/bin/env python3
"""Extend V1.7.3 with a traceable official-source projection; preserve the exact baseline."""
from pathlib import Path
import re, json, html
from projection import project_records

ROOT = Path(__file__).resolve().parents[1]
baseline = (ROOT / '_ref/baseline/EDU_RADAR_V1.7.3.html').read_text()
verification=json.loads((ROOT/'src/verified-dates.json').read_text())
policy=json.loads((ROOT/'src/source-policy.json').read_text())
version=json.loads((ROOT/'package.json').read_text())['version']
rows,audit=project_records(baseline,verification,policy)
assert len(re.findall(r'<article\b', rows)) == 710
shell = (ROOT / 'src/shell.html').read_text().replace('V1.7.5','V'+version)
controls=(ROOT/'src/filters.html').read_text()
daily=json.loads((ROOT/'src/daily.json').read_text())
# Source URLs for quotes stay in the source audit; no commercial quote links on the site.
public_daily={**daily,'quotes':[{k:v for k,v in q.items() if k!='sourceUrl'} for q in daily['quotes']]}
for id,key in [('category','CATEGORY'),('city','CITY'),('period','PERIOD')]:
    legacy=re.search(r'<select id="'+id+'">(.*?)</select>',baseline,re.S).group(1)
    values=[html.unescape(v) for v in re.findall(r'<option>(.*?)</option>',legacy)]
    buttons=''.join('<button type="button" data-filter-key="'+id+'" data-value="'+html.escape(v,quote=True)+'" aria-pressed="'+str(v=='全部').lower()+'">'+html.escape(v)+'</button>' for v in values)
    controls=controls.replace('/* '+key+'_TILES */',buttons)
for key, value in {
    'STYLES': (ROOT / 'src/styles.css').read_text(),
    'CORE': (ROOT / 'src/core.js').read_text(),
    'APP': (ROOT / 'src/app.js').read_text(),
    'CONTROLS': controls,
    'NOTES': (ROOT / 'src/legacy-notes.html').read_text(),
    'ROWS': rows,
    'DAILY_DATA': json.dumps(public_daily,ensure_ascii=False).replace('</','<\\/'),
}.items():
    shell = shell.replace('/* ' + key + ' */', value)
(ROOT / 'public/index.html').write_text(shell)
(ROOT / 'docs').mkdir(exist_ok=True)
(ROOT / 'docs/index.html').write_text(shell)
(ROOT / 'docs/.nojekyll').touch()
(ROOT / ('EDU_RADAR_V'+version+'.html')).write_text(shell)
(ROOT/'_ref/projection-audit.json').write_text(json.dumps({'version':version,'verified_records':len(verification['records']),'audit':audit},ensure_ascii=False,indent=2)+'\n')
print('Built V'+version+': 710 traceable records, '+str(len(verification['records']))+' official verifications, no commercial aggregation links.')
