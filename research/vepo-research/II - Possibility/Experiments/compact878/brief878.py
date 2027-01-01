from compact878 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    a,b=r['left'],r['right']
    print(r['key'],r['peak'],a['lower']+b['lower'],[i+j for i,j in zip(a['counts'],b['counts'])],len(r['steps']))
    if 'old' in r:print(r['old'],r['new'])
