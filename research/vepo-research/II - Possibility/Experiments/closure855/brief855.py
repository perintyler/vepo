from closure855 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r['global_bound'],r.get('bound'),r.get('unknown'),*[ (r[t]['peak'],r[t]['risk'],len(r[t]['steps'] or [])) for t in ['direct','before','after'] if t in r],r.get('direct',{}).get('arities'))
