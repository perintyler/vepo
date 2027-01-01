from input import *
from broadcast import longest,split,compact,_window,_count
a=longest(d)
m,t=split(d,a)
print(len(a),t,m,flush=True)
a,m,n=compact(d,a,m)
print(len(a),a,n,flush=True)
c=_count(d)
print([max(c(_window(d,a,i,i+1)[1]&s) for i in range(len(a)+1)) for s in m])
