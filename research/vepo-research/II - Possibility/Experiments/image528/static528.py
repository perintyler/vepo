from sub528 import *
from ordinal_rules import simplify
def partition(O,F,w):
    def visit(path):
        fixed,R=simplify(F,path,w)
        if path in TREE:
            v=TREE[path]
            if v in set(map(abs,fixed)):
                yield from visit(path+((v if v in fixed else -v),))
            else:
                for g in [v,-v]:yield from visit(path+(g,))
        else:
            S=O-set(map(abs,fixed))
            order,width=min_fill(graph(S,R),w)
            yield path,S,R,order,max(width)
    yield from visit(())
def main():
    O,H,R,A,M=encode(*data(),True)
    w=Work()
    F,_=forget2(H,R,w)
    total=0
    try:
        for path,S,r,order,width in partition(O,F,w):
            z=compile_index(S,r,order,w)[0]
            print(path,len(S),width,z.bit_length())
            total+=z
    finally:print(dict(w))
    print(total,total.bit_length())
if __name__=='__main__':main()
