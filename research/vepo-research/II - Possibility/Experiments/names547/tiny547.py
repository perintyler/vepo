from names547 import *
from types import SimpleNamespace
from itertools import product
w=Work()
A=b'#[cfg(unix)] fn f() {}\n'
B=b'#[cfg(not(unix))] fn f() {}\n'
D=b'macro_rules! m { () => { fn f() {} } } m!();\n'
U=b'fn f() {}\n'
V=b'fn r#f() {}\n'
G=b'struct f { x: i32 }\n'
P=parse([A,B,D,U,V,G,A+B,U+D,U+V,U+G],w)
assert [len(z) for z in P]==[1,1,0,1,1,1,2,1,2,2]
p='crates/demo/src/lib.rs'
a=SimpleNamespace(atlas=SimpleNamespace(paths=[p],streams=[[(-1,U),(2,V)]]))
F=[(p,0,3,-1,1,1),(p,1,3,2,1,1)]
for i,j,b in [(0,1,True),(3,2,False),(3,4,True),(3,5,False)]:
    L=list(clauses(a,F,[P[i],P[j]]))
    assert bool(L)==b
    for bits in product([False,True],repeat=3):
        x=dict(enumerate(bits,1))
        assert (any(not satisfies(c[-1],x) for c in L))==(b and x[3] and not x[1] and x[2])
print(dict(w))
