from budget395 import *
from isolate339 import xlit
from splice_proof import files
def search(R,L,H,h,g,covered,extra,small):
    J=h|{g}if small else set(L)
    with Solver()as s:
        rows=[f'(declare-const x{i} Bool)'for i in sorted(L)]+[f'(declare-const y{i} Bool)'for i in sorted(J)]
        for side in [0,1]:
            for c in R:
                if side and not J.intersection(map(abs,c)):continue
                rows.append('(assert '+either(xlit(i,J,side)for i in c)+')')
            forced=(set(h)|{-g} if side else {-i for i in h}|{g})|{-x for x in covered-{g}}|extra
            for x in sorted(forced):rows.append('(assert '+xlit(x,J,side)+')')
        for edge in H:
            if h!=edge:rows.append('(assert '+either(f'(= {xlit(i,J,0)} {xlit(i,J,1)})'for i in sorted(edge))+')')
        for i in sorted(J):
            rows.append(f'(declare-const d{i} Bool)')
            rows.append(f'(assert (= d{i} (xor x{i} y{i})))')
        s.add('\n'.join(rows));status=s.check()
        print("search",small,status,s.used)
        if status=='sat':return s.values(L,J)
def example():
    V,C,rep,R,L=data()
    H=targets();h=H[2];g=1418;w=Work()
    (cycle,G),=pools(R,h,w)
    assert min(G)>0 and g in G and (-1649,-1418,1654)in R
    for small in [True,False]:
        pair=search(R,L,H,h,g,G,{-1654},small)
        if pair:break
    if not pair:return
    a,b=pair
    assert valid(a,R)and valid(b,R)
    assert h<=b-a and G&a=={g}and not G&b and 1654 not in a|b
    assert [edge for edge in H if edge<=a^b]==[h]and files(h,L)>2
    x,y=[{i for i in rep if rep[i]in state}for state in (a,b)]
    assert valid(x,C) and valid(y,C)
    print("endpoints",*(hex(sum(1<<v for v in state))for state in (x,y)))
    print("delta",sorted(a^b))
    print("baseline",required(R,H,a,b,w),w)
    return sorted(L),R,H,Counter(rep.values()),a,b,G
if __name__=='__main__':example()
