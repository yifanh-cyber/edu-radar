#!/usr/bin/env python3
"""Read-only official-source patrol. Changes are review candidates, never event updates."""
from pathlib import Path
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit, quote
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo
import argparse, hashlib, json, re, time, socket

ROOT=Path(__file__).resolve().parents[1]
USER_AGENT='EDU-RADAR-OfficialMonitor/0.1 (+https://github.com/yifanh-cyber/edu-radar)'
MAX_BYTES=8*1024*1024

def wire_url(url):
    p=urlsplit(url)
    if p.scheme!='https' or p.username or p.password or p.port not in (None,443):
        raise ValueError('Only registered public HTTPS URLs are supported')
    return urlunsplit((p.scheme,p.netloc,quote(p.path,safe='/%:@'),quote(p.query,safe='=&%/?@:;,+'),''))

def origin(url):
    p=urlsplit(url)
    return p.scheme+'://'+p.netloc

class GuardedRedirect(HTTPRedirectHandler):
    def __init__(self,allowed):super().__init__();self.allowed=allowed
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if origin(newurl) not in self.allowed:raise ValueError('Unregistered redirect requires review')
        return super().redirect_request(req,fp,code,msg,headers,wire_url(newurl))

class VisibleText(HTMLParser):
    def __init__(self):super().__init__();self.parts=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','noscript'):self.skip+=1
        if tag in ('p','div','li','br','h1','h2','h3'):self.parts.append(' ')
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript'):self.skip=max(0,self.skip-1)
    def handle_data(self,value):
        if not self.skip:self.parts.append(value)

def fingerprint(body,content_type):
    if 'html' in content_type.lower():
        text=VisibleText();text.feed(body.decode('utf-8',errors='replace'))
        material=re.sub(r'\s+',' ',''.join(text.parts)).strip().encode('utf-8')
        if len(material)<40:raise ValueError('Empty or script-only page requires manual review')
    elif 'pdf' in content_type.lower() or body.startswith(b'%PDF-'):
        if not body.startswith(b'%PDF-'):raise ValueError('Expected PDF content was not a PDF')
        material=body
    else:raise ValueError('Unsupported content type requires review')
    return hashlib.sha256(material).hexdigest()

def classify(current,previous):
    if current.get('status')!='ok':return current['status']
    if not previous or not previous.get('sha256'):return 'first-observation'
    return 'unchanged' if current['sha256']==previous['sha256'] else 'changed-needs-review'

def read_limited(response):
    data=response.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES:raise ValueError('Response exceeds configured byte limit')
    return data

class Fetcher:
    def __init__(self,urls,delay=1.2):
        self.allowed={origin(wire_url(u)) for u in urls}
        self.opener=build_opener(GuardedRedirect(self.allowed))
        self.robots={};self.last={};self.delay=delay
    def get(self,url):
        host=origin(url);pause=self.delay-(time.monotonic()-self.last.get(host,0))
        if pause>0:time.sleep(pause)
        try:
            return self.opener.open(Request(wire_url(url),headers={'User-Agent':USER_AGENT,'Accept':'text/html,application/pdf,text/plain;q=0.5'}),timeout=18)
        finally:self.last[host]=time.monotonic()
    def can_fetch(self,url):
        site=origin(url)
        if site not in self.robots:
            robot=RobotFileParser(site+'/robots.txt')
            try:
                with self.get(site+'/robots.txt') as response:
                    body=read_limited(response).decode('utf-8',errors='replace')
                robot.parse(body.splitlines())
                self.robots[site]=(robot,None)
            except HTTPError as error:
                if error.code in (404,410):robot.parse([]);self.robots[site]=(robot,None)
                else:self.robots[site]=(None,'robots-http-'+str(error.code))
            except (ValueError,OSError) as error:self.robots[site]=(None,'robots-unavailable')
        robot,error=self.robots[site]
        if error:return False,error
        delay=robot.crawl_delay(USER_AGENT) or robot.crawl_delay('*')
        if delay:self.delay=max(self.delay,float(delay))
        return robot.can_fetch(USER_AGENT,wire_url(url)), 'robots-disallowed'
    def inspect(self,url):
        try:
            allowed,reason=self.can_fetch(url)
            if not allowed:return {'status':reason}
            with self.get(url) as response:
                body=read_limited(response);ctype=response.headers.get('Content-Type','')
                final=response.geturl()
                if origin(final) not in self.allowed:raise ValueError('Unregistered response origin')
                digest=fingerprint(body,ctype)
                return {'status':'ok','httpStatus':response.status,'contentType':ctype,'bytes':len(body),'sha256':digest,'finalUrl':final}
        except HTTPError as error:return {'status':'http-'+str(error.code),'httpStatus':error.code}
        except (ValueError,OSError,socket.timeout) as error:
            # Avoid copying remote response bodies or credentials into reports.
            return {'status':'fetch-error','errorType':type(error).__name__}

