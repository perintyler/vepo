from whole305 import *
p='crates/test/src/'
for link in (False,True):
    D=[{},{p+'lib.rs':b'mod x;\nfn ping(){}\n',p+'x.rs':b'ping();\n'if link else b'// empty\n',p+'other.rs':b'// separate\n'}]
    pair,old=graph(D,Work())
    L=pair.schedule(set())
    assert max(map(len,L))==1+int(link)
    costs('tiny',D,dict(refs=REFS,batches=L,fragments={}))
