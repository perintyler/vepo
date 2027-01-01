from pins import *
def ledger():
    records=[]
    last=None
    names=set()
    for n in (2,3,4,5,6,7,8,9,10):
        raw=read('../meter/final-usage'if n==2 else '../wave'+str(n)+'/usage')
        total=net=coordinator=children=0
        for k,r in raw.items():
            if k=='parent-goal' or (n==4 and k=='coordinator'):continue
            u=r['usage']
            delta=u['total_tokens']-u['cached_input_tokens']
            total+=u['total_tokens'];net+=delta
            if k=='parent-study' or k.startswith('coordinator'):
                assert last is None or last==r['first']
                last=r['last'];coordinator=delta
            else:
                assert k not in names,k
                names.add(k);children+=1
        records.append(dict(wave=n,raw=total,net=net,coordinator=coordinator,children=children))
    return dict(through=last,waves=records,**{k:sum(r[k]for r in records) for k in ('raw','net','coordinator','children')})
if __name__=='__main__':
    result=ledger();save('ledger',result);print(result)
