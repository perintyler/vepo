from routable858 import E,json
for r,p in zip(map(json.loads,(E/'main.log').read_text().splitlines()),map(json.loads,(E.parent/'ideals856/main.log').read_text().splitlines()),strict=True):
    assert (r['key'],r['tag'])==(p['key'],p['tag'])
    if 'unknown' in r:
        print(r['key'],r['tag'],r['unknown'])
        continue
    d=p['d']
    def volume(a):return sum(a.get(str(m),0) for m in {d//2,(d+1)//2})
    a,b,c=map(volume,[p['ideal'],r['counts'],p['static']])
    print(r['key'],r['tag'],len(r['cuts']),r['old'],b,round(a/b,6),round(b/c,6),r['counts']==p['static'],r['work'].get('subsets',0))
