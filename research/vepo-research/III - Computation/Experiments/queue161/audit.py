from pathlib import Path
from collections import Counter
import json,sys
def audit(file):
    o=json.loads(Path(file).read_bytes())
    m=o['meta']
    cnt=Counter()
    costs=Counter()
    allseq=[]
    for t,c in enumerate(o['trace']):
        missing=set(c['loss'])
        A=[i for i,k in enumerate(m['bases']) if missing.isdisjoint([k,m['tree'],m['layers'][1][0]]+[m['layers'][0][x//3] for x in m['edits'][i]])]
        L=len(A)
        f,g=[len(set(a)&missing) for a in m['layers']]
        absent=m['blob'] in missing
        I=int(absent or L>=2 or (13-f)*(3-g)>4)
        T=max(f+g+I,3*(4-L),f+2)
        cert=4 if not L else 4-L+(max(L,T) if absent else 4*L+T)
        z={k:v['chunks'][0] for k,v in c['result'].items()}
        p={k:v['positions'] for k,v in z.items()}
        assert all(v>=cert for v in p.values()),(t,p,cert)
        assert z['chain']['tape']==z['queue']['tape']
        cnt.update(p)
        cnt.update(lower=cert,opt=int(p['queue']==cert),win=int(p['queue']<p['seek']),lose=int(p['queue']>p['seek']),jointlose=int(p['queue']>p['joint']))
        order=[]
        for e in z['queue']['tape']:
            if e['row'] not in order:order.append(e['row'])
        bits=[int(i in A) for i in order]
        good=sum(v and bits[j+1:]==sorted(bits[j+1:]) for j,v in enumerate(bits))
        assert p['queue']-cert<=L-good,(t,p,cert,order,A)
        assert z['queue'].get('retire',0)<=16
        assert z['queue'].get('visit',0)<=2*z['queue'].get('plan',0)+20
        allseq.append([(e['row'],e['x']) for e in z['queue']['tape']])
        for k,v in z.items():
            for f in ('index','sort','retire','visit','plan'):
                costs[k+' '+f]+=v.get(f,0)
    print(cnt,costs)
    return allseq
assert audit(sys.argv[1])==audit(sys.argv[2])
print('all schedules match')
