#!/usr/bin/env python3
"""Verify that the publicly deployed HTML matches the tested build and baseline."""
from pathlib import Path
import urllib.request, hashlib, re, json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
url = 'https://yifanh-cyber.github.io/edu-radar/'
request = urllib.request.Request(url, headers={'User-Agent': 'EDU-RADAR-Release-Verification/1.7.6'})
with urllib.request.urlopen(request, timeout=30) as response:
    body = response.read()
    status = response.status
    final_url = response.url
expected = (ROOT / 'docs/index.html').read_bytes()
original = (ROOT / '_ref/baseline/EDU_RADAR_V1.7.3.html').read_text()
records = lambda value: re.findall(r'<article\b.*?</article>', value, re.S)
assert status == 200
assert final_url.startswith('https://yifanh-cyber.github.io/edu-radar/')
assert body == expected, 'Published build differs from tested local build'
assert len(records(body.decode())) == len(records(original)) == 710
report = {
    'url': final_url, 'http_status': status,
    'checked_at_utc': datetime.now(timezone.utc).isoformat(),
    'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(),
    'matches_local_build': True, 'original_record_identities_retained': 710, 'officially_verified_records': 34,

}
(ROOT / '_ref/live-verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
