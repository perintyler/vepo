import json,sys
from pathlib import Path
def read(path):
    out=[]
    cases=json.loads(Path(path).read_text())['trace']
    caps={}
    for t,case in enumerate(cases):
        m=case['masks']
        outcomes=case['result']
        if t<6:print(t,m,{k:(v['positions'],v['calls']) for k,v in outcomes.items()})
        h={}
        for k,v in outcomes.items():
            assert v['reports']==[e['report'] for e in case['observed']]
            c=v['positions']
            h[k]=[(a['path'],a['rows']) for a in v['tape']]
            assert c==sum(len(rows) for j,rows in h[k])
            caps[k]=max(caps.get(k,0),c)
            if k=='adaptive':assert c<=18
        out.append((m,h))
    print(caps)
    return out
assert read(sys.argv[1])==read(sys.argv[2])
print('schedule identity')

