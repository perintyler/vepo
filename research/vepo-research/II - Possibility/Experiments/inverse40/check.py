from decoder import Decoder
from line_edits import compile_family
from itertools import product
import sys,json,random
from pathlib import Path
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'obligations11'))
from source import fetch,pins
def trial(x,y):
    f=compile_family({'f':x},{'f':y})
    inv=Decoder(f)
    return f,inv
def direct():
    pairs=masks=0
    for alphabet,depth in [(2,7),(3,4)]:
        words=[b''.join(bytes((65+x,10)) for x in w) for k in range(depth+1) for w in product(range(alphabet),repeat=k)]
        for x,y in product(words,repeat=2):
            pairs+=1
            f,d=trial(x,y)
            if masks+d.count>1000000: raise OverflowError
            for i in range(d.count):
                b=f.materialize(i)
                assert d.decode(b)==d.read_promised(b)==i
                masks+=1
    print('tiny',pairs,masks)
    rng=random.Random(4001)
    for j in range(200):
        n=198+j%5
        choices=[b'a\n']*8+[b'b\n']*4+[b'c\n']*3+[b'd\n',b'x\n']
        x=[rng.choice(choices) for _ in range(n)]
        y=x.copy()
        for i in range(12):
            y[rng.randrange(n)]=rng.choice(choices+[str(i).encode()+b'\n'])
        f,d=trial(b''.join(x),b''.join(y))
        for m in [0,d.count-1,rng.randrange(d.count)]:
            b=f.materialize(m)
            assert d.decode(b)==d.read_promised(b)==m
    print('popular',200)
def real():
    refs=(base/'search14'/'pins.txt').read_text().splitlines()
    for name,i,j,folder,directory in [('02',pins[0],pins[2],'obligations11',sys.argv[1]),('15',refs[1],refs[5],'search14',sys.argv[2]),('30',refs[3],refs[0],'search14',sys.argv[2])]:
        index=json.loads((base/folder/'sources.json').read_bytes())
        a,b=(fetch(index,directory,p) for p in (i,j))
        f=compile_family(a,b)
        d=Decoder(f)
        choices=[c for _,r in d._paths.values() for c in r]
        scans=[c.probe+1 if c.probe is not None else min(len(c.old),len(c.new)) for c in choices]
        n=len(choices)
        print(name,n,len(d._paths),d.probes,'scan sum/max',sum(scans),max(scans))
        for x in (0,d.count-1,sum(1<<i for i in range(0,n,2)),sum(1<<i for i,v in enumerate(f.gains) if v>0)):
            out=f.materialize(x)
            assert d.decode(out)==d.read_promised(out)==x
        out[sorted(out)[0]]+=b'\0'
        try: d.decode(out)
        except ValueError: pass
        else: raise AssertionError
if __name__=='__main__':
    direct()
    real()
