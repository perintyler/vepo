from data156 import *
def check(folders):
    results={line.split()[0]:line.split(None,3)[1:] for line in (E/'fourth.log').read_text().splitlines() if not line.startswith('residual')}
    assert set(results)=={k for k,x in prev.items() if 'exact' not in x}
    val={}
    for t,m,f,g,held,a,b,weights in jobs(folders):
        name=t+'-'+m
        val[name]=weights
        if name not in results:continue
        peak,total,encoded=results[name]
        order=json.loads(encoded)
        steps=[0]
        x=0
        for i in order:
            x|=g.units[i]
            steps.append(sum(bool(u&x and v&~x) for u,v in zip(a,b,strict=True)))
        assert (max(steps),sum(steps))==(int(peak),int(total))
        g.realize(order,a,b,steps)
    print(json.dumps(val,sort_keys=True))
if __name__=='__main__':check(sys.argv[1:])
