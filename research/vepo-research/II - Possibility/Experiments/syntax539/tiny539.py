from native539 import *
run=native()
p='crates/demo/src/'
f={p+'lib.rs':b'mod child;\npub use child::Missing;\n'}
good={**f,p+'child.rs':b'// empty\n'}
bad={**f,p+'child.rs':b'fn bad(){\n'}
assert run('unresolved',good)
assert not run('missing',f)
assert run('local_missing',f,True)
assert not run('malformed',bad)
assert not run('local_malformed',bad,True)
