"""Publish a traceable projection without commercial aggregation links.

The immutable baseline retains all original material. Public cards remain one-to-one.
"""
from pathlib import Path
import re, json, html
from urllib.parse import urlsplit
from datetime import date

ROOT = Path(__file__).resolve().parents[1]

# Progress states describe where an announcement stands, never when it happens.
# A state patch deliberately carries no date, so it can never reach RadarCore.isFormal
# and can never enter a countdown, the calendar, the timeline or the deadline lists.
STATES = {
    '已截止': '報名／受理已截止',
    '尚未公告': '年度簡章尚未公告',
    '簡章草案': '簡章草案，日期未定案',
}

def approved_url(value, policy):
    try:
        u = urlsplit(html.unescape(value)); host = (u.hostname or '').lower()
        if u.scheme not in ('http','https') or not host or u.username or u.password: return False
        return (any(host.endswith(s) for s in policy['allowGovernmentEducationSuffixes'])
                or host in policy['institutionHosts'] or host in policy['commercialExceptions'])
    except ValueError: return False

def set_attr(text, key, value):
    value = html.escape(str(value), quote=True)
    pattern = r'\b' + re.escape(key) + r'="[^"]*"'
    if re.search(pattern, text): return re.sub(pattern, lambda _: key+'="'+value+'"', text, count=1)
    return text.replace('<article ', '<article '+key+'="'+value+'" ', 1)

def project_records(baseline, verification, policy):
    records = re.findall(r'<article\b.*?</article>', baseline, re.S)
    output, audit = [], []
    for index, original in enumerate(records,1):
        key = f'radar-{index:04}'
        patch = verification['records'].get(key)
        current = set_attr(original, 'data-record-id', key)
        if patch:
            state = patch.get('state')
            assert bool(state) != bool(patch.get('date')), key+' must carry either a confirmed date or a progress state'
            source = verification['sources'][patch['source']]
            assert approved_url(source['url'],policy)
            if state:
                assert state in STATES, key+' uses an unknown progress state: '+state
                assert not patch.get('endDate'), key+' may not pair a progress state with a date range'
                attrs = {'data-date':'', 'data-date-valid':'0', 'data-official':'1', 'data-status':state, 'data-source':'有連結', 'data-verified-at':verification['checkedAt'], 'data-publisher':source['publisher'], 'data-state':state}
                display, quality = STATES[state], state+' · '+verification['checkedAt']
            else:
                date.fromisoformat(patch['date'])
                if patch.get('endDate'): assert date.fromisoformat(patch['endDate']) >= date.fromisoformat(patch['date'])
                attrs = {'data-date':patch['date'], 'data-date-valid':'1', 'data-official':'1', 'data-status':'官方已查證', 'data-source':'有連結', 'data-verified-at':verification['checkedAt'], 'data-publisher':source['publisher']}
                display = patch['date'] + (' ～ '+patch['endDate'] if patch.get('endDate') else '')
                quality = '官方已查證 · '+verification['checkedAt']
            for k,v in attrs.items(): current = set_attr(current,k,v)
            if patch.get('title'): current = re.sub(r'<h3>.*?</h3>', lambda _: '<h3>'+html.escape(patch['title'])+'</h3>',current,count=1,flags=re.S)
            current = re.sub(r'<div class="date">.*?</div>',lambda _: '<div class="date">'+display+'</div>',current,count=1,flags=re.S)
            current = re.sub(r'<small>.*?</small>',lambda _: '<small>'+html.escape(source['publisher'])+'</small>',current,count=1,flags=re.S)
            current = re.sub(r'<p class="quality">.*?</p>',lambda _: '<p class="quality">'+quality+'</p>',current,count=1,flags=re.S)
            current = re.sub(r'<p class="count">.*?</p>','<p class="count"></p>',current,count=1,flags=re.S)
            # Retain the old text in the immutable baseline; publish the official correction.
            current = re.sub(r'<p(?! class="(?:quality|count)")[^>]*>.*?</p>', '', current, flags=re.S)
            current = re.sub(r'<a\b.*?</a>', '', current, flags=re.S)
            note = '<p>'+html.escape(patch.get('note',''))+'</p>'
            link = '<a href="'+html.escape(source['url'],quote=True)+'" target="_blank" rel="noopener noreferrer">官方公告 ↗</a>'
            current = current.replace('</article>',note+link+'</article>')
        suppressed = []
        def filter_link(match):
            anchor = match.group(0); href = re.search(r'href="([^"]*)"',anchor)
            if href and approved_url(href.group(1),policy): return anchor
            suppressed.append(html.unescape(href.group(1)) if href else '')
            return '<span class="source-pending">官方來源待補</span>'
        current = re.sub(r'<a\b.*?</a>',filter_link,current,flags=re.S)
        if suppressed:
            current = set_attr(current,'data-source','缺少連結')
            if not patch:
                current = set_attr(current,'data-official','0')
                current = re.sub(r'<p class="quality">.*?</p>',lambda _: '<p class="quality">日期待複核 · 官方來源待補</p>' if 'data-date-valid="1"' in current else '<p class="quality">待查核 · 官方來源待補</p>',current,count=1,flags=re.S)
        output.append(current)
        audit.append({'record_id':key,'verified_source':patch['source'] if patch else None,'suppressed_urls':suppressed})
    assert len(output)==710
    return '\n'.join(output), audit
