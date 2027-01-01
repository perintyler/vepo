from pathlib import Path
import json,ast
E=Path(__file__).parent
floors=json.loads((E.parent/"branch469"/"proof.json").read_bytes())
cert={}
for line in (E.parent/"budget466"/"repeat.log").read_text().splitlines():
    if not line.startswith("local "):continue
    n=line.split()[1]
    curve=ast.literal_eval(line[line.index("["):line.index("]")+1])
    start=0
    out=[]
    for (top,entries,proof),(left,cost,count,mask) in zip(reversed(floors[n]),curve,strict=True):
        assert start==left and entries==cost and count==mask.bit_count()
        out.append([top,mask,proof])
        start=top+1
    assert start==100
    cert[n]=out
assert set(cert)==set(floors)
print("{")
print(",\n".join("  "+json.dumps(n)+": "+json.dumps(row,separators=(',',':')) for n,row in cert.items()))
print("}")
