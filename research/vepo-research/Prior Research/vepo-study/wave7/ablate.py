from decisions import *
def experiment():
    history=load(base/'decisions.json')
    output={}
    for c in modules:
        edges=[r['vs']for r in load(base/(c+'.json'))['pairs']if r['status']=='hit']
        results={}
        vertices=set(itertools.chain(*edges))
        for name,expr in [('mandatory','if signature in links:'),('links','if family != initial:')]:
            src=(base/'final/witness.py').read_text()
            assert src.count(expr)==1
            src=src.replace(expr,'if False:').replace('    def solve(family):','    def solve(family):\n        counts[0]+=1').replace('            hit = tuple(', '            counts[1]+=1\n            hit = tuple(')
            env=dict(counts=[0,0])
            exec(src,env)
            v,val=env['choose'](edges,dict.fromkeys(vertices,1),dict.fromkeys(vertices,F(1,2)),{})
            assert (v,str(val))==(history[c]['final']['action'],history[c]['final']['value'])
            results[name]=env['counts']
        output[c]=results
    return output
if __name__=='__main__':
    data=experiment();print(data);write(base/'ablation.json',data)
