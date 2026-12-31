from pathlib import Path
import json,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from monitor_official import fingerprint,classify,patrol,wire_url,GuardedRedirect
from projection import approved_url
from urllib.request import Request

ROOT=Path(__file__).resolve().parents[1]

class MonitorTests(unittest.TestCase):
    def test_ignores_script_changes_but_detects_visible_date_change(self):
        a=b'<html><h1>Official examination announcement</h1><p>Exam: 2027-01-22</p><script>nonce=1</script></html>'
        b=a.replace(b'nonce=1',b'nonce=999')
        c=a.replace(b'2027-01-22',b'2027-01-23')
        self.assertEqual(fingerprint(a,'text/html'),fingerprint(b,'text/html'))
        self.assertNotEqual(fingerprint(a,'text/html'),fingerprint(c,'text/html'))
    def test_blocked_or_failed_fetch_never_looks_unchanged(self):
        self.assertEqual(classify({'status':'robots-disallowed'},{'sha256':'old'}),'robots-disallowed')
        self.assertEqual(classify({'status':'http-403'},{'sha256':'old'}),'http-403')
        self.assertEqual(classify({'status':'ok','sha256':'new'},{'sha256':'old'}),'changed-needs-review')
    def test_fixture_patrol_does_not_modify_source_or_baseline(self):
        source={'test':{'publisher':'Official exam','url':'https://cap.rcpet.edu.tw/notice'}}
        baseline={'test':{'sha256':'old'}}
        result=patrol(source,baseline,lambda _: {'status':'ok','sha256':'new','httpStatus':200})
        self.assertEqual(baseline,{'test':{'sha256':'old'}})
        self.assertNotIn('date',source['test'])
        self.assertTrue(result[0]['reviewRequired'])
    def test_invalid_pdf_and_empty_html_are_not_successes(self):
        for body,ctype in [(b'access denied','application/pdf'),(b'<script>hello()</script>','text/html')]:
            with self.assertRaises(ValueError):fingerprint(body,ctype)
    def test_unregistered_redirect_is_not_followed(self):
        redirect=GuardedRedirect({'https://cap.rcpet.edu.tw'})
        with self.assertRaises(ValueError):redirect.redirect_request(Request('https://cap.rcpet.edu.tw/'),None,302,'Found',{},'https://example.com/')
        with self.assertRaises(ValueError):wire_url('http://cap.rcpet.edu.tw/')
        self.assertIn('%E5',wire_url('https://cap.rcpet.edu.tw/學測.pdf'))
    def test_watch_list_is_official_only_and_never_grants_date_status(self):
        policy=json.loads((ROOT/'src/source-policy.json').read_text())
        watch=json.loads((ROOT/'src/patrol-sources.json').read_text())['watch']
        verified=json.loads((ROOT/'src/verified-dates.json').read_text())
        self.assertEqual(set(watch)&set(verified['sources']),set())
        patched={p['source'] for p in verified['records'].values()}
        for key,source in watch.items():
            self.assertTrue(approved_url(source['url'],policy),key)
            self.assertEqual(wire_url(source['url']).split('?')[0].count('://'),1,key)
            self.assertNotIn(key,patched)

if __name__=='__main__':unittest.main()
