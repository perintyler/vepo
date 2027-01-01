from selector578 import *
from source_ordinal import digest
from affine_sweep import bits
def pack():
    p,C,J,x,y,u,v=endpoints()
    Q=cores()
    B=clean()
    blocks=[]
    for L,T in B:
        order=[2,3,0,1,5,4,6,7] if len(L)>1 else [0]
        start,nodes=compile_dd(T,order,2)
        assert start==(0,0,len(nodes)-1)
        blocks.append([[L[i],l,r,list(bits(m))] for i,l,r,d,m in nodes[1:]])
    doc=dict(reference=hex(sum(1<<j for j in x if x[j])),requests=J,blocks=blocks,
             conflicts=[[sorted(D),list(P)] for D,P in Q])
    raw=json.dumps(doc,separators=(',',':'))+'\n'
    print('bytes',len(raw),sha256(raw.encode()).hexdigest())
    print('flips',sum(len(t[-1]) for B in blocks for t in B))
    print('requests',J)
    print('C',len(C),digest(C),digest([p.mapping,C,J]))
    print(raw,end='')
if __name__=='__main__':pack()
