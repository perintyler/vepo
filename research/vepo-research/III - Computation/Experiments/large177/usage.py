import sys,json,gzip
from collections import Counter
from pathlib import Path
X=Path(__file__).parent
with gzip.open(X/f'payload{sys.argv[1]}.json.gz') as f:D=json.load(f)
for m in D[0]['result']:
    c=Counter()
    for tr in D[:64]:
        for req in tr['result'][m]['tape']:
            width=2 if isinstance(req['path'],list) else 1
            c['targets']+=len(req['idx'])
            for i,out in zip(req['idx'],req['answer']['report']['results'],strict=True):
                if (tr['active']>>i)&1:
                    assert len(out['files'])==width
                    c['live']+=1
                    c['files']+=width
                else:
                    assert out['status']=='unavailable'
                    c['unavailable']+=1
    print(m,c)

