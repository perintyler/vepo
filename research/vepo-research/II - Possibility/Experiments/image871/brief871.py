from image871 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['cap'],r.get('ends'),len(r.get('cuts',[])),r.get('unknown',''))
    for c in r['checks']:
        print(' ',len(c['bits']),len(c['ext']),c['sign'],*(c.get(t) for t in ('raw','valid','reachable','steps','core','total','memo','cuts','oracle')))
