from transfer870 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    z=r.get('result',{})
    a=z.get('audit',{})
    w=a.get('work',{})
    print(r['tag'],r['key'],r['end'],len(r.get('V',[])),r['stage'],z.get('status'),z.get('distance'),z.get('peak'),z.get('volume'),a.get('boundaries'),w.get('logical'),w.get('source_bytes'),r.get('error',''))
