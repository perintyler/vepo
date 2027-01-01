from firsthit import *
def test(cls):
    rng=Random(12701)
    for n in range(2,8):
        X=(1<<n)-1
        for _ in range(14):
            d={b:rng.randrange(-3,4) for b in bits(X)}
            F=Counter()
            for _ in range(6):
                m=rng.randrange(X+1)
                if m.bit_count()>1:F[rng.randrange(2),m]+=rng.randrange(1,4)
            def bad(t):
                return sum(max(0,d[b]) for b in bits(t))>toll(d,F,t)
            ans=sum(not any(map(bad,accumulate(order,or_))) for order in permutations(bits(X)))
            assert cls(d,F,Limited()).solve()==ans
def run(cls,tags):
    test(cls)
    print('tiny ok',flush=True)
    for tag in tags:
        f,L,lo,x=data(tag)
        z,d,G,F=inspect(f,L,x)
        assert all(d[b]==0 for b in bits(x^lo)) and not any(m&(x^lo) for _,m in F)
        n=lo.bit_count()
        s=(x^lo).bit_count()
        w=Limited()
        try:
            algo=cls({j:d[j] for j in bits(lo)},F,w)
            count=algo.solve()
            ans=count*sum(comb(s,i)*(factorial(n+i)//factorial(n))*factorial(f.n-n-i-1) for i in range(s+1))
            assert json.loads((base/'blocks121'/(tag+'exact.json')).read_bytes())[1]<=ans<=factorial(f.n)
            if tag!='021':
                assert str(ans)==(base/'hazards125'/'second.log').read_text().split('\n'+tag+' ')[1].split()[0]
            print(tag,ans,w,flush=True)
        except OverflowError as ex:print(tag,ex,w,flush=True)
        del algo
        gc.collect()
if __name__=='__main__':run(First,['021','615'])
