from audit351 import *
from line_edits import _HEAD,_USE,_lines
def impact(Q,G,V):
    def width(omit):
        graph={v:{y for y in G[v]if y!=omit}for v in Q if v!=omit}
        return max((len({V[i-1]for i in row})for row in components(graph,Work())),default=0)
    return sorted((width(x),x)for x in Q|{0})
def trace(P,S,C,Q,w):
    heads=defaultdict(list);uses=defaultdict(set);hits=defaultdict(list)
    for p,row in zip(P,S):
        for g,b in row:
            for j,line in enumerate(_lines(b)):
                w.charge('trace',len(line))
                pos={m.start(1)for m in _HEAD.finditer(line)}
                for m in _USE.finditer(line):
                    if m.start(1)in pos:heads[m[1]].append((g,p,line,j))
                    else:uses[m[1],p,line].add((g,j))
    for (n,p,line),indices in uses.items():
        side=[]
        for s in (-1,1):
            sites=[(g,u,b,j)for g,u,b,j in heads.get(n,[])if s*g>=0]
            if len(sites)>1:break
            if any(g*s>=0 for g,k in indices):
                if not sites:break
                side.extend((u,b)for g,u,b,j in sites)
        else:
            choices=[(g,j)for g,u,b,j in heads[n]if (u,b)in side]
            if len({g for g,j in choices})!=1:continue
            h,d=choices[0]
            if h not in Q:continue
            for g,k in indices:
                if g in Q and g!=h:
                    hits[g,h].append((n.decode(),k,d))
    return hits
if __name__=='__main__':
    A,M,B=load(sys.argv[1])
    w=Work()
    P,V,S,C,Q=structure(A,B,w)
    edges={(-i,j)for i,j in C if False}if False else {(-c[0],c[1])for c in C if len(c)==2 and -c[0]in Q and c[1]in Q}
    G={i:{b for a,b in edges if a==i}for i in Q}
    print("width",impact(Q,G,V))
    hits=trace(P,S,C,Q,w)
    assert hits.keys()<=edges
    print("coverage",len(hits),len(edges),sorted(edges-hits.keys()))
    for (i,j),data in sorted(hits.items()):
        print(i,j,len(data),sorted(data)[:8])
    print(w)
