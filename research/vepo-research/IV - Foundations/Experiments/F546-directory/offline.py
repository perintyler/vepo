from pathlib import Path
from fractions import Fraction as F
import re,json,hashlib
import chain_inspection as randomized
import reuse_waves as deterministic
D=Path(__file__).parent
refs=["4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d","d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df","cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671","e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3"]
names="forecast_plan panel_price stopped_price agreement_design moment_panel signed_probe pair_design grid_filters reuse_waves".split()
paths={(side,i):"research/foundations/"+("test_" if side=="A" else "")+p+".py"
       for side in "AB" for i,p in enumerate(names)}
def parse(data,ref):
    header,*lines=data.splitlines()
    m=re.fullmatch(r"# ([0-9]+)/([0-9]+) files \(delta=([a-f0-9]{64})\)",header)
    if not m or m[3]!=ref or int(m[1])!=int(m[2]) or len(lines)!=int(m[1]):
        raise ValueError("stale or truncated")
    found={s.removesuffix(" [Δ]") for s in lines}
    if len(found)!=len(lines) or not all(re.fullmatch(r"research/foundations/[A-Za-z0-9_.-]+",s) for s in found):
        raise ValueError("ambiguous listing")
    return found
units=9*33*512+20000
assert units<=200000
dirs=[]
point=(D.parent/"F538-stages"/"capture.json").read_bytes()
assert hashlib.sha256(point).hexdigest()=="6ea9df206f64bb19ea249e4a32284901305b351164d88724a39c5ac384c30911"
data=json.loads(point)
for i,r in enumerate(refs):
    raw=(D/f"R{i}.txt").read_text()
    found=parse(raw,r)
    dirs.append(found)
    for path in paths.values():
        assert (path in found)==data[f"oracle {r} {path}"][0]
    for bad in (raw.replace(r,refs[(i+1)%4]),raw.rsplit("\n",2)[0]):
        try:parse(bad,r)
        except ValueError:pass
        else:raise AssertionError()
print("directories",[len(d) for d in dirs])
down=tuple((2<<i)-1 for i in range(9))
plan=deterministic.plan(down,2)
menu=randomized.propose(9,tickets=32)
price=randomized.price(menu)
print(price)
for alg in ("direct","det","random"):
    bills=[]
    for t in range(32 if alg=="random" else 1):
        keys=set()
        total=0
        cold=0
        for a in range(3):
            for b in range(3):
                seen=set()
                def probe(batch):
                    bits=[]
                    for side,i in batch:
                        p=paths[side,i]
                        r=a if side=="A" else b
                        seen.update(((r,p),(r+1,p)))
                        bits.append((p in dirs[r])!=(p in dirs[r+1]))
                    return tuple(bits)
                if alg=="direct":
                    table=dict(zip(paths,probe(tuple(paths))))
                    flag=any(table["A",i] and table["B",j] for i in range(9) for j in range(i+1))
                else:
                    out=(deterministic.inspect(down,plan,probe,budget=plan.reads) if alg=="det"
                         else randomized.inspect(9,menu,t,probe,budget=price.hard_limit))
                    flag=out.witness is not None
                    assert len(seen)==2*out.reads
                assert flag==(a>=b)
                keys|=seen
                cold+=len({r for r,p in seen})
                total+=len(seen)//2
        bills.append((total,len(keys),cold,len({r for r,p in keys})))
    print(alg,[str(F(sum(vals),len(vals))) for vals in zip(*bills)])
    assert all(v[-1]==4 for v in bills)
print("units",units)
