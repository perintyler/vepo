from itertools import combinations,product
splits=visits=0

def generate(n,edges,k):
    rows=[[] for _ in range(n)]
    for j,e in enumerate(edges):
        for i in e: rows[i].extend(range(k*j,k*(j+1)))
    d=max(2,max(map(len,rows)))
    used=k*len(edges)
    return [r+list(range(used+i*d,used+i*d+d-len(r))) for i,r in enumerate(rows)],used

def classify(rows,used):
    global splits,visits
    # Candidate sets on success must have no more than one
    # repeated color pair. One of that pair can be isolated by
    # a singleton probe in its group, testing fully elsewhere.
    hues=[sum(1<<x for x in row if x<used) for row in rows]
    opts=[[0,mask]+[1<<x for x in row if x<used] for mask,row in zip(hues,rows)]
    ok=0
    for choice in product(*opts):
        splits+=1
        union=0
        extra=0
        for u in choice:
            visits+=1
            extra+=(union&u).bit_count()
            union|=u
        if extra<=1 and union==(1<<used)-1: ok+=1
    assert splits<=500000 and visits<=5000000
    return ok

def witness(rows,marked,peels=None):
    full=set(range(len(rows)))
    peels=peels or {}
    def outcome(i,j,active,single):
        if i not in active or single.get(i)==j: return -1
        return rows[i][j]
    buckets={}
    for i,r in enumerate(rows):
        for j in range(len(r)):
            result=outcome(i,j,full-marked,peels)
            buckets.setdefault(result,[]).append((i,j))
    for color,worlds in buckets.items():
        active=full if color==-1 else {worlds[0][0]}
        assert len({outcome(i,j,active,{}) for i,j in worlds})==len(worlds)

def candidates(n,edges):
    for i in range(1<<n):
        chosen={j for j in range(n) if i>>j&1}
        if all(len(set(e)&chosen)==1 for e in edges): yield chosen
edges=list(combinations(range(4),3))
for mask in range(16):
    e=[v for i,v in enumerate(edges) if mask>>i&1]
    rows,used=generate(4,e,4)
    ok=classify(rows,used)
    answers=list(candidates(4,e))
    assert bool(ok)==bool(answers)
    if answers: witness(rows,answers[0])
    print(mask,len(answers),ok)
rows,used=generate(4,edges,3)
assert classify(rows,used)>0
witness(rows,{0},{i:rows[i].index(9+i-1) for i in (1,2,3)})
print('splits',splits,'mask updates',visits)
for e,k in [(list(combinations(range(6),3)),1),([(0,1,2),(3,4,5)],10)]:
    rows,used=generate(6,e,k)
    assert used==20 and all(len(r)==10 for r in rows)
    solutions=list(candidates(6,e))
    if solutions: witness(rows,solutions[0])
    print('six',k,len(solutions))
