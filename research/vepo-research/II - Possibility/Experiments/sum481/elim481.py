from sat480 import *

def shrink(s,r,L):
    for b in bits(s):
        L.charge('compare',len(r)//2)
        if all(r[x]==r[x|b] for x in subsets(s^b)):
            s^=b
            r={x:r[x] for x in subsets(s)}
    return s,r

def eliminate(F,add,maximum,L):
    F=[shrink(s,r,L) for s,r in F]
    merge=lambda X:reduce(add,X)
    while pool:=reduce(or_,(s for s,r in F),0):
        L.charge("order",len(F)*pool.bit_count())
        def bag(b):return reduce(or_,(s for s,r in F if s&b),0)
        b=min(bits(pool),key=lambda x:bag(x).bit_count())
        u=bag(b)
        L['width']=max(L['width'],u.bit_count())
        H=[(s,r) for s,r in F if s&b]
        F=[(s,r) for s,r in F if not s&b]
        L.charge("rows",1<<u.bit_count(),400000)
        L.charge("terms",len(H)<<u.bit_count())
        def at(x):return merge(r[x&s] for s,r in H)
        out={x:maximum(at(x),at(x|b)) for x in subsets(u^b)}
        F.append(shrink(u^b,out,L))
    return merge(r[0] for s,r in F)

def compile_gates(D,B,L):
    var={}
    hard=[]
    memo={}
    def gate(op,args):
        a=set(args)
        if op=='and':a.discard(0)
        if not a or op=='or' and 0 in a:return 0 # true, every input disjunction nonempty
        if len(a)==1:return next(iter(a))
        key=op,tuple(sorted(a))
        if key not in memo:
            L.charge("gate",1,150000)
            memo[key]=len(memo)+1
        return memo[key]
    def conj(*args):return gate('and',args)
    def maximum(a,b):return tuple(map(conj,a,b))
    def add(a,b):
        L.charge("products",(B+1)*(B+2)//2)
        return tuple(gate('or',(conj(a[j],b[i-j]) for j in range(i+1))) for i in range(B+1))
    F=[]
    for n,(s,W,R) in D.items():
        for i in range(len(W)):var[n,i]=-len(var)-1
        def atoms(z):return tuple(var[n,k.bit_length()-1] for k in bits(z))
        req=[]
        for z in sorted({r[B] for r in R.values()},key=lambda m:(m.bit_count(),m)):
            L.charge('subset',len(req))
            if not any(q&z==q for q in req):
                req.append(z)
                hard.append(atoms(z))
        codes={}
        def value(z):
            if z not in codes:
                L.charge('subset',len(req))
                codes[z]=0 if any(q&z==q for q in req) else gate('or',atoms(z))
            return codes[z]
        F.append((s,{x:tuple(map(value,r)) for x,r in R.items()}))
    result=eliminate(F,add,maximum,L)
    if result[B]:hard.append((result[B],))
    return var,hard,memo,result

def encode(D,B,L):
    var,hard,memo,result=compile_gates(D,B,L)
    live={v for row in hard for v in row if v>0}
    for (op,a),v in reversed(memo.items()):
        if v not in live:continue
        live.update(i for i in a if i>0)
        if op=='or':hard.append((0,v,*a))
        else:hard.extend((0,v,j) for j in a)
    def name(x):return 'a'+str(-x) if x<0 else 'g'+str(x)
    text=['(declare-const '+name(x)+' Bool)' for x in [*var.values(),*sorted(live)]]
    for row in hard:
        q,i=('',0) if row[0] else ('(not '+name(row[1])+') ',2)
        text.append('(assert (or '+q+' '.join(map(name,row[i:]))+'))')
    for (n,i),v in var.items():
        text.append(f'(assert-soft (not {name(v)}) :weight {D[n][1][i]})')
    text+=['(check-sat)','(get-objectives)','(get-value ('+' '.join(map(name,var.values()))+'))','(get-info :all-statistics)']
    L.charge('soft',len(var))
    L.charge('live',len(live))
    L.charge('hard',len(hard),1000000)
    src='\n'.join(text)+'\n'
    L.charge('bytes',len(src))
    return src,{k:name(v) for k,v in var.items()}
