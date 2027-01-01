from fractions import Fraction as Q
from pathlib import Path
from random import Random
import unittest
import offsets as o
import test_offsets

charged=0
def charge(n):
    global charged
    assert charged+n<=105000
    charged+=n
insert=o._insert
def audit(basis,row):
    charge(1)
    return insert(basis,row)
o._insert=audit
result=unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromModule(test_offsets).run(result)
assert result.testsRun==4 and result.wasSuccessful(),(result.errors,result.failures)
exec(Path("OFFSETS.md").read_text().split(chr(96)*3+"python")[1].split(chr(96)*3)[0],{})
assert charged<17000
print("unit+doc",charged,flush=True)

def rank(rows):
    if not rows:return 0
    mat=[list(map(Q,row)) for row in rows]
    done=0
    for j in reversed(range(len(rows[0]))):
        i=next((k for k in range(done,len(mat)) if mat[k][j]),None)
        if i is None:continue
        mat[done],mat[i]=mat[i],mat[done]
        for k in range(done+1,len(mat)):
            if mat[k][j]:
                f=mat[k][j]/mat[done][j]
                mat[k]=[x-f*y for x,y in zip(mat[k],mat[done])]
        done+=1
    return done

def score(jobs):
    groups=sorted(set(x.environment for x in jobs))
    return rank([x.row+tuple(int(x.environment==g) for g in groups)
                 for x in jobs])-len(groups)

rng=Random(77)
runs=cert=hits=0
for n in range(3,10):
    for case in range(12):
        jobs=[o.Job(str(i),str(rng.randrange(4)),tuple(rng.randrange(-1,2) for _ in range(4)))
              for i in range(n)]
        cached=[t for t in jobs if rng.randrange(4)==0]
        new=[t for t in jobs if t not in cached]
        charge(1<<len(new))
        prev=score(cached)
        opt=[0]*(len(new)+1)
        for mask in range(1<<len(new)):
            cur=[x for i,x in enumerate(new) if mask>>i&1]
            opt[len(cur)]=max(opt[len(cur)],score(cached+cur)-prev)
        numbers={x.name:sum(i*a for i,a in enumerate(x.row,1))+20*int(x.environment) for x in jobs}
        for k,p in enumerate(opt):
            out=o.choose(jobs,k,cached=[x.name for x in cached])
            r=len(out.contrasts)
            assert out.cached_rank==prev
            assert 4*r>=3*p and 36*(p-r)<=5*p+18
            assert r<=p<=out.upper<=k
            assert len(set(out.jobs))==len(out.jobs)<=k
            chosen=[x for x in new if x.name in out.jobs]
            assert len(chosen)==len(out.jobs) and score(cached+chosen)==prev+r
            # Use independent augmented rank for the actual returned contrasts.
            avail={x.name:x for x in cached+chosen}
            refs={}
            for x in cached:refs[x.environment]=x
            base=[tuple(a-b for a,b in zip(x.row,refs[x.environment].row)) for x in cached]
            for c in out.contrasts:
                u,v=avail[c.job],avail[c.reference]
                assert u.environment==v.environment
                assert c.row==tuple(a-b for a,b in zip(u.row,v.row))
                assert c.value(numbers)==sum(i*a for i,a in enumerate(c.row,1))
            assert rank(base+[c.row for c in out.contrasts])==prev+r
            runs+=1
            cert+=out.upper==r
            hits+=p==r
print("cases",runs,"optimal",hits,"certified",cert,charged,flush=True)
g=12
sets=[(i,i+3,i+6) for i in range(0,3*g,9)]
sets+=[(i+1,i+4) for i in range(0,3*g,6)]
sets+=[(i,i+1,i+2) for i in range(0,3*g,3)]
out=o.choose(test_offsets.coverage(sets),4*g)
assert len(out.contrasts)==31 and out.upper>=36 and len(out.jobs)<=48
print("decoy",len(out.contrasts),out.upper,charged)
