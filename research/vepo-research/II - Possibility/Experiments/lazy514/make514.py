from dirty513 import *
from spelling_layout import START,optimize
from file_index import compile_index,emit
from hashlib import sha256
from pathlib import Path

def translate(P,scope):
    keys=sorted(P)
    terms={}
    for m in sorted(set().union(*P.values())):
        if m&~scope:continue
        c=[P[j].get(m,0) for j in keys]
        h=Counter(c)
        ref=min(h,key=lambda a:(-h[a],abs(a),a))
        delta={i:v-ref for i,v in enumerate(c) if v!=ref}
        assert all(delta.get(i,0)+ref==x for i,x in enumerate(c))
        if delta:terms[m]=delta
    for i in range(len(P)):
        assert sum(abs(row.get(i,0)) for row in terms.values())<1<<31
    return terms

def generate(count,T,M,menus,a,w):
    arrays={k:v for k,v in a.items() if k not in
        'orientation fan degree owner change updates product initcost'.split()}
    for name in 'cache_id input_off input_bit term_off mask end_at dest coeff'.split():arrays[name]=[]
    dirty=[0]*count
    k=0
    for n in range(max(T)+1):
        arrays['cache_id'].append(k)
        if n not in T or len(menus[n])==1:continue
        m=M[n]
        P={j:polynomial([(a,{x^a:y for x,y in row.items()}) for a,row in m.roots[j]],w) for j in menus[n]}
        _,hits=masks(P,m.optional,guard(T[n],m),w)
        support=sum(hits)
        assert support.bit_count()<=32 and k<64 and sorted(P)==menus[n] and len(P)<=128
        arrays['input_off'].append(len(arrays['input_bit']))
        for b in bits(support):
            i=b.bit_length()-1
            dirty[i]|=1<<k
            arrays['input_bit'].append(i)
        arrays['term_off'].append(len(arrays['mask']))
        for q,row in translate(P,support).items():
            compact=sum(1<<j for j,b in enumerate(bits(support)) if q&b)
            arrays['mask'].append(compact)
            arrays['end_at'].append(len(arrays['coeff']))
            for j,c in row.items():
                arrays['dest'].append(j)
                arrays['coeff'].append(2*abs(c)+int(c<0))
        k+=1
    arrays['end_at'].append(len(arrays['coeff']))
    arrays['input_off'].append(len(arrays['input_bit']))
    arrays['term_off'].append(len(arrays['mask']))
    arrays['dirty_lo']=[x&0xffffffff for x in dirty]
    arrays['dirty_hi']=[x>>32 for x in dirty]
    lim=max((t.optional|t.fixed).bit_count() for t in T.values())
    orig=Path('research/possibility/file_index.h').read_text()
    body=orig[orig.index('static int holds'):orig.index('static unsigned best')]
    body+=orig[orig.index('int selected'):orig.index('uint32_t weighted')]
    body+=orig[orig.index('int measured'):]
    body=body.replace('s->flags[u >> 1]','bit_at(s, u >> 1)').replace('s->flags[flag[t]]','bit_at(s, flag[t])')
    body=body.replace('const State *s','State *s')
    code=f'#define FILE_COUNT {count}\n#define CACHE_COUNT {max(1,k)}\n#define FILE_KEY_LIMIT {lim}\n'
    src,size=emit(arrays,runtime=code+Path(__file__).with_name('lazy.h').read_text()+body)
    print('generated',size,k,len(arrays['input_bit']),len(arrays['mask']),len(arrays['coeff']),max(arrays['coeff'],default=0),dict(w))
    return src

def make():
    w=Work()
    paths,pairs,stable,T,M,menus=pinned(w)
    proof=optimize(M,menus,w,START)
    print('proof',dict(w))
    prior,size,a,_,_=compile_index(T,M,menus,len(paths),proof['origin'],Work())
    assert sha256(prior.encode()).hexdigest()=='50876baf6957fa773265033485ebf354280ee0371b32e8944d6408a1c57be728'
    src=generate(len(paths),T,M,menus,a,Work())
    print('hash',sha256(src.encode()).hexdigest())
    return src,prior,T,pairs,stable
if __name__=='__main__':make()
