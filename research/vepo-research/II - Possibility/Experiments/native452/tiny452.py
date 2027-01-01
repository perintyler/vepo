from native452 import *
scores=[0,5,7,1]
assert [int(scores[x]>(x&1)) for x in [0,1,3,2,0]]==[0,1,0,1,0]
t=Dictionary(3,{b"aaa",b"aaa",b"ccc"},{b"aab",b"ccc",b"cab"},{b"aaa":3,b"aab":2,b"baa":10,b"ccc":4,b"aba":5},Work())
v=Dictionary(2,set(),{b"aa",b"ba"},{},Work())
native({3:t,2:v},True)
