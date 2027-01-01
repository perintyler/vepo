from functools import cache
from itertools import product
units=0
@cache
def branches(s):
    global units
    ask=set()
    for i in range(4):
        row=(i,i+2,i+3)
        if all(s[k] in (b,'.') for k,b in zip(row,'ABC')):
            ask.update(k for k in row if s[k]=='.')
    units+=3*len(ask)
    if units>145000:raise RuntimeError(units)
    return [(k,[s[:k]+c+s[k+1:] for c in 'ABC']) for k in sorted(ask)]
states=[''.join(x) for x in product('.ABC',repeat=3)]
p=dict.fromkeys(states,0)
for epoch in range(12):
    @cache
    def val(s):
        if not branches(s):return p[s[4:]],-1
        return min((1+max(val(t)[0] for t in outs),k) for k,outs in branches(s))
    q={s:val(s+'....')[0]-3 for s in states}
    print(epoch,units,val.cache_info(),min(q.values()),q['...'],max(q.values()),val('.......'))
    if p==q:
        print(q)
        break
    if (epoch+1)*units>=550000:break
    p=q
