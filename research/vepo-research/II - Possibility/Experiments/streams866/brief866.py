from streams866 import E,json
rows=list(map(json.loads,(E/'main.log').read_text().splitlines()))
for r in rows:
    print(r['key'],r['steps'],r['silent'],r['peak'],r['writes'],r['raw'],r['once'],r['raw']/r['once'],r['layouts'])
print(*(sum(r[t] for r in rows) for t in ['steps','silent','writes','raw','once','layouts','files']))
