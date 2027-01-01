from fractions import Fraction as F
from pathlib import Path
import json,sys
from provenance import Trial
from signed_probe import sample,score
from visibility import syntax
refs=["d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df","f02b56e4a97d600e5b633bf9dcc3a19f7404e4862af6f0fe57fb86761e24f1d1","761dd9d535bb4c84ed4773cb3170eee76c740dfa0cd25bfb00f97ff1df971727","cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671"]
names="triad_plan revision_layout forecast_plan panel_price stopped_price change_plan degree_factor full_triples".split()
paths=tuple("research/foundations/"+p+n+".py" for n in names for p in ("","test_"))
jobs=tuple(Trial(ref,path,(f"box-{i//32}-{(i%8)//4}",str(i)))
           for i,(ref,path) in enumerate((a,b) for a in refs for b in paths))
capture=Path(__file__).with_name("capture.json")
native=sys.argv[1:]==["--capture"]
if native:
    assert not capture.exists()
    data=[]
else:
    assert len(sys.argv)==1
    data=json.loads(capture.read_text())
seen=[]
def inspect(ref,batch):
    idx=len(seen)
    assert idx<6
    assert len(batch)==(2 if idx<2 else 16)
    if native:
        labels=syntax(ref,batch)
        data.append([ref,list(batch),labels])
    saved,keys,values=data[idx]
    assert (saved,keys)==(ref,list(batch))
    assert set(keys)==set(values) and all(type(v) is bool for v in values.values())
    seen.append((ref,batch))
    return values
def fail(*args):
    raise AssertionError("unexpected dispatch")
bad=list(jobs)
bad[4]=Trial(bad[4].delta,bad[4].path,bad[4].sources+("box-0-0",))
try:
    sample(tuple(bad),draw=fail,inspect=fail)
except ValueError as e:
    assert "four symbols" in str(e)
else:
    raise AssertionError("bad map accepted")
positions=(0,0,1,16,17)
tickets=iter(positions)
receipt=sample(jobs,draw=lambda n: next(tickets),inspect=inspect)
assert seen==[(ref,paths[:2]) for ref in refs[:2]]
assert receipt.selection==positions
table={ref:inspect(ref,paths) for ref in refs}
if native:
    with capture.open("x") as out:
        json.dump(data,out,sort_keys=True)
assert len(seen)==len(data)==6
labels={i:table[job.delta][job.path] for i,job in enumerate(jobs)}
assert not any(labels.values())
assert receipt.labels==tuple((i,labels[i]) for i in sorted(set(positions)))
short=tuple(dict.fromkeys(positions))
collapsed=score(2,short,dict(receipt.labels))
mean=sum(score(2,(i,j),{i:labels[i],j:labels[j]}) for i in labels for j in labels)/4096
print(receipt)
print("collapsed",collapsed,"mean",mean,"requests",len(data))
assert (receipt.score,collapsed,mean)==(F(-8,25),F(-8,15),F(9,10))
