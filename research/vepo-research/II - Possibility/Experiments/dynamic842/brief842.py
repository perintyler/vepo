from panel842 import E,json
def read(f):
    return {(r['key'],r['j'],r['tag']):r for r in map(json.loads,(E/f).read_text().splitlines())}
p=read('../ablate838/main.log')
a=read('main.log')
assert len(a)==14
for key,r in a.items():
    old=p[key]
    w=r.get('compile',{})
    print(*key,r.get('unknown'),*[w.get(k,0) for k in ['memo','hits','proof','scan','depth','free']],old.get('compile',{}).get('proof'),r.get('work',{}).get('states'))
    if 'counts' in r:
        for k in ['counts','outer','front']:
            if k in old and k in r:assert r[k]==old[k]
        if key[2]=='provider':
            assert sum(r['counts'].values())==sum(p[143,0,'provider']['counts'].values())
        p[key]=r
for j in [0,1]:
    for lo,hi in [('both','provider'),('provider','base')]:
        x,y=[p[143,j,t].get('counts') for t in [lo,hi]]
        if x and y:
            c=d=0
            for k in sorted(x.keys()|y.keys(),key=int):
                c+=x.get(k,0);d+=y.get(k,0)
                assert c<=d
