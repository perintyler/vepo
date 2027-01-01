from integrity import *
from math import factorial,comb
def extensions(pred):
    seen=Counter()
    adj={j:v|sum(b for b,r in pred.items() if j&r) for j,v in pred.items()}
    @cache
    def rec(mask):
        seen['keys']+=1
        seen['visits']+=mask.bit_count()
        if seen['keys']>250000 or seen['visits']>40000000:raise OverflowError()
        if mask.bit_count()<2:return 1
        part=fringe=mask&-mask
        while fringe:
            j=fringe&-fringe
            fringe^=j
            add=adj[j]&mask&~part
            part|=add
            fringe|=add
        if part!=mask:
            return comb(mask.bit_count(),part.bit_count())*rec(part)*rec(mask^part)
        first=[j for j in bits(mask) if not pred[j]&mask]
        last=[j for j in bits(mask) if not (adj[j]^pred[j])&mask]
        return sum(rec(mask^j) for j in min(first,last,key=len))
    try:return rec(sum(pred)),dict(seen)
    except OverflowError:return 'cap',dict(seen)
    finally:rec.cache_clear()
def read():
    return json.loads((E/'integrity.json').read_bytes())
if __name__=='__main__':
    for tag,v in read().items():
        N,w=extensions(dict(v['pred']))
        m=len(v['groups'])
        print(tag,m,N,N/factorial(m) if type(N)==int else None,w,flush=True)
