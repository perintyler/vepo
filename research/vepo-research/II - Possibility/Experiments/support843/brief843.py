from support843 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    t=r['trace']
    print(r['j'],r['tag'],r.get('unknown'),r['work']['proof'],r['work']['products'],sum(y[-1] for y in t if y[3]>=16*y[4]),max(y[3]/y[4] for y in t))
    for y in sorted(t,key=lambda y:-y[-1])[:7]:print(y)
