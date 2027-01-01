from policies import *
def instrument(key):
    text=(base/key/'witness.py').read_text()
    code='\n'.join(line+('\n        counts[0] += 1' if line.startswith('    def solve(') else '')+('\n            counts[1] += 1' if line.strip().startswith(('_, hit_cost =','hit = tuple('))else '') for line in text.splitlines())
    env={'counts':[0,0]}
    exec(compile(code,key,'exec'),env)
    return env
def record(key,edges,chance=F(1,2)):
    env=instrument(key)
    vertices=set(itertools.chain(*edges))
    p={v:chance if v.startswith('code/')else 1-chance for v in vertices}
    action,cost=env['choose'](edges,dict.fromkeys(vertices,1),p,{})
    assert env['counts'][0] and env['counts'][1]
    return dict(action=action,value=str(cost),states=env['counts'][0],actions=env['counts'][1])
def run_all():
    out={}
    for c in modules:
        edges=[r['vs']for r in load(base/(c+'.json'))['pairs']if r['status']=='hit']
        values={}
        for k in ('final','two','one'):
            result=record(k,edges)
            print(c,k,result['states'],result['actions'],result['value'],flush=True)
            values[k]=result
        assert len({(v['action'],v['value'])for v in values.values()})==1
        out[c]=values
    return out
if __name__=='__main__':write(base/'decisions.json',run_all())
