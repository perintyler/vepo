from produce import *
from itertools import combinations
from subprocess import run
def matrix(reach,free,own,idx,results):
    tasks=plan(reach,free)
    pairs={}
    for i in reach:
        for j in reach:
            if i==j: continue
            if i in free or j in free: both=(own[i]*own[j])>>len(reach)
            elif i in reach[j]: both=own[j]
            elif j in reach[i]: both=own[i]
            else: both=results[tasks[i,j]]<<len(free)
            pairs[i,j]=own[i]-both
            assert 0<=both<=min(own[i],own[j])
            assert (not pairs[i,j])==(j in reach[i])
    return pairs

def readjobs(jobs,idx,answer):
    assert len(answer)==len(jobs)
    results={}
    for pair,line in zip(jobs,answer):
        a,b,value=map(int,line.split())
        assert (a,b)==tuple(idx[i] for i in pair)
        results[tuple(pair)]=value
    return results

if __name__=='__main__':
    folder=Path(sys.argv[2])
    n,r,e,seq=data()
    m,root,reach,free=setup(n,r,seq)
    counts,index,jobs=json.loads((folder/'meta').read_text())
    own,idx=dict(counts),dict(index)
    results=readjobs(jobs,idx,(folder/'answer').read_text().splitlines())
    pairs=matrix(reach,free,own,idx,results)
    raw=(folder/'input2').read_text().splitlines()
    counts2,idx2,_=json.loads((folder/'meta2').read_text())
    assert counts2==counts
    idx=dict(idx2)
    act=sorted(reach.keys()-free)
    complete=list(combinations(act,2))
    assert all(i in idx for i in act)
    header=raw[:int(raw[0].split()[1])-1]
    requests=[f'{idx[i]} {idx[j]}' for i,j in complete]
    test=run([folder/'matrix'],input='\n'.join(header+requests)+'\n',text=True,check=True,capture_output=True)
    rival=readjobs(complete,idx,test.stdout.splitlines())
    assert all(own[i]-pairs[i,j]==v<<len(free) for (i,j),v in rival.items())
    print('full',len(rival),test.stderr.strip())
    total=1<<n
    print('insertions',len(pairs),'redundant',sum(v==0 for v in pairs.values()),'distinct',len(set(pairs.values())))
    print('max',max((v,i,j,v/total) for (i,j),v in pairs.items()))
    print('min-positive',min((v,i,j,v/total) for (i,j),v in pairs.items() if v))
    unrelated={p:w for p,w in pairs.items() if p[::-1] in pairs and pairs[p[::-1]] and w}
    print('incomparable',len(unrelated),'exact quarter',sum(4*v==total for v in unrelated.values()))
    print('incomparable max',max((v,i,j,v/total) for (i,j),v in unrelated.items()))
    print('incomparable min',min((v,i,j,v/total) for (i,j),v in unrelated.items()))
    independent=[(own[i]*(total-own[j])-v*total,i,j) for (i,j),v in unrelated.items()]
    print('independence exact',sum(d==0 for d,i,j in independent),'deviation',max(independent),max(independent)[0]/total**2)
    assert min(independent)[0]>=0
    print('individual',[(x,y,pairs[-x,y]) for x,y in e])
    (folder/'pairs.csv').write_text('i,j,changed,total,selected_i,selected_j\n'+''.join(
        f'{i},{j},{v},{total},{own[i]},{own[j]}\n' for (i,j),v in sorted(pairs.items())))
