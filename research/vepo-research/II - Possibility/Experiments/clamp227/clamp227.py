from switch226 import *
from closure import _cut
from atomic_groups import Groups,union

def interval(g,A,f):
    rules=[(-b.bit_length(),j.bit_length())for b,m in g.pred.items()for j in bits(m)]
    vectors=list(dict.fromkeys(map(tuple,A)))
    L,U=g.universe,0
    while True:
        last=L,U
        for r in vectors:
            v=[(len(r)+1)*x+1 for x in r]
            _,L,_,p=_cut(v,rules,0,g.universe^L,f)
            assert not p
            _,U,_,p=_cut(r,rules,U,0,f)
            assert not p
        if last==(L,U):return L,U

def signs(g,A):
    bad=sum(1<<i for i in g.ids if any(r[i]<0 for r in A))
    L=sum(b for b,p in g.pred.items()if not (p|b)&bad)
    U=union((1<<i)|g.pred[1<<i]for i in g.ids if any(r[i]>0 for r in A))
    return L,U

def fix(g,s,A,L,U):
    free=list(bits(U&~L))
    idx={b:i for i,b in enumerate(free)}
    G=Groups(list(range(len(free))),[(-idx[b]-1,idx[j]+1)for b in free for j in bits(g.pred[b]&U&~L)])
    S=[s[b.bit_length()-1]for b in free]
    Q=[[r[b.bit_length()-1]for b in free]for r in A]
    def recover(x):return L|sum(free[b.bit_length()-1]for b in bits(x))
    gain=sum(r[b.bit_length()-1]for b in bits(L)for r in A)
    return G,S,Q,recover,gain

def study(t,kind,g,s,T,h,B,w):
    old,A=linear(g,T,h,w)
    f=Flow()
    L,U=interval(g,A,f)
    l,u=signs(g,A)
    assert not l&~L and not U&~u
    G,S,Q,lift,gain=fix(g,s,A,L,U)
    f1,f2,f3=Flow(),Flow(),Flow()
    D,W,R,lift2,gain2=fix(g,s,A,l,u)
    rows=[]
    for k in fees:
        v,p=cut(G,S,Q,k,f1)
        plan=list(map(lift,p))
        a,b=measure(g,s,T,h,plan)
        c,q=cut(g,s,A,k,f2)
        r,z=cut(D,W,R,k,f3)
        assert c==v+gain==r+gain2==old-a-k*b
        rows.append([k,a,b,plan])
    print('graph',t,kind,json.dumps([L,U,l,u,rows]))
    print(t,kind,len(s),len(W),len(S),f.subproblems,f.arc_visits,f1.arc_visits,f2.arc_visits,f3.arc_visits)

if __name__=='__main__':
    for a in traces():study(*a)
