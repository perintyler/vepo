"""Read recorded usage only. Parent windows overlap and must never be added."""
import json
from collections import Counter
from pathlib import Path
from datetime import datetime
base=Path(__file__).resolve().parent
def read(p):
    return json.loads((base/p).read_bytes())
rows=read('final-usage.json')
children=[k for k in rows if not k.startswith('parent-')]
def cost(names):
    c=Counter()
    for k in names:
        u=rows[k]['usage']
        assert u['total_tokens']==u['input_tokens']+u['output_tokens']
        assert rows[k].get('db_total',u['total_tokens'])==u['total_tokens']
        c.update(u)
    return dict(threads=len(names),raw=c['total_tokens'],cached=c['cached_input_tokens'],
                uncached_input=c['input_tokens']-c['cached_input_tokens'],output=c['output_tokens'],
                noncached=c['total_tokens']-c['cached_input_tokens'])
info={m:cost([k for k in children if rows[k]['model']==m]) for m in sorted({rows[k]['model'] for k in children})}
info['study']=cost(children+['parent-study'])
info['coordinator']=cost(['parent-study'])
info['through']=rows['parent-study']['last']
info['study_window_seconds']=round((datetime.fromisoformat(info['through'])-datetime.fromisoformat(rows['parent-study']['first'])).total_seconds())
arms=[]
for d in ('','shared/'):
    teams=read(d+'summary.json')['teams']
    arms.append(teams)
    for t in teams.values():
        u=cost(t['members'])
        assert all(u[k]==v for k,v in t['usage'].items())
    a=cost([m for t in teams.values()for m in t['members']])
    a['scores']=sum(t['score']for t in teams.values())
    a['budgeted']=sum(t['inference_scores']['16000']for t in teams.values())
    a['author_tool_calls']=sum(map(len,read(d+'actions.json').values()))
    a['submitted_bytes']=sum(t['delivered_bytes']for t in teams.values())
    info['shared'if d else 'original']=a
assert all(b['weights'][w]<a['weights'][w] for k,a in arms[0].items() for b in [arms[1][k]]for w in a['weights'])
info['kernel_audit']=cost(['kernel_audit'])
u=read('kernel-event.json')
info['construction_and_audit_floor']=u['total_tokens']-u['cached_input_tokens']+info['kernel_audit']['noncached']
print(json.dumps(info,indent=2))
