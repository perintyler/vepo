from prune883 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(*(r.get(t,'-') for t in ('key','n','cap','sign','tag','nodes','memo','stage','unknown')),len(r.get('layers',[])),r.get('layers',[0])[-1],len(r.get('cuts',[])),r.get('ends'))
