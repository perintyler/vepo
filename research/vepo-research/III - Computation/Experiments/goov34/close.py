from lr2 import *
w=Counter()
def consume(s,tokens):
    for j,t in enumerate(tokens):
        while True:
            w['lookups']+=1
            assert w['lookups']<=20000
            a=actions[ts[s[-1]].get(t,0)]
            if not a:return None
            assert len(a)==1
            op,args=a[0]
            if op=='ACCEPT_INPUT':
                assert j+1==len(tokens) and t=='ts_builtin_sym_end'
                return 'accept'
            if op=='SHIFT':
                s=s+(int(args[0]),);break
            assert op=='REDUCE'
            k=int(args[1]);assert k<len(s)
            s=s[:len(s)-k]
            s=s+(ts[s[-1]][args[0]],)
    return s
pre=consume((1,),tokens([],[])[:6])
todo=[pre[-1]];opens={};tails={}
while todo:
    q=todo.pop()
    if q in tails:continue
    assert len(tails)<32
    tails[q]={consume((q,),['sym_int_literal'])[1:]}
    for bit,start in enumerate(['sym_int_literal','anon_sym_PLUS']):
        s=consume((q,),[start,'anon_sym_LPAREN'])
        opens[q,bit]=s[1:];todo.append(s[-1])
while True:
    n=sum(map(len,tails.values()));assert n<=64
    for (q,x),p in opens.items():
        for tail in sorted(tails[p[-1]]):
            for y,end in enumerate([['anon_sym_RPAREN'],['anon_sym_COMMA','anon_sym_RPAREN']]):
                out=consume((q,)+p+tail,end)
                if x*y:
                    assert out is None;w['conflict']+=1
                else:
                    assert out and out[0]==q;tails[q].add(out[1:]);w['safe']+=1
    if sum(map(len,tails.values()))==n:break
for q,v in tails.items():print(q,opens[q,0],opens[q,1],sorted(v))
for tail in tails[pre[-1]]:
    assert consume(pre+tail,tokens([],[])[-2:])=='accept'
print(len(tails),n,dict(w))
