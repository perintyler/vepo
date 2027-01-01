from collections import Counter
def ok(x,u,v,w,z,t,s,*bits):
    return (not t or x==u==v) and (not s or x==w==z) and (not(u or w) or not any(bits))
def test(F,q,n):
    edges={i:[j for j in F if 0<(i^j).bit_count()<=2]for i in F}
    bad=set();work=0
    for i in F:
        done={i}
        for j in sorted(F,key=lambda j:(i^j).bit_count()):
            work+=len(edges[j]);assert work<=40000000
            if any(k in done and (i^k)&(j^k)==0 for k in edges[j]):done.add(j)
            if j not in done:bad.add(i^j)
    def check(k):return all(k&d for d in bad)
    def score(k):return sum(v*v for v in Counter(k&x for x in F).values())
    singles=[j for j in range(n)if check(1<<j)]
    assert check(q) and score(q)>max(score(1<<j)for j in singles)
    print('rival',len(F),singles,len(bad),work,score(1),score(q),len(F)**2)
test([i for i in range(1<<11)if ok(*[(i>>j)&1 for j in range(11)])],10,11)
test([sum(1<<'wxabcd yz'.replace(' ','').index(x)for x in e)for e in 'wa wb wc wd xa xy xz'.split()],192,8)
