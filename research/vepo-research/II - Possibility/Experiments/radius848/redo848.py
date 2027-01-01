from main848 import E,json
for r in map(json.loads,(E/'safe.log').read_text().splitlines()):
    a=[]
    for k in ['visible','physical']:
        z=r.get(k,{})
        a.extend([z.get('radius',r.get(k+'Unknown')),z.get('delta'),len(z.get('front',[])),r[k+'Work'].get('pairs')])
    print(r['key'],r['tag'],*a)
