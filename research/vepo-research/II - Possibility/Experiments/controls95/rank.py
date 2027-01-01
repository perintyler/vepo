from ctrl import *
def reduced(req):
    return [(e,f) for e,f in req if e and not any(not e&~x and not y&~f and (x,y)!=(e,f) for x,y in req)]
def solve(H,req,w):
    req=reduced(req)
    K=sorted({b for e,f in req for b in bits(e)},key=lambda b:(-sum(b&e!=0 for e,f in req),b))
    print('essential',len(req),'keys',len(K))
    by={b:[(e,f) for e,f in req if e&b] for b in K}
    rng=Random(9502)
    for rep in range(50):
        rows={}
        if rep:rng.shuffle(K)
        assigned=0
        for j in K:
            assigned|=j
            for attempt in range(128):
                rows[j]=H&rng.getrandbits(H.bit_length())
                if all(ok(e&assigned,f,rows,w) for e,f in by[j]):break
            else:break
        else:
            print('design',rep,'pivot',w)
            return rows
    print('stuck',w)
if __name__=='__main__':
    root=Path(sys.argv[1])
    H,req=json.loads((root/'target.json').read_bytes())
    eligible=[(e,f) for e,f in req if e.bit_count()<=f.bit_count()]
    w=Counter()
    rows=solve(H,eligible,w)
    if rows:
        assert all(ok(e,f,rows,w) for e,f in eligible)
        print('verified',w)
        (root/'forms.json').write_text(json.dumps(rows))
