from pathlib import Path
from datetime import date
from collections import defaultdict
from urllib.parse import urlsplit
import json,re

root=Path(__file__).resolve().parents[1]
daily=json.loads((root/'src/daily.json').read_text())
assert len(daily['quotes'])==12
assert len({q['id'] for q in daily['quotes']})==12
words=defaultdict(int)
for q in daily['quotes']:
    assert all(q.get(k) for k in ['author','text','original','sourceLabel','sourceUrl','translation','reflection'])
    assert urlsplit(q['sourceUrl']).scheme=='https'
    words[q['sourceUrl']]+=len(re.findall(r"[A-Za-z]+(?:[’'-][A-Za-z]+)*",q['original']))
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
print('PASS: 12 audited short quotes; holiday dates and labels; no added commercial quote links.')
