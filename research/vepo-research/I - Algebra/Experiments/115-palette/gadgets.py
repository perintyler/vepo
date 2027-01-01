def instance(n,clauses):
    A,B=0,1
    roles=[]; weak=[]
    def guard(x,y):
        k=len(roles)
        roles.extend([x,y,x,y]);weak.append((k,k+3))
    def R(x,y,z):
        k=len(roles)
        roles.extend([x,y,y,x,x,z]);weak.extend([(k,k+2),(k+3,k+5)])
    guard(A,B)
    for i in range(2,2+2*n+len(clauses)):
        guard(i,A);guard(i,B);R(i,A,B)
    for i in range(n):
        R(A,2+2*i,3+2*i)
        R(B,2+2*i,3+2*i)
    for j,row in enumerate(clauses):
        u=2+2*n+j
        x,y,z=(2*abs(i)+int(i<0) for i in row)
        R(u,x,y);R(B,u,z)
    strong=[];tail={}
    for i,a in enumerate(roles):
        if a in tail:strong.append((tail[a],i))
        tail[a]=i
    assert len(set(v for edge in weak for v in edge))==2*len(weak)
    return [i//2 for i in range(len(roles))],strong,weak
