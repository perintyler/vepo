from match import *
from design95 import reduced

def synth(checks,H,diff):
    essential=reduced(checks)
    rng=Random(9901)
    other=sorted({j for e,f in essential for j in bits(e&~M)},key=lambda j:(-sum(bool(j&e) for e,f in essential),j))
    order=list(bits(M))+other
    by={j:[(e,f) for e,f in essential if e&j] for j in order}
    w=Counter()
    for rep in range(256):
        rows={}
        used=0
        for j in order:
            used|=j
            for attempt in range(96):
                if j==bit(133):
                    rows[j]=rows[bit(104)]^rows[bit(121)]^((diff|rng.getrandbits(151))&H&S)
                else:rows[j]=rng.getrandbits(151)&H
                if w['pivots']>19000000:raise OverflowError
                if all(ok(e&used,f,rows,w) for e,f in by[j]):break
            else:break
        else:
            print('found',rep,w)
            return rows
    print('failed',w)
if __name__=='__main__':
    d,f,A,B,diff,H,checks,old=setup()
    rows=synth(checks,H,diff)
    if rows and validate(diff,H,checks,rows):
        cells=measure(d,f,A,B)
        length=4981996002116168838264600729642598400+2*cells
        print('exact',length)
        Path(sys.argv[1],'match.json').write_text(json.dumps([length,rows]))
