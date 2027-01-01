from attain298 import *
p='crates/a/src/lib.rs'
q='crates/a/src/foo.rs'
b=b'mod foo;\n'
T={b:mods(b),b'x':[]}
assert not test({p:b,q:b'x'},T)
assert test({p:b,q:b''},T)==[(p,'foo')]
assert test({p:b},T)==[(p,'foo')]
n=0
for t in product(range(4),repeat=5):
    sat=all(any(v<=k for v in t[:2])or any(v>k for v in t[2:])for k in range(-1,4))
    assert sat==(min(t[:2])<=max(t[2:]))
    n+=1
print('controls',n)
