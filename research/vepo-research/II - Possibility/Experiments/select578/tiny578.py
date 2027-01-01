from final577 import *
tab={s:(s.bit_count(),s|((s==3)<<2)) for s in range(4)}
for o in permutations([0,1]):
    for mode,n in [(1,2),(2,3)]:
        a=compile_dd(tab,o,mode)
        assert len(a[1])-1==n
        assert all(check(a,s)==(v,w if mode==2 else 0) for s,(v,w) in tab.items())
print('both orders match')
