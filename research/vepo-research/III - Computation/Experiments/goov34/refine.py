from lr2 import *
def blocks(a,b,opening):
    toks=tokens(a,b)
    out=[]
    for i,t in enumerate(toks):
        if i>=6 and t=='sym_identifier':
            out+=['sym_int_literal'] if opening=='0' else [t,'anon_sym_LPAREN','anon_sym_RPAREN']
        else:out.append(t)
    return out
for opening in ['0','f()']:
    w=Counter()
    for d in range(1,4):
        for i,(a,b) in enumerate(product(product((0,1),repeat=d),repeat=2)):
            if d==3 and i not in [0,7,10,15,19,22,26,41,56,63]:continue
            out=parse(blocks(a,b,opening),w,d==3 and i in [7,41])
            assert out==(not any(x and y for x,y in zip(a,b)))
            w['cases']+=1
    print('stats',opening,dict(w))
