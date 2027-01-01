from detached307 import *
a='crates/a/src/'
D=[{a+'lib.rs':b'// root\n'},{a+'lib.rs':b'mod x;\nmod y;\n',a+'x.rs':b'ping();\n',a+'y.rs':b'fn ping() {}\n'}]
pair=Pair(D,Work())
f=Probe(pair,Work())
for i in (0,1):
    for j in (0,1):
        X=D[1].copy()
        X[a+'lib.rs']=b'// root\n'+b'mod x;\n'*i+b'mod y;\n'*j
        n,b=f.inspect(X)
        assert n==i and len(b)==i*(1-j)
print("four controls")
