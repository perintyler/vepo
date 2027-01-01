from itertools import combinations, combinations_with_replacement, product
from collections import Counter
from fixtures import World, Oracle, distinguish, replay, Kind


def main():
    oracle=Oracle(940)
    stats=Counter()
    I=[1,2]
    # Authentic graph table directly in query-ancestor edges.
    kinds=[Kind(i) for i in range(2)]+[Kind(i,1-i,k) for i in range(2) for k in range(4)
                                       if i==0 or k]
    cases=[[(t,1,0) for t in word] for n in range(2,5)
           for word in combinations_with_replacement(kinds,n)]
    cases.extend([([(Kind(0),1,0),(Kind(1),1,0)],(k,c))
                  for k in range(6) for c in (0,1)])
    worlds=[]
    try:
        for a,b,c in product(range(2),repeat=3):
            world=World({0:(),1:(0,)*a,2:(0,)*b+(1,)*c},{0:1,1:0,2:1})
            reports=[replay(world,I,(x,None) if isinstance(x,list) else x) for x in cases]
            stats['appends_replayed']+=len(cases)
            worlds.append((world,reports))
        for (a,r),(b,s) in combinations(worlds,2):
            diff=distinguish(oracle,a,b,I)
            if diff:
                assert replay(a,I,diff)!=replay(b,I,diff)
                stats['positive']+=1
            else:
                assert r==s
                stats['equivalent']+=1
            stats['bounded_comparisons']+=len(r)
            stats['bounded_discriminations']+=r!=s
        print(dict(stats),dict(oracle.work))
    finally:
        oracle.close()
if __name__=='__main__':
    main()
