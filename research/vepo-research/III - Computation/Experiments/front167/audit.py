from pathlib import Path
import json,sys
from collections import Counter
from grid import gather
from opt import ROWS
def audit(file):
    o=json.loads(Path(file).read_bytes())
    allseq=[]
    hist=Counter()
    for t,c in enumerate(o):
        for m,z in c['result'].items():
            if t<64:
                hist[m,'excess']+=z['probes']-c['oracle']
                hist[m,'calls']+=z['calls']
                hist[m,'wire']+=z['wire']
            if m.startswith('p'):
                assert z['calls']<=int(m[1:])
                assert z['probes']-c['oracle']<=(1 if int(m[1:])>=4 else 2)
            allseq.append([(a['path'],a['idx']) for a in z['tape']])
    print(hist)
    for k in range(2,7):
        j=1 if k>=4 else 2
        v=json.loads(Path(__file__).with_name(f'policy-{j}-{k}.json').read_bytes())
        assert hist['p'+str(k),'calls']==v['cost'][1]
        assert hist['p'+str(k),'excess']==v['excess']
    return allseq
seq=audit(sys.argv[1])
assert seq==audit(sys.argv[2])
def replay():
    root=Path(__file__).parent.parent/'square166'
    old=json.loads((root/'payload1.json').read_bytes())
    lines=(root/'test1.txt').read_text().splitlines()
    bases,pins=zip(*(line.split()[1:] for line in lines[1:7]))
    paths=['left.go','right.go']
    inc=[{p:g&mask for p,mask in zip(paths,(3,12))} for g in ROWS]
    ids={inc[i][p]:old[0]['observed'][j]['report']['results'][i]['files'][0]['digest'] for i in range(6) for j,p in enumerate(paths)}
    orders=[[p] for p in paths]+[paths,paths[::-1]]
    count=0
    for t,c in enumerate(old):
        def ask(target,q):
            p,=q
            res=c['observed'][paths.index(p)]['report']['results']
            return dict(report=dict(tool='tree-sitter',results=[res[pins.index(i)] for i in target]),wire=0,parses=0)
        for mode in sorted(['p2','p3','p4','p5','p6','native','round']):
            v=gather(pins,bases,inc,ids,orders,ask,mode)
            assert [(a['path'],a['idx']) for a in v['tape']]==seq[count]
            assert v['reports']==[x['report'] for x in c['observed']]
            count+=1
    print('replayed',count)
replay()
