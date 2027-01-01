#!/usr/bin/env python3
import importlib.util, json, sys
from pathlib import Path

# 8-bit source-choice encoding: producer and producer_alias are equivalent ways
# to activate the producer contribution. modern and legacy conflict structurally when both
# replace the same wire hunk. Such masks are represented as F for these APIs;
# the report separately labels their cause as structural conflict.
N=8
SCOPES=((0,1,6),(4,7),(0,2,3,4,5))
def verdict(x):
    m,l,p,pa,c,r,a,t=[(x>>i)&1 for i in range(8)]; p=p or pa
    if m and l: return 'F'
    vals=[]
    vals.append('F' if a and not m else 'P')
    vals.append('U' if c and t else 'P')
    vals.append('F' if m and p and c and not r else 'P')
    return max(vals,key={'P':0,'U':1,'F':2}.__getitem__)
def local_table(which, scope):
    vals=[]
    for j in range(1<<len(scope)):
        d={b:(j>>z)&1 for z,b in enumerate(scope)}
        if which==0: v='F' if d[6] and not d[0] else 'P'
        elif which==1: v='U' if d[4] and d[7] else 'P'
        else: v='F' if d[0] and (d[2] or d[3]) and d[4] and not d[5] else 'P'
        vals.append(v)
    return ''.join(vals)
def factors(k=1):
    out=[]
    for off in range(0,8*k,8):
        for ix,scope in enumerate(SCOPES):
            out.append((tuple(off+b for b in scope),local_table(ix,scope)))
        # Conflict is a local structural exclusion, surfaced as F because API verdicts have no conflict class.
        out.append(((off,off+1),''.join('F' if j==3 else 'P' for j in range(4))))
    return out
def load(folder,name):
    p=Path(folder)/(name+'.py'); s=importlib.util.spec_from_file_location('candidate_'+name,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.solve

def main(folder):
    mods={n:load(folder,n) for n in 'ABCD'}
    report={'fixture':'eight-axis-space-transfer-v1','modules':{},'structural_conflicts':{'encoding':'F','per_copy_masks':64,'wide_masks':'256^copies - 192^copies'}}
    # Exhaustive independent oracle on original 256 masks; include signed weights, tie cases, arbitrary scopes already tested in generated factors.
    w=[3,-2,5,0,4,-6,2,1]; origin=0b10110110
    rows=[(x,verdict(x)) for x in range(256)]
    passing=[x for x,v in rows if v=='P']
    expA=tuple(sum(v==q for _,v in rows) for q in 'PUF')
    expB=min(passing,key=lambda x:(-sum(w[i] for i in range(8) if x>>i&1),x))
    expC=min(passing,key=lambda x:((x^origin).bit_count(),-sum(w[i] for i in range(8) if x>>i&1),x))
    expD=tuple(sum(bool(x>>i&1) for x in passing) for i in range(8))
    args=(8,factors(),w,origin)
    expect={'A':expA,'B':expB,'C':expC,'D':expD}
    for name in 'ABCD':
        got=mods[name](*args)
        if got != expect[name]: raise AssertionError(f'{name}: expected {expect[name]!r}, got {got!r}')
        report['modules'][name]={'small':'pass','expected':expect[name]}
    # 16 independent copies: exact factorized count and marginals. Copies are separated;
    # local pass count and per-bit marginals multiply analytically without enumerating 2**128.
    k=16; total=0; local=[]
    for x,v in rows:
        if v=='P': local.append(x)
    pc=len(local); total=pc**k
    counts=tuple(sum(v==q for _,v in rows) for q in 'PUF')
    bigcounts=(counts[0]**k, (counts[0]+counts[1])**k-counts[0]**k, 256**k-(counts[0]+counts[1])**k)
    weights=[(i%7)-3 for i in range(8*k)]; org=sum(((origin>>i)&1)<<(8*j+i) for j in range(k) for i in range(8))
    # Optimize independently per copy. Low-order copy has smaller mask significance, so choosing local min-mask among local utility ties is globally correct.
    eb=[]; ec=[]
    for j in range(k):
        ww=weights[8*j:8*j+8]; oo=(org>>(8*j))&255
        eb.append(min(local,key=lambda x:(-sum(ww[i] for i in range(8) if x>>i&1),x)))
        ec.append(min(local,key=lambda x:((x^oo).bit_count(),-sum(ww[i] for i in range(8) if x>>i&1),x)))
    bigB=sum(x<<(8*j) for j,x in enumerate(eb)); bigC=sum(x<<(8*j) for j,x in enumerate(ec))
    bigD=tuple(sum(bool(x>>i&1) for x in local)*pc**(k-1) for j in range(k) for i in range(8))
    bigargs=(8*k,factors(k),weights,org)
    bigexp={'A':bigcounts,'B':bigB,'C':bigC,'D':bigD}
    for name in 'ABCD':
        got=mods[name](*bigargs)
        if got != bigexp[name]: raise AssertionError(f'wide {name}: expected {bigexp[name]!r}, got {got!r}')
        report['modules'][name]['wide']='pass'
    report['wide']={'copies':k,'n':8*k,'mask_count':str(256**k),'passing_count':str(total),'counts':list(map(str,bigcounts)),'marginal_formula':'local selected count * local passing count^(copies-1)','marginal_sample':list(map(str,bigD[:8])),'structural_conflict_masks':str(256**k-192**k)}
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: python3 transfer/check.py /path/to/folder-of-A.py-etc')
    main(sys.argv[1])
