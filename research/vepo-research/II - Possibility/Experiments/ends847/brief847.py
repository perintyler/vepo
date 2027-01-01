from main847 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    w=r['work']
    s=r.get('status',{})
    print(r['key'],r['tag'],r.get('unknown','ok'),w.get('gates'),w.get('cells'),w.get('pairs'),w.get('products'),len(r.get('joint',[])),(s.get('10',0)+s.get('01',0))/r.get('size',1))
