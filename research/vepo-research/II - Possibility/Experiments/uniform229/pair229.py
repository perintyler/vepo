from uniform229 import *
folder=Path(__file__).parent
def read(name):
    return json.loads(next(s.split(' ',2)[2]for s in (folder/name).read_text().splitlines()if s.startswith('graph 604 ')))
F,H,a,M,missing=read('main.log')
h=read('close.log')[str(F)][1:]
t,n,g,R,C=next(v for v in fixtures()if v[0]=='604')
s=sizes[t]
d=2*len(s)+1
T=[r[:4]for r in R]
old,A=linear(g,T,h,Work())
f=Flow()
K=[[d*v-int(bool(F>>i&1)) for i,v in enumerate(r)]for r in A]
v,p=cut(g,s,K,d,f)
assert all(x&F==F for x in p) and str(F)not in M
print('pair',h,p,measure(g,s,T,h,p),f)
