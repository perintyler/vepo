from panel841 import E,json
rows=list(map(json.loads,(E/'main.log').read_text().splitlines()))
for r in rows:
    print(r['j'],r['tag'],r.get('unknown'),r.get('score'),r.get('work',{}).get('neighbors'),r.get('proof',{}).get('nodes'))
for j in [0,1]:
    print(j,min(((r['score'],r['tag']) for r in rows if r['j']==j and 'score' in r),default=None))
