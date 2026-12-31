from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
import re, hashlib, json

root = Path(__file__).resolve().parents[1]
original = (root / '_ref/baseline/EDU_RADAR_V1.7.3.html').read_bytes()
built = (root / 'public/index.html').read_text()
extract = lambda text: re.findall(r'<article\b.*?</article>', text, re.S)
a, b = extract(original.decode()), extract(built)
assert len(a) == len(b) == 710
assert a == b, 'Original records were altered, deleted, added or reordered'
class Rows(HTMLParser):
    def __init__(self): super().__init__(); self.data=[]
    def handle_starttag(self, tag, attrs):
        if tag == 'article': self.data.append(dict(attrs))
p = Rows(); p.feed(built)
counts = Counter(e['data-category'] for e in p.data)
assert len(counts) == 13
assert hashlib.sha256(original).hexdigest() == 'dad6562aa13a4f659f106fbc1d6756c9933eb62d4d9f24addc815a3ef5c30fa9'
assert (root / 'EDU_RADAR_V1.7.5.html').read_text() == built
assert (root / 'docs/index.html').read_text() == built
report = {'original_sha256': hashlib.sha256(original).hexdigest(), 'records': len(a), 'byte_identical_records': True, 'categories': dict(counts), 'statuses': dict(Counter(e['data-status'] for e in p.data))}
(root / '_ref/data-integrity.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
print('PASS: all 710 original articles are byte-identical; all 13 categories retained.')
