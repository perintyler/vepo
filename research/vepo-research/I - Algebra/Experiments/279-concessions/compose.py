from pathlib import Path
p=Path(__file__).parent
s=(p/'screen.py').read_text().replace('from collections import Counter','from collections import Counter\nfrom deadlines import compile_caps')
s=s.replace('def expand(region,flags):\n    parents,m,w,_ = region.graph','''def expand(region,flags,old,root):
    """Copy just this accepted reverse language, identifying each handle with a vertex."""
    _,m,w,_ = region.graph
    live = {root}
    for k in range(root,1,-1):
        if k in live:
            live.update(c for e,c in old[k][1])''')
s=s.replace('vertex = {-1:-1}\n    for j,row in enumerate(parents):','vertex = {1:-1}\n    for j in sorted(live-{1}):')
s=s.replace('for i in row:\n            edge = i,j','for edge,i in old[j][1]:')
s=s[:s.index('    ps,m,w,tags = expand')]+'''    stats = Counter()
    available = dict(states=100000,terms=2000000,moves=250000)
'''+s[s.index('    def absorb'):]
s=s[:s.index('    empty,minima')]+'''    gap_terms,all_terms = [],[]
    for ix,(root,(b,h,_)) in enumerate(zip(heads,gaps+region.points)):
        if root<2:
            continue
        ps,m,w,tags = expand(region,flags,old,root)
        nodes,(r,),usage = compile_caps(ps,m,w,[(b,h)],limit=available['states'],
                                        terms=available['terms'],moves=available['moves'])
        for key,amount in zip(('states','moves','terms'),usage):
            stats[key] += amount
            available[key] -= amount
'''+''.join('    '+line+'\n' for line in s[s.index('    empty,minima'):s.index('    weak = absorb')].splitlines())+'''        if ix<len(gaps):
            gap_terms.extend(minima[r])
        all_terms.extend(minima[r])
    weak = absorb(gap_terms)
    strong = absorb(all_terms)
    return jobs,weak,strong,dict(stats,eligible=len(flags),screen=screen)


'''+s[s.index('def block'):]
(p/'concessions.py').write_text(s)
