from free818 import *
if __name__=='__main__':
    rr=(E/'../face815/main.log').read_text().splitlines()
    pp=(E/'../powers817/main.log').read_text().splitlines()
    for (key,args),line,prev in zip(cases(),rr,pp,strict=True):
        gc.collect()
        r=json.loads(line)
        assert r['key']==json.loads(json.dumps(key))
        w=Budget()
        out=dict(key=key,work=w,power=json.loads(prev)['power'])
        try:
            z=Direct(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
            out.update(trial(z,w))
            assert out['M']==r['M']
            assert out['mass']==sum(n for d,(k,n) in r['by'].items() if int(d)-k==r['M'])
            del z
        except OverflowError as e:out['unknown']=str(e)
        print(json.dumps(out,sort_keys=True))
