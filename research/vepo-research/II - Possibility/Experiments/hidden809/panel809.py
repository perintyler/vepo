from hidden809 import *

def classify(vs,t,w):
    finite=[i for i,n in enumerate(t) if n<INF]
    if len({t[i] for i in finite})==1:return "hard"
    if len(vs)<=1:return "linear"
    w.charge("faces",len(t)*len(vs)**2)
    for i in range(len(vs)):
        for j in range(i):
            a,b=1<<i,1<<j
            for m in finite:
                if m&(a|b):continue
                if max(t[m|a],t[m|b],t[m|a|b])<INF:
                    if t[m]+t[m|a|b]!=t[m|a]+t[m|b]:return "curved"
    return "partial" if max(t)>=INF else "linear"

def test(key,args,r,pairs):
    w=Budget();out=dict(key=key,price=r['price'],pairs=pairs,d=r['d'],work=w)
    active=set(r['active'])
    try:
        obj=local(args,active,set(r['labels']),r['clauses'] if pairs else [],w)
        assert evaluate(obj,active)==r['d']
        offset,on,signs,res=obj
        types=Counter()
        for vs,t in res:types[classify(vs,t,w)+str(len(vs))]+=1
        out.update(offset=offset,on=sorted(on),signs=signs,terms=res,types=types,variables=len(set(map(abs,signs.values()))))
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    rows=[json.loads(l) for l in (E/'../transfer806/panel.log').read_text().splitlines()]
    for key,args in cases():
        for r in rows:
            if r['key']!=json.loads(json.dumps(key)):continue
            if (key in ['double','greedy'] and r['price'] in ['sign','path']) or (key==((16,0),7) and r['price']=='path'):
                for pairs in [False,True]:
                    gc.collect()
                    test(key,args,r,pairs)
