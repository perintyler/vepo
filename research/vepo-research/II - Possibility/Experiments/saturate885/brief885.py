from saturate885 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['n'],r['sign'],r['tag'],r['nodes'],r['memo'],r.get('stage','ok'),r.get('before'),r['layers'][-1],len(r.get('cuts',[])),r.get('ends'))
