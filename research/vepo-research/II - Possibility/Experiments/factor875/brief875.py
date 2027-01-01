from factor875 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r.get('unknown','ok'),r.get('target'),[z.get('coefficients',0) for z in r.get('initial',[])],[(r[t].get('coefficients',0),r[t].get('pairs',0),r[t].get('extracted',0)) for t in ('forward','reverse') if t in r])
