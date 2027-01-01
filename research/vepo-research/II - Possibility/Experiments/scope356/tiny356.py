from key356 import variant
from order_blocks import Work
from itertools import product
for dest,duplicate in [('a',False),('b',False),('a',True)]:
    P=['crates/a/one.rs',f'crates/{dest}/two.rs','crates/c/lib.rs']
    S=[[(0,b'f();\n'),(-1,b'fn f(){}\n')],[(2,b'fn f(){}\n')],[(0,b'fn f(){}\n'if duplicate else b'')]]
    old,new=[{p:b''.join(b for g,b in row if g*s>=0)for p,row in zip(P,S)}for s in (-1,1)]
    sizes=[]
    for mode in ('global','package'):
        C=variant(old,new,P,S,Work(),mode)
        good=[(i,j) for i,j in product([0,1],repeat=2) if all(any([0,i,j][abs(x)]==(x>0) for x in c)for c in C)]
        print(dest,duplicate,mode,C,good)
        sizes.append(len(good))
    assert sizes==([4,2] if duplicate else [2,2] if dest=='a' else [2,4])
