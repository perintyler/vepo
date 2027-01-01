from reward589 import *
def opt(s,W,t):
    low=set(s.a.free)
    high=set(low)
    ways=1
    for choices in s.choices:
        s.w.charge('ties',len(choices))
        values=[t.numerator*sum(W[j] for j in S)-t.denominator*v for S,v in choices]
        best=max(values)
        L=[S for (S,v),score in zip(choices,values) if score==best]
        ways*=len(L)
        low.update(frozenset.intersection(*L))
        high.update(frozenset.union(*L))
    return ways,low,high
def main():
    p,C,J,ix,D,trans,P,M,B,A=domain()
    path=Path(__file__).parent/'main.log'
    assert sha256(path.read_bytes()).hexdigest()=='633d5e89a0f011cd886f6a58a07c3144c48813f1e3074f919641f1f5dd86eb10'
    q=[(Fraction(a,b),set(S)) for a,b,h,v,S in json.loads(path.read_text().split('json ')[1])]
    W={j:p.chunks[j][4] for j in B}
    s=Rewards(B,A)
    ways=Counter()
    for k,(t,S) in enumerate(q):
        if k:
            n,low,high=opt(s,W,t)
            assert low==q[k-1][1] and high==S
            ways[n]+=1
        mid=(t+q[k+1][0])/2 if k+1<len(q) else t+p.a.total
        assert opt(s,W,mid)==(1,S,S)
    print('ties',ways,dict(s.w))
if __name__=='__main__':main()
