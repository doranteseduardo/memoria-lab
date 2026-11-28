#!/usr/bin/env python3
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit
import json
root=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        for name in ['href','src']:
            if name in a:self.links.append(a[name])
page=Page();page.feed((root/'dist/index.html').read_text());assert len(page.ids)==len(set(page.ids))
count=0
for link in page.links:
    u=urlsplit(link)
    if u.scheme or u.netloc:continue
    if u.fragment and not u.path:assert u.fragment in page.ids,link;continue
    if not u.path:continue
    with urlopen('http://127.0.0.1:4173/'+u.path) as response:assert response.status==200,link;count+=1
with urlopen('http://127.0.0.1:4173/benchmark.json') as r:d=json.load(r)
expected=3*9*d['configuration']['runsPerEngine']
assert len(d['runs'])==expected
assert d['configuration']['nativeFocusRing']=='none'
for engine in ['Rust','Eskiu']:
    assert all(r['ui']['focusRing']=='none' for r in d['runs'] if r['engine']==engine)
for p in [root/'web/dist/index.html',root/'web/dist/site.mjs',root/'shared/frontend/index.html',root/'shared/frontend/app.mjs',root/'shared/native/macos-host.m',root/'README.md']:
    assert not any(c in p.read_text() for c in ['·','—','–']),p
print(f'{count} local resources OK, section anchors OK, {expected} benchmark records, requested punctuation removed.')
