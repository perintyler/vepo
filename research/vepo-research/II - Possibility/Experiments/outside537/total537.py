from pin537 import *

def main():
    _,sizes,L=data()
    counts=Counter()
    total=Work()
    split=0
    def visit(C,o,p):
        nonlocal split
        import gc
        gc.collect()
        hint={8:1873,11:2167,13:2167}
        if not p and j in hint:
            bit=hint[j]
            n,z=visit(C,o,(bit,))
            m,y=visit(C,o,(-bit,))
            z.update(y)
            return n+m,z
        w,u=Work(),Work()
        P,R,o2=fixed(C,o,p,w) if p else (set(),C,o)
        try:
            I=compile_index(set(o2),R,o2,w)
            n=I[0]
            if not n:return 0,Counter()
            freq=Counter(t for t,_,_ in I[2].nodes[1:])
            bit=o2[freq.most_common(1)[0][0]] if freq else None
            z=Counter(outside(R,o2,I,u))
            for i in P:z[abs(i)]=n if i>0 else 0
            assert set(z)==set(o)
            print('ok',j,p,n.bit_length(),w['apply'],u['apply'])
            return n,z
        except OverflowError as e:
            if not (str(e)=='live' and 'bit' in locals() and bit):raise
            print('split',j,p,bit)
        finally:
            total['forward']+=w['apply']
            total['reverse']+=u['apply']
            total['divide']+=u['divide']
            total['sum']+=u['sum']
            total['nodes']+=w['nodes']+u['nodes']
            total['kept']+=w['kept']+u['kept']
            if 'I' in locals():del I
        split+=1
        assert split<=10
        n,z=visit(C,o,p+(bit,))
        m,y=visit(C,o,p+(-bit,))
        z.update(y)
        return n+m,z
    for j,(_,fixedbits,C,o) in [(j,L[j]) for j in [8,11,13]+[i for i in range(len(L)) if i not in first]]:
        n,z=visit(C,o,())
        assert n==sizes[j]
        for i in fixedbits:z[abs(i)]=n if i>0 else 0
        assert len(z)==1701
        counts.update(z)
    print('work',dict(total))
    print('values',json.dumps(counts,sort_keys=True))
if __name__=='__main__':main()
