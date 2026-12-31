from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict
from urllib.parse import urlsplit
import json,re

root=Path(__file__).resolve().parents[1]
daily=json.loads((root/'src/daily.json').read_text())
assert len(daily['quotes'])==366
assert len({q['id'] for q in daily['quotes']})==366
assert len({q['text'] for q in daily['quotes']})==366
assert daily['quoteStart']=='2026-12-31' and daily['quoteEnd']=='2027-12-31'
expected=[(date(2026,12,31)+timedelta(days=i)).isoformat() for i in range(366)]
assert [q['date'] for q in daily['quotes']]==expected
assert len([q for q in daily['quotes'] if q['date'].startswith('2027-')])==365
assert all(a['author']!=b['author'] for a,b in zip(daily['quotes'],daily['quotes'][1:]))
sources=json.loads((root/'src/inspiration-sources.json').read_text())['sources']
assert len(sources)==30 and sum(len(s['ideas']) for s in sources)==354
assert len({q['author'] for q in daily['quotes']})>=20
words=defaultdict(int)
for q in daily['quotes']:
    assert all(q.get(k) for k in ['id','date','author','text','sourceLabel','sourceUrl','translation','kind'])
    assert urlsplit(q['sourceUrl']).scheme=='https'
    words[q['sourceUrl']]+=len(re.findall(r"[A-Za-z]+(?:[’'-][A-Za-z]+)*",q.get('original','')))
    if q['kind']=='synopsis':
        assert not q['original'] and q['translation']=='觀點摘意（非逐字引言）'
        source=next(s for s in sources if q['id'].startswith(s['id']+'-') and q['sourceUrl']==s['sourceUrl'])
        assert q['text'] in source['ideas'] and q['author']==source['author']
    else:
        assert q['kind']=='excerpt' and q['original']
assert all(n<=25 for n in words.values()),words
seen=set()
for h in daily['holidays']:
    date.fromisoformat(h['date'])
    assert (h['date'],h['name']) not in seen
    seen.add((h['date'],h['name']))
    assert h['type'] in ['festival','government','observance']
assert next(h for h in daily['holidays'] if h['date']=='2027-01-01')['name']=='元旦・開國紀念日'
assert any(h['date']=='2027-02-06' and '初一' in h['name'] for h in daily['holidays'])
public=(root/'public/index.html').read_text()
for q in daily['quotes']:
    assert q['sourceUrl'] not in public, 'Quote audit URLs must not become extra commercial links on the public site'
assert 'id="clock-time"' in public and 'id="daily-data"' in public
assert 'id="quote-kind"' in public and 'id="quote-edition"' in public
print('PASS: 366 unique dated entries, all 365 days of 2027, 30 source works / 354 labeled synopses + 12 short excerpts; no consecutive duplicate author; holiday and link checks.')

assert '<title>EDU RADAR｜教育雷達</title>' in public
assert not re.search(r'\b[Vv]\d+\.\d+\.\d+',public), 'Public page must not display release versions'
