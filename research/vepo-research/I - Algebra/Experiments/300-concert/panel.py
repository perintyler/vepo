from concert import Concert
from fixtures import fixtures
from oracle import examples,dag
from source import TIP,scripts,paths,target
from pathlib import Path
from pooled import project,join
import json
d=Path(__file__).parent
def put(name,data):
    row=json.dumps(data,sort_keys=True,separators=(',',':'))+'\n'
    file=d/(name+'.json')
    if file.exists():assert file.read_text()==row
    else:file.write_text(row)
    print(name,len(row))
inputs=[dag(scripts)]+examples()
put('programs',inputs)
put('empty',[])
bad=[[min(paths-target.keys()).hex(),[0o100644,'ff']]]
put('blocked',bad)
p=Concert(inputs)
catalog=p.catalog()
put('catalog',catalog)
other=Concert(inputs,catalog)
print(TIP,len(p.names),len(p.front),project(p.front))
alone={(a,b,e,f) for a,b,e,f in p.tables[0][1] if (max(a,b),e) in project(p.tables[0][1])}
for _,plans in p.tables[1:]:alone=join(alone,plans)
print('standalone',project(alone))
assert min(e for w,e in project(alone) if w<=514)>24
expected={k.hex():[v.mode,v.oid.hex()] for k,v in target.items()}
for g in fixtures():
    path,_,x=g[max(g)][0]
    if x:expected[path.hex()]=[x[0],x[1].hex()]
for name,budget,host in [('chosen',514,[]),('cheapest',None,[]),('conflict',514,bad)]:
    out=p.run(host,budget)
    assert out==other.run(host,budget)
    if not host:assert dict(out['tree'])==expected
    else:assert not out['accepted'] and 'write' not in out['work']
    if budget==514:assert out['choices'][0]==(502,262,18,18)
    put(name,out)
    print(out['point'],out['probes'],out['work'])
catalog[0][1].pop()
put('invalid',catalog)
