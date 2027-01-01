from panel865 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r.get('unknown','ok'),r.get('lo'),r.get('hi'),r.get('target'),*[sum(r.get(k,{}).get(p,0) for k in ['lw','rw']) for p in ['updates','pairs','coefficients','gates']])
old={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'sparse864/main.log').read_text().splitlines())}
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    q=old[r['key'],r['tag']]
    for k in ['volume','active','selected','path']:
        if k in r and k in q:assert r[k]==q[k]
