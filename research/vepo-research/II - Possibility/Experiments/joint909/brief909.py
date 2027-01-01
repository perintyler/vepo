from joint909 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r.get('error',''),r['joint'])
