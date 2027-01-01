from branch877 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r.get('unknown','ok'),r.get('target'),[(z.get('memo'),z.get('depth'),z.get('coefficients')) for z in r['compilers']],[(r[t].get('coefficients',0),r[t].get('pairs',0)) for t in ('forward','reverse') if t in r])
