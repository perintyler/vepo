from pin import *
names=dict(A='compiler',B='pareto',C='ordering',D='explain')
edits=[('def frontier(graph, budget):','def frontier(graph, budget, *, permutation=None):'),('choice_mask = choice << bit','original = bit if permutation is None else permutation[bit]\n            choice_mask = choice << original')]
def sources():
    for c,k in read('results')['winners'].items():
        for prefix in ('','test_'):
            s=(base/'review'/k/(prefix+c+'.py')).read_text()
            if prefix:s=s.replace('from '+c+' import','from '+names[c]+' import')
            elif c=='B':
                for x,y in edits:
                    assert s.count(x)==1
                    s=s.replace(x,y)
            yield prefix+names[c]+'.py',s
if __name__=='__main__':
    for p,s in sources():(base/'final'/p).write_text(s)
