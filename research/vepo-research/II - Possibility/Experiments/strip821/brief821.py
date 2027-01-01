from pathlib import Path
import json
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if 'unknown' in r:print('unknown',r['key'],r['unknown']);continue
    a,c,b=map(Counter,[r['lower'],r['exact'],r['base']])
    x=a['pairs']+a['expansion'];y=c['pairs']+c['expansion']
    print(r['key'],b['pairs'],x,y,c['pairs'],c['expansion'],round(x/b['pairs'],4),round(y/b['pairs'],4))
    tot.update(dict(done=1,base=b['pairs'],low=x,exact=y,lo_win=x<b['pairs'],ex_win=y<b['pairs'],better=y<x,lo_states=a['states'],ex_states=c['states'],orig=b['states'],lo_add=a['extend'],ex_add=c['extend'],pairs=c['pairs'],outer=c['expansion'],neg=c['negative']))
print(dict(tot))
