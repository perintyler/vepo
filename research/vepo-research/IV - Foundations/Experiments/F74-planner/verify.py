from itertools import combinations,product
from pathlib import Path
import unittest
import planner
import test_planner
import receipts

charged=0
def charge(n):
    global charged
    assert charged+n<=110000
    charged+=n

orig=planner._reduce
def reduce(*args):
    charge(1)
    return orig(*args)
planner._reduce=reduce
raw=planner.plan
def plan(k,u,**kw):
    m=len(k)+len(u)
    charge(1+m*(m-1)//2)
    return raw(k,u,**kw)
planner.plan=test_planner.plan=plan
suite=unittest.defaultTestLoader.loadTestsFromModule(test_planner)
assert unittest.TestResult()
result=unittest.TestResult()
suite.run(result)
assert result.testsRun==4 and result.wasSuccessful(),(result.errors,result.failures)
exec(Path("PLANNER.md").read_text().split(chr(96)*3+"python")[1].split(chr(96)*3)[0],{})
print("unit+doc",charged,flush=True)
def known(n):
    return {0:0,**{1<<i:0 for i in range(n)},(1<<n)-1:1}
for n in range(2,8):
    for r in range(1,4):
        u=[(1<<i)-1 for i in range(2,n)]
        assert plan(known(n),u,waves=r).worst==sum(receipts.schedule(n,r))
print("prefix",charged,flush=True)
for replies in product(range(2),repeat=4):
    truth=dict(zip((7,56,3,24),replies))
    k=known(6)
    for r in (2,1,0):
        a=plan(k,truth.keys()-k.keys(),waves=r,budget=3-(len(k)-8))
        assert a.worst is not None
        if a.witness:
            x,y=a.witness.left,a.witness.right
            assert x&y==0 and k[x|y]-k[x]-k[y]==a.witness.effect.lo!=0
            break
        assert a.batch
        k.update({m:truth[m] for m in a.batch})
    else:raise AssertionError
print("adaptive",charged,flush=True)
# Four edits need exactly two new masks if a pair has either
# its complementary pair or a containing triple available.
items=[3,5,6,9,10,12,7,11,13,14]
cases=0
for size in range(4):
    for menu in combinations(items,size):
        ok=any((x^15 in menu or any(x|y==y and y!=x for y in menu))
               for x in menu if x.bit_count()==2)
        assert plan(known(4),menu,waves=1).worst==(2 if ok else None)
        cases+=1
print("menu",cases,charged)
