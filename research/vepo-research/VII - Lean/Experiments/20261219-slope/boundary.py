"""Emit arithmetic proof terms for a finite exception list. Reviewed as Lean source."""
from certificate import cap
pairs = [(4,3),(5,3),(6,3),(8,5),(9,5),(9,6),(10,5),(10,6),(11,6),(11,7),(12,7)]
d = '(by decide)'
for T,K in pairs:
    g = cap(T,K)
    h = (1<<T)-K*g
    print(f'theorem at{T}x{K} (p : Earlier {T}) : Pack {T} {K} {g} {h} := by')
    def make(t,k,g,h):
        assert 0<=t<=T and 0<=h<=g
        if not h:
            assert g<=cap(t,k)
            return f'(p {t} {k-1} {g} {d} {d})'
        if g<=cap(t,k+1):
            return f'(pad {make(t,k+1,g,0)} {d} {d} {d} {d})'
        if (t,k,g,h)==(7,6,9,2):
            return '(detour p).1'
        if k<K:
            assert (t,k) in pairs and g==cap(t,k)
            return f'(reduceLarge (at{t}x{k} (p.lower {d})) {d} {d})'
        y=max(h,g-cap(t-1,k-1))
        x=g-y
        e=max(0,k*y+h+x-2**(t-1))
        a=make(t-1,k,y,h)
        b=make(t-1,k-1,x,e)
        print(f'  have q{t} : Pack {t} {k} {g} {h} :=\n    step (y:={y}) (x:={x}) (e:={e}) {d} {d} {d}\n      {a}\n      {b} {d}')
        return f'q{t}'
    print('  exact '+make(T,K,g,h)+'\n')
