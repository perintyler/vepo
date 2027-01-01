"""Reconstruct submitted literal replacements without executing any submission code."""
import ast
from integrate import *
def recover(p):
    k=p.stem
    env={}
    images={f:(base/'base'/f).read_text()for f in paths(names[k][1])[::2]}
    tests={}
    errors=[]
    for node in ast.parse(p.read_text()).body:
        if isinstance(node,ast.Assign) and isinstance(node.value,ast.Constant):
            env[node.targets[0].id]=node.value.value
        if isinstance(node,ast.Expr):
            call=node.value
            vals=[env[x.id] if isinstance(x,ast.Name)else ast.literal_eval(x)for x in call.args]
            if call.func.id=='edit':
                name,a,b=vals
                f=name.removeprefix('scripts/')
                if images[f].count(a)!=1:
                    errors.append([f,a[:50]])
                    continue
                images[f]=images[f].replace(a,b,1)
            else:
                assert call.func.id=='test'
                tests['test_evidence_'+vals[0]+'.py']=vals[1]
    d=p.parent/k
    d.mkdir(exist_ok=True)
    for c in names[k][1]:
        f,t=paths(c)
        if any(v[0]==f for v in errors) or t not in tests:continue
        (d/f).write_text(images[f])
        (d/t).write_text(tests[t])
    return errors
if __name__=='__main__':
    print({p.stem:recover(p)for p in (base/'repair').glob('*.txt')})
