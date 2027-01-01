from ideals856 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    if 'unknown' in r:
        print(r['key'],r['tag'],r['unknown'])
        continue
    d=r['d']
    def volume(k):return sum(r[k].get(str(m),0) for m in {d//2,(d+1)//2})
    a,b=volume('ideal'),volume('static')
    print(r['key'],r['tag'],r['mid'],len(r['arcs']),len(r['ideal']),a,b,a/b,r['idealwork'][0].get('proof'))
