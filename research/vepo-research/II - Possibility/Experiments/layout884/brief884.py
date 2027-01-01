from layout884 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['sign'],r['tag'],r['nodes'],r['memo'],r.get('stage','ok'),r['types'].get('rm'),r['types'].get('build'),len(r.get('layers',[])),r.get('layers',[0])[-1],len(r.get('cuts',[])),r.get('ends'))
