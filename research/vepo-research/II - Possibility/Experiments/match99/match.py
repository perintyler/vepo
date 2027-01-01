from equal import *
D=bit(60)|bit(84)
def setup():
    d,g,r,p,H,e,f=load()
    _,_,_,a,*_=json.loads((base/'simul92/pred.json').read_bytes())
    meta=Functions(d)
    assert d.node[a[83]][:2]==[15,1]
    dep=D|bit(15)|meta.support(a[59])
    # Added x60 when primary reads it, plus x84 when x15=0.
    primary,req=json.loads((base/'controls95/target.json').read_bytes())
    assert primary==H
    checks=[(x,y) for x,y in req if (x,y)!=(M,F)]+[(M^b,F) for b in bits(M)]
    assert len(checks)==422 and all(not dep&f for e,f in checks if e&bit(104))
    d,f,A,B=open_slices(base/'slice98')
    diff=sum(bit(i) for i in labels(S) if A[i-1]!=B[i-1])
    assert diff&~H==D and not x&bit(15)
    assert all(A[i-1]==1 for i in labels(diff))
    rows={int(j):v for j,v in forms.items()}
    change=diff&H&~parity
    rows[bit(104)]^=change
    print('offset support',labels(dep),'new coefficients',labels(change))
    return d,f,A,B,diff,H,checks,rows
def validate(diff,H,checks,rows):
    w=Counter()
    bad=[(labels(e),labels(t)) for e,t in checks if not ok(e,t,rows,w)]
    print('bad',len(bad),bad[:8],w)
    if bad:return False
    assert all(not x&~H for x in rows.values())
    linear=reduce(xor,(rows[b] for b in bits(M)))
    assert not linear&~S and not linear&D
    assert not diff&~(linear|D)
    print('parity',labels(linear|D))
    return True
if __name__=='__main__':
    d,f,A,B,diff,H,checks,rows=setup()
    if validate(diff,H,checks,rows):
        cells=measure(d,f,A,B)
        length=4981996002116168838264600729642598400+2*cells
        print('exact',length)
        Path(sys.argv[1],'match.json').write_text(json.dumps([length,rows]))
