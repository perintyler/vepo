from audit867 import *
from types import SimpleNamespace
p='crates/x/src/lib.rs'
buf=b'mod foo;\n'
left,right=tuple(targets(p,buf))[0]
@cache
def options(path,buf):return tuple(targets(path,buf))
with patch('attached_inverse.targets',options):
    for q in (left,right):
        image=observe([p,q],{p:buf,q:b'fn f() {}\n'},Budget())
        assert set(image)=={p,q}
    try:observe([p,left,right],{p:buf},Budget())
    except ValueError:pass
    else:assert False
a=SimpleNamespace(paths=[p],streams=[[(1,b'ab'),(-1,b'a'),(-1,b'b')]])
store={}
assert all(versions(a,{1:v},store,Budget()).get(p,None)==b'ab' for v in (True,False))
assert len(store)==2 and len(set(store.values()))==1
print('ok')
