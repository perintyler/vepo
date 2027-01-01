"""Game on encoded histories, merging all compatible source pre-states."""
from functools import cache
from historycausal_branch_control import room,step,empty,product


def game(src,dst,f,n):
    letters=list(product([None]+sorted(set(f)),[False,True]))
    work=0

    @cache
    def win(left,belief,live):
        nonlocal work
        if not left:
            return True
        for k,h in letters:
            work+=1
            preimages=[None] if k is None else [x for x in range(len(f)) if f[x]==k]
            nxt=frozenset(t for x in preimages for t in step(src,belief,x,h))
            if not nxt:
                continue
            choices=step(dst,frozenset([live]),k,h)
            if not any(win(left-1,nxt,s) for s in choices):
                return False
        return True

    return win(n,empty,frozenset()),work


def run(where,build=False):
    caps=[(0,0,(0,0,0)),(1,1,(1,1,2)),(2,2,(0,1,2)),(3,3,(1,1,1))]
    total=work=0
    for src,dst,f,n in product(caps,caps,[(0,1,2),(0,1,0),(2,2,2),(2,1,0)],range(6)):
        got,c=game(src,dst,f,n)
        work+=c
        assert got==room(src,dst,f,n)
        total+=1
    assert work<1000000
    print(total,"games,",work,"state and letter checks")
