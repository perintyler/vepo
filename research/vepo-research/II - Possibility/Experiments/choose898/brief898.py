from choose898 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    for tag in ('zero','size','old'):
        s=r.get(tag,{})
        print(r['key'],tag,s.get('error',''),[(q['stage'],q.get('lo'),q.get('hi'),q.get('packing',{}).get('attained'),q.get('forecast',{}).get('once')) for q in s.get('samples',[])])
