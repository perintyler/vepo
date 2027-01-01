from lower531 import *
from image528 import encode
import inspect
def check():
    s=inspect.getsource(encode)
    env=vars(__import__('image528')).copy()
    exec(s.replace('    rename={}', '    return clauses,active'),env)
    V,C,r,occ,arcs=data()
    G,A=env['encode'](V,C,r,occ,arcs)
    assert (sorted(G),A)==source()[3:]
def reduce(F,path,w):
    fixed=set()
    todo=set(path)
    while True:
        if any(-i in todo|fixed for i in todo):return None
        fixed.update(todo)
        R=[]
        todo=set()
        w.charge('prop',len(F))
        for c in F:
            if fixed.intersection(c):continue
            r=tuple(i for i in c if -i not in fixed)
            if not r:return None
            if len(r)==1:todo.add(r[0])
            else:R.append(r)
        if not todo:return set(map(abs,fixed)),R
        F=R
def parts(O,F,w):
    def visit(path):
        res=reduce(F,path,w)
        if res is None:
            print('conflict',path)
            return
        fixed,R=res
        if path in TREE:
            v=TREE[path]
            for g in (v,-v):yield from visit(path+(g,))
        else:
            S=O-fixed
            order,width=min_fill(graph(S,R),w)
            yield path,S,R,order,max(width)
    yield from visit(())
def upper():
    S,F,O,G,A=source()
    signs=set(i for c in F for i in c)
    pure=[(A[i],i if -i not in signs else -i) for i in sorted(S) if A[i]!=T and not (i in signs and -i in signs)]
    print('pure',len(pure))
    return O,sorted(F+G+pure)
def solve(O,F):
    w=Work()
    total=0
    try:
        for path,S,r,order,width in parts(O,F,w):
            print('branch',path,len(S),width)
            z=compile_index(S,r,order,w)[0]
            print('bits',z.bit_length())
            total+=z
    except OverflowError as e:
        print('abort',e)
        return
    finally:print(dict(w))
    print(total,total.bit_length())
if __name__=='__main__':
    check()
    solve(*lower())
    solve(*upper())
