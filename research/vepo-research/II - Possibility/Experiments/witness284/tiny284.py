from witness284 import *
p=Pair([{'a':b'fn f() {}','x':b'  f();\n  f();\n f();\n'},{'b':b'fn f() {}','x':b'  f();\n  f();\n f();\n'}],Work())
assert len(p.uses)==2
assert p.schedule(set())==[[0,1]]
assert p.schedule(set(p.uses))==[[0],[1]]
assert p.check({0})==set(p.uses)
for k in p.uses:assert p.schedule({k})==[[0,1]]
print(2,p.w)
p=Pair([{'a':b'fn f() {}','b':b'fn f() {}'},{'x':b'f();'}],Work())
assert not p.uses and not p.tags
print(0,p.w)
