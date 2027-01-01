"""Independent bottom-up verification. Input is JSON on stdin."""
import json
import sys


def check(cert):
    proved = []
    for node in cert:
        assert all(type(i) is int and i>=0 for i in node)
        t,k,g,h,*refs = node
        assert k>=1 and h<=g and k*g+h<=1<<t
        parents = [proved[i] for i in refs]
        if not parents:
            assert g==0 or (k==1 and h==0)
        elif len(parents)==1:
            time,width,count,promoted = parents[0]
            assert time==t and promoted==0 and g<=count and k+bool(h)<=width
        else:
            left,right = parents
            assert t>=1 and k>=2
            a,u,y,z = left
            b,v,x,e = right
            assert a==b==t-1 and u==k and z==h and v==k-1 and x+y==g
            # e of the x groups stay intact on erasure. The other
            # x-e each need one free leaf on the success side.
            assert k*y+h+(x-e)<=1<<(t-1), "success overflow"
        proved.append((t,k,g,h))
    return set(proved)


def table():
    u = {(0,1):1}
    for t in range(1,165):
        u[t,1]=1<<t
        for k in range(2,t+2):
            u[t,k]=min((1<<t)//k,u.get((t-1,k),0)+u[t-1,k-1])
    return u


if __name__=="__main__":
    if not __debug__:
        sys.exit("enable assertions")
    cert=json.load(sys.stdin)
    u=table()
    results=check(cert)
    for t in range(1,129):
        for k in range(2,t+2):
            assert (t,k,u[t,k],0) in results
    g=2**128//128
    assert (164,128,g,0) in results and (164,128,u[164,128],0) in results
    assert u[163,128]<g<=u[164,128]
    print(len(cert),"verified nodes, 8256 homogeneous maxima at depths 1..128")
    print("U(163,128), target, U(164,128)",u[163,128],g,u[164,128])
    # An extra peeled singleton would overflow the full success branch at 5,4.
    bad = [row[:] for row in cert]
    parent=next(n for n in bad if n[:4]==[5,4,8,0])
    parent[5]=next(i for i,n in enumerate(bad) if n[:4]==[4,3,5,0])
    try:
        check(bad)
    except AssertionError as error:
        assert str(error)=="success overflow"
        print("malformed certificate rejected")
    else:
        raise AssertionError("accepted a false claim")
