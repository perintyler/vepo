from hub280 import *
from collections import deque

def real():
    root=Path(__file__).parent.parent
    E={(i,j):d for i,j,d in ast.literal_eval(next(s[6:]for s in (root/'hub280'/'main.log').read_text().splitlines()if s.startswith('edges ')))}
    V=set(x for e in E for x in e)
    assert (len(V),len(E),sum(E.values()))==(75,407,986)
    return V,E

def cut(V,E,s,t,limit,w):
    w.charge('build',len(E))
    R={v:defaultdict(int)for v in V}
    for (a,b),m in E.items():
        R[a][b]+=m or limit
    value=0
    while value<limit:
        todo=deque([s])
        pred={s:s}
        while todo and t not in pred:
            a=todo.popleft()
            w.charge('search',len(R[a]))
            for b,c in R[a].items():
                if c and b not in pred:
                    pred[b]=a
                    todo.append(b)
        if t not in pred:
            B={e for e in E if e[0]in pred and e[1]not in pred}
            assert all(E[e]for e in B)and value==sum(E[e]for e in B)
            return value,B
        p=limit-value
        b=t
        while b!=s:
            a=pred[b];p=min(p,R[a][b]);b=a
        value+=p
        b=t
        while b!=s:
            a=pred[b]
            R[a][b]-=p;R[b][a]+=p;b=a
    return limit,None

def ways(E,p):
    z=[1]+[0]*p
    for c in E.values():
        assert c
        for j in range(p,c-1,-1):z[j]+=z[j-c]
    return sum(z)
if __name__=='__main__':
    V,E=real()
    w=Work()
    strength={e:cut(V,E,*e,11,w)[0]for e in E}
    print("strength",Counter(strength.values()))
    for p in range(11):
        G={e:E[e]for e in E if strength[e]<=p}
        F=E.keys()-G.keys()
        H=parts(V,F)
        print('p',p,'weak',len(G),sum(G.values()),'effects',ways(G,p),'cores',sorted(map(len,H),reverse=True),'all',ways({e:d for e,d in E.items()if d},p))
    print(w)
