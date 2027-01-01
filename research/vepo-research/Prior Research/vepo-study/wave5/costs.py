"""Aggregate disjoint counters. The newer coordinator window contains the older one."""
from collections import Counter,defaultdict
from pathlib import Path
import json,re
r=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def costs():
    u=read(r.parent/'wave4/usage.json')
    u.pop('coordinator')
    u.update(read(r/'usage.json'))
    totals=defaultdict(Counter)
    for k,row in u.items():
        c=row['usage']
        assert row.get('db_total',c['total_tokens'])==c['total_tokens']==c['input_tokens']+c['output_tokens']
        group='authors' if re.fullmatch('v[45]a[0-9]',k) else 'validators' if k in ('v4pq','v4br') else 'parent' if k=='coordinator' else 'review'
        for g in [group,'all']:
            totals[g].update(c)
            totals[g]['uncached_plus_output']+=c['total_tokens']-c['cached_input_tokens']
    return totals
if __name__=='__main__':print(json.dumps(costs(),indent=1))
