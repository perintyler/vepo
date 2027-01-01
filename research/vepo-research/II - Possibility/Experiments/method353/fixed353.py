from line_edits import _lines
from origins352 import *
from visit_route import MODULE
from direct_route import project
from attachment_check import records
from source_ordinal import quotient
from splice_proof import discover
def stage(A,B,P,V,S,C,j,w):
    h=len(V)+1
    g=1399
    U=[list(r)for r in S]
    path=V[g-1]
    i,=[i for i,(v,b)in enumerate(S[path])if v==g]
    raw=S[path][i][1]
    lines=_lines(raw)
    assert lines[1]==b'impl BaseMerkleCache {\n' and lines[-1]==b'}\n'
    assert lines[j-1].strip() in (b'}',b'')and lines[j-1].startswith((b'    }',b'\n'))
    left=b''.join(lines[:j]);body=b''.join(lines[j:-1]);end=lines[-1]
    assert left+body+end==raw and not list(MODULE.finditer(raw))
    assert _lines(left+end)==lines[:j]+lines[-1:]
    assert b'pub fn len('in left and b'fn compute_input_digest('in body
    U[path][i:i+1]=[(g,left),(h,body),(g,end)]
    R=set(relation(A,B,P,U,w))|{(-h,g)}
    tied=set()
    for row in R:
        r={((g if x>0 else -g)if abs(x)==h else x)for x in row}
        if not any(-x in r for x in r):tied.add(tuple(sorted(r)))
    assert tied==set(C)
    return V+[path],U,tuple(sorted(R))
def metrics(V,C,w):
    X=set(range(1,len(V)+1))
    rep,R=quotient(X,C,w)
    L=defaultdict(set)
    for i,v in enumerate(V,1):L[rep[i]].add(v)
    G={v:set()for v in L}
    for a,b in project(set(),set(L),R)[1]:
        G[a[0]].add(b[0])
    pairs=[(len(set().union(*(L[x]for x in row))),len(row))for row in components(G,w)]
    return max(map(len,L.values())),max(pairs),len(R),len(L)
if __name__=='__main__':
    A,M,B=load(sys.argv[1])
    w=Work();P,V,S,C,Q=structure(A,B,w)
    print('base',metrics(V,C,w))
    for j in (9,10,13,14):
        wk=Work()
        X,T,R=stage(A,B,P,V,S,C,j,wk)
        print('variant',j,metrics(X,R,wk),len(R),wk["obligations"],wk["prefix_keys"],wk["fragment_bytes"],flush=True)
    assert (-len(X),1399)in R and (1399,-len(X))not in R
    print("chain",1399,len(X))
