from route221 import *
def lift(d,t,m,J):
    @cache
    def rec(t):
        if t<2:return m if t else None
        i,a,b=d.nodes[t]
        h=1<<(i-1)
        if h&J:return rec(b if h&m else a)
        v=rec(a)
        if v!=None:return v
        v=rec(b)
        return None if v==None else v|h
    x=rec(t)
    rec.cache_clear()
    return x
def verify(A,R,J,data):
    rows=[]
    for (s,x),a in data:
        assert a>0 and s in (1,-1) and not x&~J
        h=lift(A.d,A.loss[int(s<0)],x,J)
        b=A.batch(h)
        assert A.hit(b)&J==x
        vals=[value(R,z,b)for z in A.B]
        assert s*(vals[0]-vals[1])>0
        rows.append((s*a,b))
    assert sum(y for y,b in rows)==0
    dis=sum(1<<i for i,p in enumerate(A.labels)if sum(y for y,b in rows if b&p))
    assert dis and not dis&J
    print("verified",J,len(rows),sum(max(0,y)for y,b in rows),dis.bit_count())
    print("lift",J,json.dumps(rows,separators=(',',':')))
def score(W,m):
    return W[0]+sum(W[b.bit_length()]for b in bits(m))
def log(s):
    for row in Path(__file__).with_name(s+".log").read_text().splitlines():
        q=row.split()
        if len(q)>2 and q[1]in ("no","yes"):yield q[0],q[1],json.loads(q[2])
if __name__=='__main__':
    for (t,n,g,R,C),(tag,(J,cert))in zip(fixtures(),saved(),strict=True):
        if t not in ('604','168','240'):continue
        A=Model(n,g,R,Work())
        W=[0]+[x-y for x,y in zip(*A.fees)]
        for i in range(1,len(W)):
            if not J>>(i-1)&1:W[i]=0
        raw=0
        for _,Z in cert:
            for s,m in zip((1,-1),Z):
                if s*score(W,m&J)<=0:raw+=1
        print("raw nonpositive",t,raw)
        for name,status,data in log("main"):
            if name!=t:continue
            if t=='604':
                assert status=='no'
                verify(A,R,J,data)
                for key,s,v in log("variants"):
                    assert s=="no"
                    verify(A,R,int(key),v)
            else:
                for m in range(A.all+1):
                    if A.hit(union(b for a,b in A.sig.items()if not a&~m))==m:
                        assert A.audit(m)>>(score(data,m&J)>0)&1
                print(t,"yes")

