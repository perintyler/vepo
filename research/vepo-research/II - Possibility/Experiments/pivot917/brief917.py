from pathlib import Path
import json
E=Path(__file__).parent
answer=None
for i in (1,2,0):
    r=json.load(open(E/f'real{i}.log'))
    print(i,r['freq'],r['early'],r['dual'].get('memo'),r['dual'].get('proof'),r.get('error'))
    print(r.get('left'),r.get('right'))
    if 'union' in r:
        if answer is not None:assert r['exact']==answer
        answer=r['exact']
if answer:
    print('cells',[(i,n) for i,n in enumerate(answer) if n])
    print('rates',[sum(n for m,n in enumerate(answer) if m>>i&1)/sum(answer) for i in range(6)])
    print('union',sum(answer[1:])/sum(answer))
    print('exclusive',[(i,j) for i in range(6) for j in range(i) if not any(n for m,n in enumerate(answer) if m>>i&1 and m>>j&1)])
