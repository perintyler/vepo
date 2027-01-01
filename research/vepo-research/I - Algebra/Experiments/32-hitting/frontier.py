import json
from pathlib import Path
from solve import history,certify,receive,encode


def bound(g,tips,w,mandatory,preferred,stats):
    dp={(1<<tips[0],1<<tips[1]):(0,0,0)}
    for v,ps in g.items():
        bit=1<<v
        push=sum(1<<y for y in ps)
        new={}
        stats[0]+=len(dp)
        assert stats[0]<400000
        for (a,b),(cost,other,mask) in dp.items():
            l,r=bool(a&bit),bool(b&bit)
            if v==w and not(l and r):
                continue
            a,b=a&~bit,b&~bit
            if l==r and v not in mandatory:
                key=a,b
                new[key]=min(new.get(key,(999,)),(cost,other,mask))
            if l or r:
                key=a|(push if l else 0), b|(push if r else 0)
                new[key]=min(new.get(key,(999,)),(cost+1,other+(v not in preferred),mask|bit))
        dp=new
    cost,other,mask=dp[0,0]
    return {v:ps for v,ps in g.items() if mask>>v&1}


def test():
    g=history()
    stats=[0]
    for s in Path(__file__).with_name('git.jsonl').read_text().splitlines()[:2]:
        tips,_,k,lb,wire,cores,_=json.loads(s)
        tips=tuple(tips)
        known={}
        def read(x):
            known[x]=g[x]
            return g[x]
        expected=receive(bytes.fromhex(wire),tips,(1,1),read,budget=k)
        assert expected.heads==tips
        forced={c[0] for c in cores if len(c)==1}
        for v in forced:
            assert certify({x:ps for x,ps in g.items() if x!=v},tips,(1,1)) is None
        rows=bound(g,tips,expected.raw,forced,known,stats)
        got=certify(rows,tips,(1,1))
        print(tips,'earlier',k,lb,'forced',len(forced),'lb',len(rows),'valid',got==expected,
              'frame',encode(tips,rows).hex(),'misses',sum(not rows.keys()&set(c) for c in cores),'states',*stats)


if __name__=='__main__':
    test()
