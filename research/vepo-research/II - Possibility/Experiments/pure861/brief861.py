from pure861 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r.get('unknown'),r.get('hidden'),r.get('size'),r.get('degree'),len(r.get('rest',[])),r.get('certificate'),r.get('volume'),r.get('bincount'))
