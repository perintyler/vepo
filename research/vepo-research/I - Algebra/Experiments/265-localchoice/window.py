from pathlib import Path
import json
d=Path(__file__).parent
control=d.parent/'264-portfolio'
spec=json.loads((control/'workflow.json').read_text())
mode=json.loads((control/'program.json').read_text())['modes'][0]
jobs={(a,b):(w,f) for b,row in enumerate(spec['jobs']) for a,w,f in row}
for name,l,r in [('a',158,173),('b',239,281)]:
    table=[]
    ids={}
    for u,v in mode:
        if l<=u<v<=r:
            w,f=jobs[u,v]
            item=w if name=='a' else [ids.setdefault(x,len(ids)) for x in f]
            table.append([u,v,item])
    (d/(name+'.json')).write_text(json.dumps(table,separators=(',',':'))+'\n')
    print(name,len(table),len(ids))
