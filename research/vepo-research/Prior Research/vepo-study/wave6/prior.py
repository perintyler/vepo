"""Treat earlier failed submissions as literal replacements without evaluating the code."""
from transfer import *
from unittest.mock import patch
def literal_requests(p):
    values={}
    for n in ast.parse(p.read_text()).body:
        if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant):
            values[n.targets[0].id]=n.value.value
        if isinstance(n,ast.Expr) and n.value.func.id=='edit':
            yield [values[a.id]if isinstance(a,ast.Name)else ast.literal_eval(a)for a in n.value.args]
def offline():
    out={}
    with patch.object(ce,'read',side_effect=lambda pin,p:data(p)),patch.object(ce,'_guards',return_value={p:'a'*64 for p in targets}):
        bundle=ce.packet(control,targets)
        for author in ('v5a0','v5a4','v5a7'):
            req=list(literal_requests(root/'wave5/repair'/(author+'.txt')))
            for p in sorted(set(q[0] for q in req)):
                edits=[v for v in req if v[0]==p]
                try:
                    row,=ce.prepare(bundle,edits)
                    assert row['content']==(root/'wave5/repair'/author/Path(p).name).read_text()
                    verdict='exact'
                except (ValueError,SyntaxError)as e:verdict=str(e)
                out[author+' '+p]=verdict
        assert all(a['content']==data(a['path'],True)for a in ce.prepare(bundle,requests()))
        for p,roots in targets.items():
            s=data(p)
            for a,b,t in ce.excerpts(s,roots,None):assert s[a:b]==t
    return out
if __name__=='__main__':
    result=offline();save('prior',result);print(result)
