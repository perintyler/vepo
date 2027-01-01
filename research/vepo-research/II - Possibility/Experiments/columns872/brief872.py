from columns872 import *
rows=list(map(json.loads,(E/'main.log').read_text().splitlines()))
for r in rows:
    if r['key']=='hub' or r['bits']>=12:
        print(*(r.get(t) for t in ('key','bits','ext','sign','valid','reachable','nodes','memo','height','unknown')),r['sparse'])
for m in ('sparse','bdd'):
    total=Counter()
    for r in rows:
        if r['key']!='hub':total.update(r[m])
    print(m,total)
