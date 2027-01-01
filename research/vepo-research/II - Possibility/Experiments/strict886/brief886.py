from strict886 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(*(r.get(t,'-') for t in ('key','peak','distance','stage','volume','target','raw')),len(r.get('steps',[])),r.get('packing',{}).get('attained'),r.get('forecast',{}).get('raw'),r.get('error',''))
