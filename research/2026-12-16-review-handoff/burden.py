"""Review reading-list diagnostic on previously archived metadata only."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
def load(subdir,name):
    return json.loads((here.parent/('2026-12-16-'+subdir)/name).read_text())
p=load('core-26126','plan.json')
g=load('auto-decomposition','main-inputs.json')
comments=load('core-26126','routing.json')
f={x['path']:x for x in p['paths']}
assert set(f)==set(g['files']) and p['base']==g['base'] and p['head']==g['head']
assert len(comments)==43 and all(c['path'] in f for c in comments)
assert len(f)==176 and sum(x['add'] for x in f.values())==10668 and sum(x['delete'] for x in f.values())==1053
def stats(group):
    return dict(paths=len(group),added=sum(f[k]['add'] for k in group),removed=sum(f[k]['delete'] for k in group),
                lines=sum(f[k]['add']+f[k]['delete'] for k in group),
                archived_thread_anchors=sum(c['path'] in group for c in comments))
tests={k for k in f if f[k]['test']}
other=set(f)-tests
old={k for k in other if f[k]['status']!='A'}
blocked=set(g['blocked'])
refs={(a,b) for a,_,b,_,side,_ in g['refs'] if side=='+' and a in other and b in other}
direct=old|{b for a,b in refs if a in old}
either=direct|{a for a,b in refs if b in old}
matching={t for source,t in g['matching'] if source in either}
groups={'all':set(f),'tests':tests,'non_test':other,'existing_non_test':old,'added_non_test':other-old,
        'existing_plus_direct_reference':direct,'existing_plus_either_direction':either,
        'remaining_non_test':other-either,'matching_tests_for_either':matching,'excluded_from_reference_analysis':blocked}
rows={k:stats(group) for k,group in groups.items()}
result=dict(base=p['base'],head=p['head'],rows=rows)
(here/'counts.json').write_text(json.dumps(result,indent=2)+'\n')
for k,row in rows.items(): print(k,row)
