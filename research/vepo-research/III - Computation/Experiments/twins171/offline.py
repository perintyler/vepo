from policy import control,ROWS
from collections import Counter
from grid import matching,union
log={m:Counter() for m in ['fixed','switch','split']}
hist=Counter()
example={}
oracle=0
for case in range(4096):
    diff={}
    active=[ROWS[i%6]<<(4*(i//6)) for i in range(12) if case>>i&1]
    bound=12+union(active).bit_count()-len(matching(active))
    oracle+=bound
    for mode,x in log.items():
        seen=set()
        classes=0
        score=0
        calls=0
        def send(j,L):
            global classes,score,calls
            assert len(set(L))==len(L)
            seen.update(L)
            score+=len(L)
            calls+=1
            live=[i for i in L if case>>i&1]
            for i in live:classes|=(ROWS[i%6]&(3 if j==0 else 12))<<(4*(i//6))
            return live
        assert sum(z['steps'] for z in log.values())+12<=500000
        control(mode,send,x)
        assert seen==set(range(12)) and classes==union(active)
        assert score>=bound and calls<=(12 if mode=='split' else 6)
        x.update(calls=calls,positions=score)
        x['worst']=max(x['worst'],score-bound)
        diff[mode]=score
    d=diff['fixed']-diff['switch']
    hist[d]+=1
    example.setdefault(d,(case%64,case//64))
print(log,oracle,hist,example)
assert log['fixed']['positions']==(12*64+84)*64
assert log['split']['positions']==(12*64+82)*64
assert log['fixed']['positions']-log['switch']['positions']==16
