from math import gcd
def holds(t,x,y):
    op,c,a,b,yes=t
    z=c+a*x+b*y
    return yes==(z==0 if not op else z<0 if op<0 else z<=0 if op==1 else z>0)
normals={(1,0),(0,1),(1,1),(1,-1),(1,2),(1,-2),(2,1),(2,-1)}
def compress(trace,m,n):
    cells={}
    for op,c,a,b,yes in trace:
        f=gcd(a,b)*(1 if (a or b)>0 else -1)
        u,v=a//f,b//f
        assert (u,v) in normals
        z=cells.setdefault((u,v),[min(0,v*n),u*m+max(0,v*n),set()])
        if op==0:
            if yes:
                assert c%f==0
                z[0]=max(z[0],-c//f)
                z[1]=min(z[1],-c//f)
            elif c%f==0:z[2].add(-c//f)
        else:
            # Express as f*t+c <= 0 using the answer and integer domain.
            if op==-1:c+=1
            if op==2:yes=not yes
            if not yes:f,c=-f,1-c
            if f>0:z[1]=min(z[1],-c//f)
            else:z[0]=max(z[0],-(c//f))
    for z in cells.values():
        l,h,s=z
        z[2]={t for t in s if l<=t<=h}
        assert len(z[2])<=h-l
    return cells
def inside(cells,x,y):
    for (a,b),(l,h,s) in cells.items():
        t=a*x+b*y
        if t<l or t>h or t in s:return False
    return True
def unit():
    count=0
    for a,b in normals:
        for scale in [-30,-1,1,30]:
            for c in range(-7,8):
                for op in [-1,0,1,2]:
                    for yes in [False,True]:
                        t=(op,c,a*scale,b*scale,yes)
                        if not any(holds(t,x,y) for x in range(5) for y in range(5)):continue
                        cell=compress([t],4,4)
                        for x in range(5):
                            for y in range(5):
                                assert holds(t,x,y)==inside(cell,x,y)
                                count+=1
    print('unit',count)

