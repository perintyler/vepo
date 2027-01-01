from panel844 import E,json
def data(p):return map(json.loads,p.read_text().splitlines())
old={(r['tag'],r['j']):r for r in data(E.parent/'ablate838/main.log') if r['key']==143}
cases={}
for r in data(E/'main.log'):
    k=r['tag'],r['j']
    a=old[k]
    w=r.get('compile',{})
    print(*k,r['mode'],r.get('unknown','ok'),*[w.get(b,0) for b in ('proof','feasible','rectangles')],r.get('score'),r.get('work',{}).get('keep'))
    if 'counts' in r and k[0]=='provider':
        assert sum(r['counts'].values())==sum(old['provider',0]['counts'].values())
    for name in ['counts','outer','front']:
        if name not in r:continue
        if name in a:assert a[name]==r[name]
        assert cases.setdefault((k,name),r[name])==r[name]
