from ladder853 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r['d'],r.get('unknown'),r.get('ends'),r.get('opposite'),r.get('lower'),r.get('peak'),[len(r.get(t,[])) for t in ['before','after','direct']],r.get('sizes',[])[-6:])
