from image528 import *
from pathlib import Path
from ordinal_diagram import min_fill,compile_index
from source_ordinal import TREE
def data():
    V,C,roots,occ,arcs,w=json.loads(Path(__file__).with_name('domain.log').read_text())
    return V,C,set(roots),{int(i):P for i,P in occ.items()},arcs
def graph(V,C):
    G={i:set() for i in V}
    for row in C:
        S=set(map(abs,row))
        for i in S:G[i].update(S-{i})
    return G
def run(static):
    V,C,roots,occ,arcs=data()
    w=Work()
    O,H,R,active,rename=encode(V,C,roots,occ,arcs,static)
    print('before',static,len(V),len(C),len(occ),len(O),len(H),len(R),len(rename),len(set(active.values())))
    try:
        F,stack=forget(H,R,w)
        print('after',len(F),Counter(map(len,F)).most_common(10),max(map(len,F)))
        order,width=min_fill(graph(O,F),w)
        print('width',max(width),sorted(set(TREE.values())&O))
        z=compile_index(O,F,order,w)
        print('count',z[0])
    except OverflowError as e:print('abort',e)
    finally:print(dict(w))
if __name__=='__main__':
    run(True)
    run(False)
