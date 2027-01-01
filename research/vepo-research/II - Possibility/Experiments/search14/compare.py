from pathlib import Path
import sys,json,zlib
from acquire import pins
from line_edits import compile_family
from closure import Work, ranked
root=Path(__file__).resolve().parent.parent
sys.path.extend([str(root/'obligations11'),str(root/'closure13')])
from source import fetch,make,discover,direct
from network import certificates
from circuit import Circuit,Limit,solve
import random

def adversary(m):
    f=[(-1,2*i+2,2*i+3) for i in range(m)]
    g=[0]+[-1]*(2*m)
    w=Work()
    try:
        ans=ranked(g,f,on=1,work=w)
        assert ans==[(-m,1+sum(2<<(2*i) for i in range(m)))]
        assert w.subproblems==2**(m+1)-1
    except OverflowError as e:
        print('cap',m,e)
    print('negative',m,w)

def check(old,new,label,whole):
    family=compile_family(old,new,whole_files=whole)
    g,f=family.gains,family.clauses
    blocks,expected=make(old,new,whole)
    rules,stats=discover(blocks)
    assert g==expected and f==rules and blocks==family.blocks
    cert=certificates(f)
    w=Work()
    win=ranked(g,f,work=w)
    score,mask=win[0]
    assert sum(v for i,v in enumerate(g) if mask>>i&1)==score
    assert direct(old,new)(family.materialize(mask))
    print(label,'bits clauses ternaries cert',len(g),len(f),sum(len(c)==3 for c in f),
          None if cert is None else cert[1:],'gain',score,'work',w.subproblems,w.arc_visits)
    c=Circuit()
    try:
        (num,best,neg),_=solve(f,g,c)
        assert (best,-neg)==win[0]
        print('DPLL log2-floor nodes slots',num.bit_length()-1,len(c.nodes),c.work['restriction_slots'])
    except Limit as e: print('DPLL capped',e)
    fast=Work()
    record=dict(label=label,mask=hex(mask),n=len(g),score=score)
    try:
        winners=ranked(g,f,k=5,work=fast)
        assert winners[0]==win[0]
        print('top5',fast.tied,fast.subproblems,fast.arc_visits)
        record['winners']=[(s,hex(m)) for s,m in winners]
        if fast.tied and check.caps<2:
            slow=Work()
            try:
                assert winners==ranked(g,f,k=5,work=slow,reuse_ties=False)
                print('partition',slow.subproblems,slow.arc_visits)
            except OverflowError as e:
                check.caps+=1
                print('partition capped',e,slow.subproblems,slow.arc_visits)
    except OverflowError as e:
        print('top5 capped',e,fast.subproblems,fast.arc_visits)
    print('done',label,flush=True)
    return record
check.caps=0

if __name__=='__main__':
    for m in (1,4,8,12):
        adversary(m)
    for filename in sorted((root/'obligations11').glob('*.z')):
        d=json.loads(zlib.decompress(filename.read_bytes()))
        w=Work()
        assert ranked(d['gains'],d['cnf'],work=w)==[(d['opt'][1],-d['opt'][2])]
        print('training',filename.name,w.subproblems,w.arc_visits)
    idx=json.loads((Path(__file__).parent/'sources.json').read_bytes())
    out=[]
    for i in range(len(pins)-1):
        old,new=[fetch(idx,sys.argv[1],ref) for ref in (pins[i+1],pins[i])]
        for whole in (False,True):
            out.append(check(old,new,str(i)+('F' if whole else 'H'),whole))
    Path(sys.argv[2]).write_text(json.dumps(out,sort_keys=True,indent=1)+'\n')
