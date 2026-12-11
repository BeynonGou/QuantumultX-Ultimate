#!/usr/bin/env python3
"""Static audit only; does not claim to emulate the QX tunnel."""
from pathlib import Path
import json, re, hashlib, ipaddress, sys, urllib.request, concurrent.futures
ROOT=Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def require(c,msg):
    if not c: raise AssertionError(msg)
mods=load('Rules/modules.json')
links=load('Docs/upstream.json')
seen={}
policies=set()
expected={m['path'] for m in mods}
require(expected=={str(p.relative_to(ROOT)) for p in (ROOT/'Rules').rglob('*.list')},'Unlisted/missing module')
for m in mods:
    p=m['path']; n=m['policy']; policies.add(n)
    require(m['default'] in ('proxy','direct'),p)
    count=0
    for l in (ROOT/p).read_text().splitlines():
        if not l.strip() or l.startswith('#'): continue
        fields=[s.strip() for s in l.split(',')]
        require(len(fields)==3,p+': fields')
        t,v,a=fields
        require(a==m['default'],p+': action')
        if t=='ip-cidr':
            net=ipaddress.ip_network(v,strict=True)
            require(p=='Rules/Network/LAN.list' and str(net) in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16','127.0.0.0/8'),p+': IP')
        else:
            require(t in ('host','host-suffix') and re.fullmatch(r'[a-z0-9_](?:[a-z0-9_.-]*[a-z0-9])?',v) and '..' not in v,p+': domain '+v)
        require((t,v) not in seen,'Duplicate '+v)
        seen[t,v]=(n,p); count+=1
    require(count==m['count'],p+': count mismatch')
# Cross-module host/suffix overlaps, in addition to exact duplicate keys.
overlaps=[]
domains=[(t,v,n) for (t,v),(n,p) in seen.items() if t in ('host','host-suffix')]
for t,v,n in domains:
    for qt,qv,qn in domains:
        if n!=qn and qt=='host-suffix' and (v==qv or v.endswith('.'+qv)):
            overlaps.append((v,n,qv,qn))
require(not overlaps,'Cross-module suffix overlap: '+str(overlaps[:10]))
# Profile references are disabled and every target must exist.
prefix='https://raw.githubusercontent.com/BeynonGou/QuantumultX-Ultimate/main/'
for f in (ROOT/'Profiles').glob('*.txt'):
    for l in f.read_text().splitlines():
        if l.startswith('#') or not l.strip(): continue
        if 'force-policy=' in l:
            p=l.split('force-policy=',1)[1].split(',')[0].strip()
            require(p in policies|{'proxy','direct','reject'},f.name+': missing policy')
        if l.startswith(prefix):
            target=l.split(',')[0][len(prefix):]
            require((ROOT/target).is_file(),f.name+': missing target')
        if l.startswith('https://') or l.startswith('event-interaction '):
            require('enabled=false' in l,f.name+': default enabled')
# Detect accidental credentials/config files. The test itself uses split string literals.
for p in ROOT.rglob('*'):
    if not p.is_file() or p.name=='LICENSE' or '__pycache__' in p.parts or '.git' in p.relative_to(ROOT).parts: continue
    require(p.suffix not in ('.p12','.pem','.key','.mobileconfig','.conf'),str(p)+': prohibited file')
    s=p.read_text(encoding='utf-8')
    bad=['doata'+'.net', 'vmess'+ '=', 'shadowsocks'+ '=', 'trojan'+ '=', 'private'+'-key=', '-----BEGIN '+'PRIVATE KEY-----', 'ghp'+'_']
    require(not any(x.lower() in s.lower() for x in bad),str(p)+': secret indicator')
# Check format + hashes of upstream references optionally; changed contents prompt human review.
def verify(x):
    req=urllib.request.Request(x['url'],headers={'User-Agent':'QX-Ultimate-audit/1.0'})
    with urllib.request.urlopen(req,timeout=25) as r:
        require(r.status==200 and r.geturl().startswith('https://raw.githubusercontent.com/'),x['url']+': status/redirect')
        data=r.read(8_000_001)
    require(0<len(data)<=8_000_000,x['url']+': size')
    require(not data.lstrip().lower().startswith((b'<html',b'<!doctype')),x['url']+': HTML')
    if x.get('type')=='icon': require(data.startswith(b'\x89PNG\r\n\x1a\n'),x['url']+': not PNG')
    require(hashlib.sha256(data).hexdigest()==x['sha256'],x['url']+': hash changed; review before updating manifest')
    return x['url']
if '--online' in sys.argv:
    urls={x['url']:x for x in links}
    for m in mods:
        for x in m['sources']: urls[x['url']]=x
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for u in pool.map(verify,urls.values()): print('OK',u)
    print('Upstream checks:',len(urls))
print('PASS:',len(mods),'modules,',len(seen),'rules,',len(links),'external references, zero duplicate/cross-module domain conflicts')
