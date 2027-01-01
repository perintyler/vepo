from couple845 import E,json,Q,tags
rows=list(map(json.loads,(E/'main.log').read_text().splitlines()))
def fmt(xs):return ' '.join(f'{float(x):.5f}' for x in xs)
for tag in tags:
    vals=[]
    for r in rows:
        if r['tag']!=tag:continue
        a,b=[list(map(Q,x)) for x in r['metrics']]
        c=list(map(Q,r['pair'] or []))
        if c:
            assert c[0]-c[1]==a[2]-b[2] and 0<=c[3]<=c[2]<=c[4]<=1
        print(tag,r['key'],fmt(a),fmt(b),fmt(c),r['width'][:3] if c else '')
        vals.append(a+b+c)
    assert len(vals)==6
    print('macro',tag,fmt(sum(x)/6 for x in zip(*vals)))
