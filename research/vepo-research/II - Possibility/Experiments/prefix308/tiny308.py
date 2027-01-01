from prefix308 import *
p='crates/vepo_a/src/'
d={p+'lib.rs':b'mod foo;\nmod other;\n',p+'foo.rs':b'mod bar;\n',p+'foo/bar.rs':b'pub fn run() {}\n',p+'other.rs':b'use crate::foo::bar::run;\n'}
f=Index308([{},d],Work())
assert not f.observe(d)
X={**d,p+'lib.rs':b'mod other;\n'}
k,=f.observe(X)
assert k[2]==p+'foo/bar.rs' and k[3] and k[4]
X[p+'lib.rs']=b'// detached\n'
assert not f.observe(X)
print('controls')
