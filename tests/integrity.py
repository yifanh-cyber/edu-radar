from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urlsplit
import re, hashlib, json
root=Path(__file__).resolve().parents[1]
original=(root/'_ref/baseline/EDU_RADAR_V1.7.3.html').read_bytes()
built=(root/'public/index.html').read_text()
version=json.loads((root/'package.json').read_text())['version']
verification=json.loads((root/'src/verified-dates.json').read_text())
policy=json.loads((root/'src/source-policy.json').read_text())
extract=lambda text:re.findall(r'<article\b.*?</article>',text,re.S)
a,b=extract(original.decode()),extract(built)
assert len(a)==len(b)==710
class Rows(HTMLParser):
 def __init__(self):super().__init__();self.data=[];self.links=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='article':self.data.append(d)
  if tag=='a' and d.get('href','').startswith(('https://','http://')):self.links.append(d['href'])
base=Rows();base.feed(original.decode());p=Rows();p.feed(built)
for i,(old,new) in enumerate(zip(base.data,p.data),1):
 key=f'radar-{i:04}';assert new['data-record-id']==key
 for field in ['data-name','data-city','data-category']:assert old[field]==new[field]
 patch=verification['records'].get(key)
 if patch:
  if patch.get('state'):
   assert new['data-status']==patch['state']==new['data-state'],key
   # A progress state reports where the announcement stands, never a date: it must stay out of every countdown.
   assert new['data-date']=='' and new['data-date-valid']=='0',key+' progress state must not publish a date'
  else:
   assert new['data-date']==patch['date'] and new['data-status']=='官方已查證'
  assert new['data-verified-at']==verification['checkedAt']
  assert verification['sources'][patch['source']]['url'].replace('&','&amp;') in b[i-1]
 else:assert old['data-date']==new['data-date'],key+' date changed without official evidence'
counts=Counter(e['data-category'] for e in p.data)
assert counts==Counter(e['data-category'] for e in base.data) and len(counts)==13
assert hashlib.sha256(original).hexdigest()=='dad6562aa13a4f659f106fbc1d6756c9933eb62d4d9f24addc815a3ef5c30fa9'
assert (root/('EDU_RADAR_V'+version+'.html')).read_text()==built
assert (root/'docs/index.html').read_text()==built
assert '<select' not in built and 'id="quality"' not in built and 'id="source"' not in built
for link in p.links:
 host=urlsplit(link).hostname
 assert host not in policy['blockedAggregationHosts'],link
 assert any(host.endswith(s) for s in policy['allowGovernmentEducationSuffixes']) or host in policy['institutionHosts'] or host in policy['commercialExceptions'],link
for key,day in {'radar-0090':'2027-01-22','radar-0266':'2027-05-15','radar-0337':'2027-07-10','radar-0665':'2027-04-24'}.items():assert verification['records'][key]['date']==day
report={'version':version,'original_sha256':hashlib.sha256(original).hexdigest(),'original_backup_unchanged':True,'records':710,'original_record_identity_and_categories_preserved':True,'officially_verified_records':len(verification['records']),'commercial_aggregation_links_in_public_site':0,'select_controls':0,'categories':dict(counts),'original_statuses':dict(Counter(e['data-status'] for e in base.data)),'public_statuses':dict(Counter(e['data-status'] for e in p.data))}
(root/'_ref/data-integrity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS: 710 identities, 13 categories, immutable baseline, '+str(len(verification['records']))+' official verifications, no private aggregation links or dropdowns.')
