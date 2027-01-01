from bundle510 import *
def verify(src,pairs,stable,ms,plan,expected,w):
    with TemporaryDirectory() as folder:
        source=Path(folder)/'index.c'
        lib=source.with_suffix('.so')
        source.write_text(src)
        opts=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
        subprocess.run(['cc','-std=c11','-O0','-Wall','-Wextra','-Werror',*opts,source,'-o',lib],check=True)
        f=c.CDLL(str(lib))
        f.size_state.restype=c.c_size_t
        f.init.argtypes=[c.c_void_p]
        f.init.restype=None
        for func in (f.toggle,f.select_budget,f.selected):func.argtypes=[c.c_void_p,c.c_uint]
        f.lookup.argtypes=[c.c_void_p,c.c_char_p,c.c_size_t]
        state=c.create_string_buffer(f.size_state())
        f.init(state)
        mask=0
        N=len(pairs)
        assert f.lookup(state,b'',0)==0 and f.toggle(state,N)==-1 and f.select_budget(state,N+1)==-1
        def move(x,k):
            nonlocal mask
            for b in bits(x^mask):
                assert f.toggle(state,b.bit_length()-1)==0
                w.charge('toggles',1)
            assert f.select_budget(state,k)==0
            mask=x
        def lookup(s,yes):
            raw=f.lookup(state,s,len(s))
            assert raw&1==yes and 0<=raw//2<=len(s)
            w.charge('cases',1)
            if yes:assert raw//2==len(s)
            return raw//2
        # Re-evaluate every reachable projected assignment and its actual sampled negatives.
        check=[Fraction(0) for _ in expected]
        for n,m in ms.items():
            t=m.table
            for u,(k,(flag,j0,j1)) in enumerate(plan[n]):
                cost=m.mandatory()
                for on,j in enumerate([j0] if flag is None else [j0,j1]):
                    for byte,scope,groups in cases(m,j,flag,on):
                        b=0 if flag is None else 1<<flag
                        seen=scope|b
                        part=t.columns[j][byte]
                        for d,xs in groups.items():
                            if not d:continue
                            for x in xs:
                                move(x,k)
                                assert f.selected(state,n)==j
                                for i in bits(d):lookup(t.words[i.bit_length()-1],True)
                                for i in bits(part&t.sample&~d):
                                    q=lookup(t.words[i.bit_length()-1],False)
                                    z=m.weights[i]
                                    w.charge('sum',len(z))
                                    mass=sum(a*(2 if not h or h&x else 0 if h&seen else 1)
                                             for h,a in z.items())
                                    assert q>=2
                                    cost+=Fraction((q-1)*mass,2<<seen.bit_count())
                stop=plan[n][u+1][0] if u+1<len(plan[n]) else len(check)
                for y in range(k,stop):check[y]+=cost
        assert check==expected
        rng=random.Random(510)
        for k in [*range(len(expected)),N]:
            for x in (0,(1<<N)-1,rng.getrandbits(N)):
                move(x,k)
                d=assemble(pairs,stable,x)
                lengths=set(map(len,d))
                for n,m in ms.items():
                    rule=next(rule for i,rule in reversed(plan[n]) if i<=k)
                    flag,j0,j1=rule
                    j=j1 if flag is not None and x>>flag&1 else j0
                    assert f.selected(state,n)==(j if n in lengths else -1)
                    for s in m.table.words+[bytes([b])*n for b in (0,128,255)]:
                        probes=lookup(s,s in d)
                        assert (probes==0)==(n not in lengths)
                assert lookup(b'ax',b'ax' in d)>=0
        print('C',f.size_state(),len(check),dict(w))
if __name__=='__main__':
    w=Work()
    paths,*data=pinned(w)
    print('proof',dict(w))
    src,size,ms,plan,expected=build(*data,Work())
    print('sha',sha256(src.encode()).hexdigest())
    verify(src,*data[:2],ms,plan,expected,Work())
