from split285 import *
D=[{},{"a":b"fn a() { b(); }\nfn h() {}\n","b":b"fn b() { h(); }\n"}]
for cuts,k in [({},2),({"a":[16]},1)]:
    M=Model(D,cuts,Work())
    assert max(len(p)for p,C in M.run())==k
D=[{'p':b"fn f() {}\n",'u':b"f();\n"},{'q':b"fn f() {}\n",'u':b"f();\n"}]
M=Model(D,{},Work());assert max(len(p)for p,C in M.run())==2
