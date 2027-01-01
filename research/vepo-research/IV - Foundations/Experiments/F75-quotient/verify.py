from fractions import Fraction as Q
from itertools import product
from collections import Counter
charged=0
def charge(k):
    global charged
    assert charged+k<=115000
    charged+=k

menu=[[(1,0,1,0)],[(0,1,0,1)],[(1,-1,1,1)],[(1,1,1,-1)],
      [(0,0,1,0),(1,0,0,1)],[(0,1,0,0),(1,1,1,0)]]
def trial(p,M,count):
    def val(x):
        return x%2 if p else Q(x)
    def dot(u,v):
        return val(sum(a*b for a,b in zip(u,v)))
    def retained(rows):
        b=[]
        for row in rows:
            if not any(row[2:]):continue
            if not b:b.append(row)
            elif val(b[0][2]*row[3]-b[0][3]*row[2]):
                b.append(row)
                break
        return b
    def shift(b,y):
        if not b:return (0,0)
        if len(b)==1:
            t=(0,0,0,1) if b[0][2] else (0,0,1,0)
            b=b+[t]
        a,c=b
        u,v=-dot(a,y),-dot(c,y)
        det=val(a[2]*c[3]-a[3]*c[2])
        # In the binary field every nonzero determinant is one.
        inv=1 if p else 1/det
        return val((u*c[3]-v*a[3])*inv),val((a[2]*v-c[2]*u)*inv)
    def lift(rows,y,z):
        t=shift(retained(rows),y)
        return tuple(val(a+b) for a,b in zip(z,t))
    grid=range(2) if p else [Q(i,2) for i in range(-M,M+1)]
    box=set(product(grid,repeat=2))
    targets=list(product(range(2),repeat=2))
    def play(y,z,j,fake):
        H=[]
        path=[]
        for step in range(3):
            key=j+sum((a+3)*(1+sum(int(v*2) if not p else v for v in values))
                      for a,values in path)
            i=key%len(menu)
            H+=menu[i]
            w=lift(H,y,z) if fake else z
            path.append((i,tuple(dot(row,y+w) for row in menu[i])))
        return tuple(path),H
    charge(4*len(box)*count*13)
    maxerr=maxbound=0
    for y,j in product(targets,range(count)):
        results=set()
        sim,real=Counter(),Counter()
        for z in sorted(box):
            path,H=play(y,z,j,True)
            sim[path]+=1
            real[play(y,z,j,False)[0]]+=1
            final=lift(H,y,z)
            assert play(y,final,j,False)[0]==path
            assert final not in results
            results.add(final)
            if not p:assert all((2*v).denominator==1 for v in final)
        boundary=len(results-box)
        tv=sum((sim-real).values())
        assert tv<=boundary
        if p:assert not boundary
        maxerr=max(tv,maxerr)
        maxbound=max(boundary,maxbound)
    # For fixed queries compare the simulator against the actual image cosets.
    charge(6**3*4*4)
    for a,b,c in product(menu,repeat=3):
        H=a+b+c
        for y,t in product(targets,repeat=2):
            def obs(x):
                w=lift(H,x,(0,0))
                return tuple(dot(row,x+w) for row in H)
            if p:
                same=any(all(dot(row,y+z)==dot(row,t) for row in H) for z in box)
                assert same==(obs(y)==obs(t))
            else:
                # check the compensating witness on the entire history
                if obs(y)==obs(t):
                    s=shift(retained(H),y)
                    r=shift(retained(H),t)
                    w=tuple(x-u for x,u in zip(s,r))
                    assert all(dot(row,y+w)==dot(row,t) for row in H)
    print(p,M,count,len(box),Q(maxerr,len(box)),Q(maxbound,len(box)),charged,flush=True)
trial(2,1,12)
trial(0,3,6)
trial(0,7,5)

