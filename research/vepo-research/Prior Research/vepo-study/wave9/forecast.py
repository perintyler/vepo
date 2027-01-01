from replay import *
def experiment():
    data=candidates()
    names=['b','general','p','q','r']
    first=[data['v8'+x] for x in names]
    second=[data['v8x'+x] for x in names]
    def portfolio(rows,mask):
        take=[r for i,r in enumerate(rows) if mask>>i&1]
        return sum(c for c,h in take),len(set().union(*(h for c,h in take)))
    def choose(rows,budget):
        signals=[((i,),cost,0) for i,(cost,h)in enumerate(rows)]
        for hit in sorted(set().union(*(h for cost,h in rows))):
            signals.append((tuple(i for i,(cost,h) in enumerate(rows) if hit in h),0,1))
        point=plan(len(rows),signals,[],budget)[-1]
        assert (point[1],-point[0],-point[2])==max((v,-c,-m)for m in range(32)for c,v in [portfolio(rows,m)] if c<=budget)
        return point
    out={}
    for limit in [12000,16000,24000,32000]:
        c,v,m=choose(first,limit)
        actual,score=portfolio(second,m)
        out[str(limit)]=dict(selected=[x for i,x in enumerate(names)if m>>i&1],forecast=[c,v],actual=[actual,score],admitted=score if actual<=limit else 0,oracle=choose(second,limit))
    return out
if __name__=='__main__':
    f=experiment();save('forecast',f);print(f)
