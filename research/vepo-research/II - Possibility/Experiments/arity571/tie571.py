from arity571 import *
from budget_window import Window
from attached_rules import TRUE
p,(_,r)=build()
w=Window(r)
fixed=w.fixed|{TRUE:True}
S=dict(zip(p.a.atlas.paths,p.a.atlas.streams))
path=Path(__file__).with_name('main.log')
assert sha256(path.read_bytes()).hexdigest()=='1f536c9f9243d22851eb94a1263e2a4b5772ba6dd63caffed55f58fe96ed2985'
info,rules,alarms=json.loads(path.read_text().split('json ')[1])
M,L=manifest()
selected={path:b''.join(S[path][t][1] for t in bits(patterns[events[0][1]])) for path,patterns,events in M}
def status(j):
    a,b=p.chunks[j][2:4]
    return False if any(fixed.get(abs(t))!=(t>0) for t in (a,b) if abs(t) in fixed) else True if all(abs(t) in fixed for t in (a,b)) else None
forced=[]
for j,q,name,n,bare,J,K,count,other in alarms:
    if status(j) and all(status(k)==False for k in J):forced.append((j,name,any(status(k) for k in K)))
print('forced',len(forced),[z for z in forced if z[-1]])
for group,name in [([429,413,424],'run_single_check'),([725,732,744],'write_export_marker')]:
    path=p.chunks[group[0]][0]
    full,=read_inventory([selected[path]],Work())
    print(path,[item for item in full if item[1]==(name,)])
    for j in group:
        _,t,u,g,_,_=p.chunks[j]
        data=S[path][t][1]
        print('status',j,u,g,status(j))
        loc=data.index(name.encode()+b'(')
        print('source',data[max(0,loc-60):loc+180])
    for match in re.finditer(rb'\b'+name.encode()+rb'\b',selected[path]):
        print('use',match.start(),selected[path][match.start()-18:match.end()+22])
