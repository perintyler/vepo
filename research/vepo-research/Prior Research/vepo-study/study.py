"""Use the four selected modules to re-analyze their own development."""
from pathlib import Path
import hashlib, json, itertools, runpy
root=Path(__file__).resolve().parent
def read(p):
 return json.loads((root/p).read_text())
trial=read('product/evidence.json')
functions={}
for key in trial['selected']['selection']:
 path=root/'width'/key[:2]/(key[-1]+'.py')
 assert hashlib.sha256(path.read_bytes()).hexdigest()==trial['inputs'][key]['sha256']
 functions.update(runpy.run_path(str(path)))
assert len(trial['oracle'])==trial['passed']==81
assert trial['selected']['bytes']==min(item['bytes'] for item in trial['oracle'])
assert trial['within_bound']==sum(item['bytes']<=trial['selected']['bytes'] for item in trial['oracle'])
graphs=read('graphs.json')
space=runpy.run_path(str(root/'choose/selector.py'))
fields=list(space['BASE'])
scopes=[tuple(fields.index(x) for x in scope) for scope in space['SCOPES'].values()]
widths={}
for order in itertools.permutations(range(len(fields))):
 width=max(map(len,functions['separator'](order,scopes)))
 widths[width]=widths.get(width,0)+1
assert sum(widths.values())==720 and min(widths)==3
results={}
for label,data in graphs.items():
 graph=data['width']['4']
 edges=graph['object_edges']
 members=graph['members']
 pairs=functions['blockers'](len(members),[tuple(members.index(x) for x in edge) for edge in edges.values()])
 costs=[data['costs'][t]['calls'] for t in members]
 assert len(pairs)==graph['pairs']==6
 results[label]=dict(pairs=pairs,eligible_at_100=functions['budget'](costs,100))
# Both consumption measures have known values. No conversion to money or time.
point=[(v['costs']['authors6']['calls'],v['costs']['authors6']['bytes']) for v in graphs.values()]
frontier=[list(graphs)[i] for i in functions['frontier'](point)]
print(json.dumps(dict(scope_order_widths=widths,author_graph=results,six_author_cost_frontier=frontier),indent=1))
