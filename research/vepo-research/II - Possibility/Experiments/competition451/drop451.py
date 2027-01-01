from select449 import *
from coupled432 import minpoly
def wins(i,j,diff,m,L):
    # strict superiority over earlier contestants.
    c=diff.pop(0,0)
    L.charge("support",len(diff))
    threshold=int(j<i)
    if c<threshold:return False
    if c+sum(y for y in diff.values() if y<0)>=threshold:return True
    if c+sum(diff.values())<threshold:return False
    L.charge("exact",1)
    return c+min(minpoly(m,diff,L))>=threshold
def eligible(F,m,witness,L):
    order=sorted(F,key=lambda j:(j not in witness,F[j].get(0,0),j))
    possible=set(F)
    for i in order:
        if i in witness:continue
        for j in order:
            if j==i or j not in possible:continue
            L.charge("tries",1)
            if wins(i,j,subtract(F[i],F[j]),m,L):
                possible.remove(i)
                break
    return sorted(possible)
def discover(t,L,r):
    witness=set()
    for d in [t.old,t.new]+[t.fixed|(r.getrandbits(t.optional.bit_length())&t.optional) for _ in range(128)]:
        if d:
            L.charge("samples",sum(map(len,t.roots)))
            witness.add(t.choose(d)[1])
    F=polynomials(t,L)
    return eligible(F,t.optional,witness,L),sorted(witness)
def size(t,P):
    b=[z for i in P for z in t.columns[i].values() if z&(t.optional|t.fixed)]
    return len(P),len(b),sum(1<<(v&t.optional).bit_count() for v in b)
def main():
    (a,_),(b,B)=acquire(sys.argv[1])
    W=Work()
    L=Work()
    stats=[]
    r=Random(451)
    try:
        for n in sorted(a.keys()|b.keys()):
            t=Dictionary(n,a[n],b[n],B[n],W)
            P,S=discover(t,L,r)
            stats.append((*size(t,range(n)),*size(t,P),*size(t,S)))
            if len(P)>1 or S!=P:print("roots",n,P,S,size(t,P),flush=True)
        print("all",list(map(sum,zip(*stats))))
    finally:print("last",n,dict(W),dict(L))
if __name__=="__main__":main()
