from pull908 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    for t in ('zero','size','old'):
        if t in r:print(r['key'],t,r[t].get('error',''),r[t]['work'])
