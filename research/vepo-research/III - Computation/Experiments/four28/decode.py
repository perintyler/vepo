from pathlib import Path
import sys,hashlib
data=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(data).hexdigest()=='15344c32a55499d4a62a4ed658736e8852536d277792d773cd7edca80a17d604'
rows=data.decode('ascii').splitlines()
assert len(rows)==8
for mask,(line,length) in enumerate(zip(rows,[3323,3359,3326,3362,3337,3373,3340,3376])):
    assert line[:44]==line[-44:]=='P'*44 and 'P' not in line[44:-44]
    words={'W':('0','1'),'Z':('00','10'),'O':('10','11')}
    middle=[words[c] for c in line[44:-44]]
    a,b=(''.join(p[j] for p in middle) for j in (0,1))
    assert len(a)==len(b)==length-132
    fixed={i:x for i,(x,y) in enumerate(zip(a,b)) if x==y}
    assert len(fixed)==88 and min(fixed)>=44 and max(fixed)+44<len(a)
    matches=[]
    for d in range(1,45):
        common=[i for i in fixed if i+d in fixed]
        if not common:matches.append(d)
        else:assert len(common)==1 and fixed[common[0]]=='0' and fixed[common[0]+d]=='1'
    assert matches==sorted(d for j,d in enumerate([11,44,33]) if mask>>j&1)
    expected='W'*45+''.join('Z'+'W'*(d-1)+'O'+'W'*46 for d in range(1,45) if d not in matches)+('Z'+'W'*46)*(2*len(matches))
    assert line[44:-44]==expected
    pairs=[('0','00')]*44+middle+[('0','00')]*44
    head='package p\n//'
    base=head+''.join(p[int(i<44)] for i,p in enumerate(pairs))+'\n'
    assert len(base)==length+len(head)+1
    offsets=[len(head)]
    for i,p in enumerate(pairs):offsets.append(offsets[-1]+len(p[int(i<44)]))
    for s in range(45):
        ids=[1]*s+[0]*(44-s)+[i%2 for i in range(len(middle))]+[1]*(44-s)+[0]*s
        target=base[:offsets[0]]+''.join(p[j] for p,j in zip(pairs,ids))+base[offsets[-1]:]
        assert target==head+'0'*(44+s)+''.join(pair[j%2] for j,pair in enumerate(middle))+'0'*(88-s)+'\n'
        assert len(target)==len(base)
    print(mask,len(pairs),length,len(base),matches,hashlib.sha256(base.encode()).hexdigest())
