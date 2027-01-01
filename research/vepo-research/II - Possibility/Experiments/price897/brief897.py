from price897 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    for tag in ['zero','size','old']:
        if tag in r:
            s=r[tag]
            print(r['key'],tag,s['samples'],s.get('answer',[0])[:2],s.get('error',''),s['work'])
