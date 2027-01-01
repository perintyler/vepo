from analyze import *

def from_edges(f,n):
    links={i:bit(i) for i in range(1,n+1)}
    for c in f:
        if len(c)==2: links[-c[0]]|=bit(c[1])
    work=0
    for k in sorted(support(f)):
        for i,m in links.items():
            if m&bit(k):
                links[i]|=links[k]
                work+=1
    return links,work

def extract(f,n):
    reach,work=from_edges(f,n)
    initial=residual(f,reach)
    extra=set()
    while True:
        new=set()
        for a,b,d in residual(f,reach):
            # To make a binary consequence, implication closure of one
            # antecedent must trigger a falsification of two literals.
            if b<0:
                if reach[-a]&bit(-b): new.add((a,d))
                if reach[-b]&bit(-a): new.add((b,d))
            else:
                if reach[b]&bit(d): new.add((a,d))
                if reach[d]&bit(b): new.add((a,b))
        if not new: break
        assert not new&extra
        extra|=new
        reach,w=from_edges(f+tuple(extra),n)
        work+=w
    return reach, len(initial),extra,work

if __name__=='__main__':
    for name,f,g,opt in inputs():
        reach,initial,extra,w=extract(f,len(g))
        imp,_=consequences(f,len(g))
        print(name,'initial',initial,'extra',sorted(extra),'reach updates',w,'unresolved',residual(f,reach),'equal',imp==reach)
