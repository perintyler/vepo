from upper import *
mask=sum(map(bit,[15,23,76,77,79,81,94,95,96,99,101,105,106,107,110,111,116,120,122,125,131,132,133,134,135,136,148]))
x=sum(map(bit,[95,99,125,131,133]))
root=1384
forms,hard,_,P,*_=json.loads((base/'syndrome97/proof.json').read_bytes())
parity=M^reduce(xor,[forms[str(b)] for b in bits(M)])
S=P&~M
U=(1<<151)-1
def run(folder):
    g,r,n=inputs(base/'moment88','021')
    m=[v[1] for v in r]
    w=Counter()
    d=Back(n)
    funcs=Functions(d)
    samples=[]
    def step(a):
        w['edges']+=a
        if w['edges']>4000000:raise OverflowError('total')
    for y in [x,x^bit(133)]:
        old=sum(map(len,g))
        step(old)
        h=[[(j,t if not t or not bit(abs(t))&mask else 0) for j,t in edges
            if not t or not bit(abs(t))&mask or bool(y&bit(abs(t)))==(t>0)] for edges in g]
        out=[]
        for u in [root]+[i for i,*_ in hard]:
            d.visits=0
            f=d.reach(u,h,m)
            step(d.visits)
            for z in [y,y|(U&~mask)]:
                step(old)
                assert d.value(z,f)==direct(z,u,g,m)
            out.append(f)
            lo=sum(1<<j for j,v in enumerate(f) if v==1)
            hi=sum(1<<j for j,v in enumerate(f) if v)
            support=reduce(or_,map(funcs.support,f))
            print(r[u][0],lo.bit_count(),hi.bit_count(),'support',labels(support),'lost',labels(S&~lo),'extra',labels(hi&~S))
        print('equal',out[1]==out[2]==out[3])
        A,B=out[:2]
        print('A but not B',[(j+1,v,b) for j,(v,b) in enumerate(zip(A,B)) if S>>j&1 and d.op(v,b,False)!=v])
        print('B but not A',[(j+1,v,b) for j,(v,b) in enumerate(zip(A,B)) if S>>j&1 and d.op(v,b,False)!=b])
        print('G read',labels(mask&~sum(1<<j for j,v in enumerate(B) if v==1)))
        samples.append(out)
    print('different',[(j+1,a,b) for j,(a,b) in enumerate(zip(samples[0][1],samples[1][1])) if a!=b])
    print('counts',w,d.stats())
    (folder/'slices.json').write_text(json.dumps([d.node,samples]))
if __name__=='__main__':run(Path(sys.argv[1]))