def patrol(sources,previous,fetch):
    results=[]
    for key,source in sources.items():
        observation=fetch(source['url'])
        result={'id':key,'publisher':source['publisher'],'url':source['url'],**observation}
        result['comparison']=classify(result,previous.get(key))
        result['reviewRequired']=result['comparison'] not in ('unchanged','first-observation')
        results.append(result)
    return results

def summary(report):
    lines=['# EDU RADAR 官方來源巡檢','',report['checkedAtTaipei'],'',
           '比對已保存的內容指紋；變動及錯誤一律待人工複核。沒有自動改寫活動、日期或倒數資格。','',
           '| 官方來源 | 日期已核定 | 結果 | HTTP |','|---|---|---|---|']
    for r in report['results']:
        label=r['publisher'].replace('|','／').replace('\n',' ')
        lines.append(f"| {label} | {'是' if r.get('dateVerified') else '否（僅觀察）'} | {r['comparison']} | {r.get('httpStatus','—')} |")
    lines+=['','完整JSON記錄於工作日誌；僅保存雜湊／HTTP資訊，不轉載公告全文。',
            'first-observation＝首次取得指紋；不是日期已核定。changed-needs-review＝相對保存基準變動，未必為考試時程變動。']
    return '\n'.join(lines)+'\n'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'work/monitor-report.json')
    parser.add_argument('--baseline',type=Path,default=ROOT/'_ref/monitor-baseline.json')
    parser.add_argument('--save-baseline',action='store_true',help='Save successful content fingerprints only; never approves dates')
    args=parser.parse_args()
    verified=json.loads((ROOT/'src/verified-dates.json').read_text())['sources']
    watch=json.loads((ROOT/'src/patrol-sources.json').read_text())['watch']
    clash=set(verified)&set(watch)
    if clash:raise SystemExit('Watch-list keys must not shadow verified sources: '+', '.join(sorted(clash)))
    sources={**verified,**watch}
    previous=json.loads(args.baseline.read_text()).get('sources',{}) if args.baseline.exists() else {}
    fetcher=Fetcher([s['url'] for s in sources.values()])
    results=patrol(sources,previous,fetcher.inspect)
    for r in results:r['dateVerified']=r['id'] in verified
    now=datetime.now(timezone.utc)
    report={'checkedAtUtc':now.isoformat(),'checkedAtTaipei':now.astimezone(ZoneInfo('Asia/Taipei')).isoformat(),
            'scope':f'{len(verified)} date-verified sources plus {len(watch)} watch-list sources; not all 710 records',
            'baseline':'Saved content fingerprints, not an official-date approval','automaticEventChanges':False,'results':results}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    args.out.with_suffix('.md').write_text(summary(report))
    if args.save_baseline:
        updated={**previous,**{r['id']:r for r in results if r['status']=='ok'}}
        args.baseline.parent.mkdir(parents=True,exist_ok=True)
        args.baseline.write_text(json.dumps({'capturedAt':now.isoformat(),'sources':updated},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if any(r['status']=='ok' for r in results) else 1

if __name__=='__main__':raise SystemExit(main())
