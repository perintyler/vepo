from native510 import *
from joint_profile import analyze
from itertools import combinations
for pairs,stable,v in [
    ([(set(),{b'aaa'}),(set(),set())],{b'ab'},{b'aba':{0:4,1:-3},b'aab':{0:0,2:2}}),
    ([({b'aaa'},{b'abb'}),({b'aaa',b'aab'},{b'aba'})],set(),{b'aab':{0:7,1:-1,2:2},b'aaa':{0:3,1:-2},b'abb':{0:1,2:10}}),
    ([(set(),set())],{b'ab'},{}),
]:
    base,gains,roots=analyze(pairs,stable,v,Work())
    curve=[(0,())]
    for k in range(1,len(pairs)+1):
        curve.append(max((choose(gains,roots,pool)[0],pool) for pool in combinations(range(len(pairs)),k)))
    src,size,ms,plan,expected=build(pairs,stable,v,base,gains,roots,curve,Work())
    verify(src,pairs,stable,ms,plan,expected,Work())
