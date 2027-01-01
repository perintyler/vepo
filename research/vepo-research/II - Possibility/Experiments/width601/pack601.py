from opt600 import *
import sys
sys.setrecursionlimit(3000)
class Packed(Scalar):
    def build(self,Q):
        dag=self.dag
        w=self.w
        at=defaultdict(int)
        nxt=[]
        for u,a in Q.items():
            codes={}
            def rec(v):
                if v<2:return (0,v*a)
                if v not in codes:
                    i,l,h=dag.nodes[v]
                    edges=rec(l),rec(h)
                    w.charge('labels',1,12288)
                    bit=1<<len(nxt)
                    at[i]|=bit
                    nxt.append(edges)
                    codes[v]=(bit,0)
                return codes[v]
            rec(u)
        mask=0
        # The root of each term is the final allocated label in that term.
        for k in range(len(nxt)):mask|=1<<k
        for edges in nxt:
            for child,_ in edges:mask&=~child
        assert mask.bit_count()==len(Q)
        levels=Counter()
        @cache
        def visit(i,key):
            if i>dag.n:
                assert key==0
                return 0,0
            w.charge('states',1,150000)
            w.charge('octets',(key.bit_length()+7)//8)
            levels[i]+=1
            branch=key&at[i]
            if not branch:return visit(i+1,key)
            w.charge('advance',branch.bit_count())
            m=n=key^branch
            a=b=0
            for j in bits(branch):
                (l,x),(h,y)=nxt[j]
                m|=l
                n|=h
                a+=x
                b+=y
            c,l=visit(i+1,m)
            d,h=visit(i+1,n)
            return a+c,self.make(i,l,h,b+d-a-c)
        try:return visit(1,mask)
        finally:
            w['width']=max(levels.values(),default=0)
            visit.cache_clear()
def trial(tag,dag,Q,O):
    w=Work()
    d,F=reorder(dag,Q,O)
    a=Packed(d,w)
    try:
        z,v=a.build(F)
        status='ok'
        rng=Random(601)
        for _ in range(60):
            x=rng.getrandbits(dag.n)
            y=z
            t=v
            while t:
                i,l,h,delta=a.nodes[t]
                if x>>O[i-1]&1:
                    y+=delta
                    t=h
                else:t=l
            assert y==direct(dag,Q,x)
    except OverflowError as ex:status=str(ex)
    print(tag,status,len(a.nodes)-1,len({q[0] for q in a.nodes[1:]}),dict(w))
def main():
    p,D,dag,b,Q,ix=read()
    L=factors(dag,Q)
    w=Work()
    S,F=L[0]
    O=separator(dag,F,S,w)
    trial('largest',dag,F,sorted(O))
    trial('reversed',dag,F,O[::-1])
    trial('separated',dag,F,O)
    full=sorted({i for S,F in L for i in bits(S)})
    grouped=[i for S,F in L for i in sorted(bits(S))]
    nested=[i for S,F in L for i in separator(dag,F,S,w)]
    trial('source',dag,Q,full)
    trial('grouped',dag,Q,grouped)
    trial('nested',dag,Q,nested)
    print('order',dict(w))
if __name__=='__main__':main()
