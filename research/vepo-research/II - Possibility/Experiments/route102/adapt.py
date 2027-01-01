from pathlib import Path
import dictionary_proof as p
s=Path(p.__file__).read_text()
s=s.replace('def certify(d, ids, graph, masks, forms, special, stats):','def routes(d, ids, graph, masks, forms, special, stats):')
s=s.replace('    failures = set()', '''    failures = set()
    plans={}
    @cache
    def plan(e,spare,norm=False):
        if e & digit(104):spare &= ~offsets
        pivots={}
        for b in bits(e):
            x,y=forms[b]&spare,b
            while x:
                k=x&-x
                if k not in pivots:
                    pivots[k]=(x,y)
                    break
                u,v=pivots[k]
                x^=u
                y^=v
            else:raise AssertionError
        return norm,tuple((k,*pivots[k]) for k in reversed(sorted(pivots)))''')
s=s.replace('if full(e, spare):\n                continue','if full(e, spare):\n                if e:plans[i,k]=plan(e,spare)\n                continue')
s=s.replace('if full(norm, spare & ~digit(79)):', 'if full(norm, spare & ~digit(79)):\n                    plans[i,k]=plan(norm,spare&~digit(79),True)')
s=s.replace('            failures.add(i)','            plans[i,k]=None\n            failures.add(i)')
s=s.replace('    return lower, extra','    return lower, extra, plans, exceptions, plan')
Path(__file__).with_name('compiled.py').write_text(s)
