from check514 import *
from spelling_files import family
assert translate({0:{0:127,1:-127},1:{1:127}},1)[1][1]==254
for pairs,stable,profile in [
    ([(set(),set())],{b'ab'},{}),
    ([({b'aaa'},{b'abb'}),({b'aaa',b'aab'},{b'aba'})],set(),{3:{b'aab':4,b'aaa':1,b'abb':11,b'abc':2,b'aca':9}}),
    ([(set(),{b'aaa'}),({b'aab'},set())],{b'aba'},{3:{b'abb':10,b'aac':5,b'aaa':1}})]:
    T,M,menus=family(pairs,stable,profile,Work())
    prior,size,a,_,_=compile_index(T,M,menus,len(pairs),0,Work())
    src=generate(len(pairs),T,M,menus,a,Work())
    verify(src,prior,T,pairs,stable,8)
