from verify708 import *
def get():
    p,j,y,B,F,D,K,s,x,u=next(v for v in known() if v[:2]==((16,0),11))
    return y,B,F,D,K,s,x
if __name__=='__main__':
    y,B,F,D,K,s,x=get()
    for i,j,h in s:
        print(i,j,[r for r in F-B if not valid(x,[r]) and {i,j}<=scope(r)],[(k,K[k][1]) for k in h])
    print(Counter(map(len,F-B)),Counter(map(len,B)))
    print(Counter(len(scope(q)) for p,q,n in K),len(D))
    print('extra',sorted(F-B,key=lambda t:(len(t),t))[:20])
    print('keys',len(x),len({abs(i) for p,q,n in K for i in q if abs(i)!=TRUE}),len(set(abs(i) for q in D.values() for i in q)))
    print('active terms', [t for t in K[:15]])
