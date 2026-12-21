#!/usr/bin/env python3
"""Daily guard for dsf-eplo.org: compares every file in live_manifest.json with
the live host (sha256), and flags changed, missing (403/404) or HTML files that
lost Cache-Control no-cache. Read-only: never uploads or deletes anything.
Usage: python3 -I check_site_integrity.py [manifest]"""
import json, hashlib, sys, random, urllib.request, concurrent.futures as cf
M = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/knowledge/claude/site-build/live_manifest.json'
files = {k: v for k, v in json.load(open(M))['files'].items() if 'NOT ON HOST' not in v.get('note', '')}
def check(name):
    url = f'https://dsf-eplo.org/{name}?guard={random.random()}'
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'site-guard'}), timeout=60) as r:
            b = r.read(); cc = r.headers.get('Cache-Control', ''); lm = r.headers.get('Last-Modified', '')
    except urllib.error.HTTPError as e:
        return name, f'MISSING ({e.code})', ''
    except Exception as e:
        return name, f'ERROR ({e})', ''
    exp = files[name].get('sha256')
    if exp and hashlib.sha256(b).hexdigest() != exp:
        return name, 'CHANGED', lm
    if name.endswith('.html') and 'no-cache' not in cc:
        return name, 'NO-CACHE HEADER LOST', lm
    return name, 'OK', lm
with cf.ThreadPoolExecutor(8) as ex:
    res = list(ex.map(check, sorted(files)))
bad = [r for r in res if r[1] != 'OK']
print(f'Checked {len(res)} files; {len(bad)} problem(s).')
for n, s, lm in bad:
    print(f'  {s:22} {n}  {lm}')
sys.exit(1 if bad else 0)
