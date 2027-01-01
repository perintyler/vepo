from unique868 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(*(r.get(t) for t in ('key','tag','V','left','right','neither','bound','unique','remaining','labels','observed','necessary')),len(r['dormant']))
