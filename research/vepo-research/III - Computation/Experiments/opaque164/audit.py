import json,re,sys
from pathlib import Path
from collections import Counter
def audit(file):
    o=json.loads(Path(file).read_bytes())
    m=o['meta']
    stats=Counter()
    total=Counter()
    sched=[]
    ops={}
    for i,(pin,base,body,conflicts) in enumerate(o['saved']):
        assert m['pins'][i]==pin and not json.loads(conflicts) and json.loads(base)['git_oid']==m['bases'][i]
        for v in json.loads(body):
            x,y,_=v['path'].split('/')
            w=3*(ord(x)-97)+ord(y)-97
            ops[i,w]=v['op']
    for t,c in enumerate(o['trace']):
        loss=set(c['loss'])
        A={i for i,k in enumerate(m['bases']) if loss.isdisjoint([k,m['tree'],m['layers'][1][0]]+[m['layers'][0][x//3] for x in m['edits'][i]])}
        L=len(A)
        f,g=[len(set(layer)&loss) for layer in m['layers']]
        blocked={(3,33),(3,36)}|({(0,9)} if t==8 else set())
        P=[v for v in blocked if v[0] in A]
        Z=A-{i for i,w in P}
        T=max(f+g+1,3*(4-L),f+2)
        cert=4 if not L else 4-L+(max(L,T) if m['blob'] in loss else len(P)+max(len(Z),T))
        total['opt']+=cert
        if t<13:total['firstOpt']+=cert
        for method in ('opaque','allrows'):
            z,=c['result'][method]['chunks']
            active=set()
            seen=False
            count=0
            for entry in z['tape']:
                i,w,e=entry['row'],entry['x'],entry['bridge']
                row=entry['reply']['report']['results'][0]
                assert row==c['observed'][w]['report']['results'][i]
                sched.append((t,method,i,w,e and e.get('reject')))
                if e:
                    assert i in active and seen
                    stats[method,e.get('reject','success')]+=1
                if entry['reply'].get('origin')=='anchored':
                    assert e and (i,w) not in blocked
                    op=ops[i,w]
                    assert op['kind']=='replace_anchor'
                    assert op['anchor_before']+op['target']+op['anchor_after']=='package p\nvar v8 int\n'
                    assert re.fullmatch('var q[0-9]+ int\nvar marker int\n',op['replacement'])
                    assert e['pin']==[m['pins'][i],row['files'][0]['path'],m['cas'][i][str(w)]]
                    continue
                count+=1
                if i in A:
                    active.add(i)
                    if 'error' not in row or 'CAS error' in row['error']:seen=True
            assert active==A and count==z['positions'] and count>=cert
            if t<13:total[method+'13']+=count
            total[method]+=count
            total[method+'exact']+=int(count==cert)
        print(t,cert,*(c['result'][method]['chunks'][0]['positions'] for method in ('queue','opaque','allrows')))
    print(stats,total)
    return sched
assert audit(sys.argv[1])==audit(sys.argv[2])
print('schedules match')
