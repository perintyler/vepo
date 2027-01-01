"""Check the predicted exact partition and why fresh-name domains matter."""
from historydag_cut_control import emit,answer,distances
from historycover_law_control import faces,images,ratio


def run(where,build=False):
    patterns=[[0,1],[0,1,1],[0,0,0,1],[1,2,0],[0,0,1,2],[1,2,0,1,2,2,2]]
    words=[[0,1],[0,0,1],[2,0,0,0],[0,1,2],[0,1,2,2]]
    checks=hits=0
    for w,(hi,lo,s,c,b,l) in zip(words,emit(where,[(v,v[0]) for v in words]),strict=True):
        # A fresh vertex named b+first is clear of both restricted tables.
        # Already present as an old endpoint in their graph realizations.
        label=b+w[0]
        assert label>=b and distances(hi,w[0])[label]==distances(lo,w[0])[label]==1
        for u in patterns:
            mismatch=pred=False
            for t in faces(u):
                for v in images(t,sorted(set(w))):
                    changed=answer(hi,v)!=answer(lo,v)
                    assert changed==ratio(v,w)
                    pred|=ratio(v,w)
                    mismatch|=changed
                    checks+=1
            assert pred==mismatch
            hits+=pred
    print(checks,"old score pairs and",hits,"detected shape and graph pairs out of 30")
