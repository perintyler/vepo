from panel863 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r.get('unknown','ok'),r.get('lo'),r.get('hi'),r.get('target'),*[sum(r.get(k,{}).get(p,0) for k in ['lw','rw']) for p in ['updates','limbs','storage']])
