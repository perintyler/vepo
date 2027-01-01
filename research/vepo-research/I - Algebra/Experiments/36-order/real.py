from pathlib import Path
from start import load
from row_hint import certify,encode
from proof_waves import Proposal,verify_batch,compile_waves


def test():
    g,plans,obs=load()
    forced={t:{next(iter(c)) for i,c in obs if i==t and len(c)==1} for t in plans}
    peak=max(forced,key=lambda t:len(forced[t]))
    # Only check singleton cases needed to witness the lower bounds.
    large=forced[peak]
    disjoint={t:s for t,s in forced.items() if s-large}
    other=set().union(*disjoint.values())
    for t,s in [(peak,large),*disjoint.items()]:
        for v in s:
            assert certify({x:ps for x,ps in g.items() if x!=v},t,(1,1)) is None
    print('mandatory',peak,len(large),'outside queries',len(disjoint),'mandatory union',len(other))
    assert len(large)==159 and len(other)>159

    queries=[(t,(1,1)) for t in plans]
    proposals=[Proposal(encode(t,{x:g[x] for x in p}),p) for t,(p,_) in plans.items()]
    issued=set()
    def read(v):
        assert v not in issued
        issued.add(v)
        return g[v]
    assert verify_batch(queries,proposals,read,capacity=158) is None
    assert not issued
    result=verify_batch(queries,proposals,read,capacity=159)
    assert result.answers==tuple(expected for _,expected in plans.values())
    assert len(issued)==result.fetches==308 and len(result.waves)==3
    print('read',result.fetches,'answers',len(result.answers))
    for w in result.waves:
        local=proposals[w.start:w.stop]
        before=set().union(*(p.rows for p in proposals[:w.start]))
        after=set().union(*(p.rows for p in proposals[w.stop:]))
        block=set().union(*(p.rows for p in local))
        assert len((before & after)|block)==w.peak<=159
        print(w,'queries',len(local),'new',len(block-before),'carry only',len((before&after)-block))
    prev=None
    for c in range(159,309):
        waves=compile_waves([p.rows for p in proposals],c)
        if len(waves)!=prev:
            print('capacity',c,'waves',len(waves))
            prev=len(waves)


if __name__=='__main__':
    test()
