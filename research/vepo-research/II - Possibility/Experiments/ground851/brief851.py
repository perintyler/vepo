from cert851 import E,json
for mode in ['low','normal']:
    r=json.loads((E/(mode+'.log')).read_text())
    print(mode,r.get('unknown'),r.get('visible',{}).get('radius'),r['work']['memo'],r['work']['pairs'],r['work']['retain'])
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    for label in ['visible','physical']:
        if label in r:
            z=r[label]
            print(r['key'],label,z['radius'],z['gap'],z['novel'],[(s['paths'],s['edits'],s['bill'],s['caller_changes']) for s in z['checks']])
