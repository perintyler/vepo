from dp565 import *
def budgets(B,cap,P,end):
    i=0
    best=None
    out=[]
    for k in range(end+1):
        while i<len(B) and B[i][0]<=k:
            h,v,n,y=B[i]
            u=v-h*P
            if best is None or best[1]>u:best=(h,u,n,y)
            else:
                assert best[1]==u
                best=(h,u,n+best[2],y)
            i+=1
        if best is None or best[1]+k*P>cap:out.append(None)
        else:out.append(best)
    return out

def main(ties):
    T,P,cap,N=data()
    w=Work()
    A=join(T,P,cap,w,ties=ties)
    H=budgets(A,cap,P,66597)
    assert all(H)
    print('work',len(A),dict(w))
    print('budgets',len(H),'distinct',len({u for h,u,n,y in H}),'ties',sum(n>1 for h,u,n,y in H),'max',max(n for h,u,n,y in H))
    print('gaps',sum((u+k*P) for k,(h,u,n,y) in enumerate(H))/(len(H)*N),max(u+k*P for k,(h,u,n,y) in enumerate(H))/N)
    print('costs',digest([str(sha256(str(u).encode()).hexdigest()) for h,u,n,y in H]),'counts',digest([n for h,u,n,y in H]))
    print('strict',sum(v-P*h<0 for h,v,n,y in A if 0<h<66597),max(k-h for k,(h,u,n,y) in enumerate(H)))
    for k in sorted({0,213,820,1058,33298,61955,66596,66597,max(range(len(H)),key=lambda k:H[k][2])}):
        h,u,n,y=H[k]
        print('sample',k,h,u/N,n)
        print('json',json.dumps([k,h,u,n,y]))
if __name__=='__main__':main(True)
