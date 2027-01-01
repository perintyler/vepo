from interval862 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    a,b=r.get('left',{}),r.get('right',{})
    c=r.get('original',{})
    print(r['key'],r['tag'],r.get('unknown'),len(r.get('hidden',[])),len(r.get('guarded',[])),r.get('order') is not None,a.get('pairs',0)+b.get('pairs',0),a.get('coefficients',0)+b.get('coefficients',0),c.get('limbs'))
