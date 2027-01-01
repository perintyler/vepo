from itertools import permutations
def dist(s):
    todo=[s]
    d={s:0}
    for w in todo:
        for i in range(4):
            v=w[:i]+w[i+1]+w[i]+w[i+2:]
            if v in safe and v not in d:d[v]=1+d[w];todo.append(v)
    return d
safe={''.join(w) for w in permutations('xytuv') if w.index('t')<w.index('u')<w.index('v') and not any('y' in w[:i] and 'x' not in w[:i] for i in range(w.index('u')+1,w.index('v')+1))}
d=dist('tuvyx')
for x in ['xytuv','ytxuv','xtyuv']:print(x,d[x])
assert d['xytuv']==7 and d['ytxuv']>5 and d['xtyuv']==6
