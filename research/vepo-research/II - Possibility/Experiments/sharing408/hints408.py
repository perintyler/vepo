from pools408 import *
from itertools import combinations

def hints(e,g,work):
    relevant=max(x for x,c,z in g)
    assert len(g)==1<<relevant.bit_count()
    keys=list(bits(relevant))
    def valid(q):
        h=defaultdict(list)
        for row in g:
            h[row[0]&q].append(row)
        return all(not gap(e,w,work) for w in h.values())
    for n in range(1,len(keys)+1):
        best=[sum(sub) for sub in combinations(keys,n) if valid(sum(sub))]
        if best:
            return [[v.bit_length()-1 for v in bits(x)] for x in best]
    assert False

if __name__=="__main__":
    names,pre=assemble(sys.argv[1])
    for g in paired(names,sys.argv[1])[:2]:
        work=Counter()
        for k,e in test(g):
            H=hints(e,g[k,e],work)
            print("hints",k,e,H,[[names[(j-1)//4] for j in a] for a in H])
        print("hint work",dict(work))
