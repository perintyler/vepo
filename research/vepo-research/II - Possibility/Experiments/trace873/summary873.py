from trace873 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(*(r.get(t) for t in ('key','stage','unknown','distance','peak','volume','target')),len(r.get('steps',[])),r['work'].get('previous',0))
