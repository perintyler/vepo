from cube205 import *
def blocks(p):
    s=inverse(p)
    adj={b:p[b]|s[b]for b in p}
    @cache
    def split(M):
        b=max(bits(M),key=lambda j:(adj[j]&M).bit_count(),default=0)
        if b and adj[b]&M:return split(M&~(p[b]|b))+split(M&~(s[b]|b))
        return Counter({M:1})
    return split(sum(p))
def shape(p):
    s=inverse(p)
    counter=Counter()
    for M,n in blocks(p).items():
        bulk=sorted({(r&M,v)for v,T in enumerate((s,p))for r in T.values()if (r&M).bit_count()>=2})
        names=Counter(tuple(i for i,(r,v)in enumerate(bulk)if r&b)for b in bits(M))
        key=tuple((r.bit_count(),v)for r,v in bulk),tuple(sorted(names.items()))
        counter[key]+=n<<M.bit_count()
    print('shapes',len(counter))
    for k,v in counter.most_common(4):print(round(v/sum(counter.values()),5),k)
if __name__=='__main__':
    for t,p,_ in inputs():
        if t in ('021','402','513'):print(t);shape(p)
