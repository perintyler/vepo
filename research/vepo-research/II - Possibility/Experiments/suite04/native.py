from subprocess import check_output
from trial import source
from suite import suite
a,b,c,d=list(source())
current='c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae'
head='576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a'
for case,path,ref,mask in [(b,'research/possibility/rank3702.txt',current,3702),
                           (c,'research/possibility/selected.txt',current,2902),
                           (d,'crates/vepo-direct/src/source.rs',head,4095)]:
    counts,front,_=suite(*case[1:])
    if case==d:
        assert not front and counts['P']==1
    else:
        assert front[-1][-1]==mask
    label,blocks,tests,_,_=case
    raw=b''.join(w for i,z,o in blocks for w in (o if mask>>i&1 else z))
    assert raw==check_output(['vepo','read',ref,path])
    start,end=tests[0][0],tests[-1][0]
    actual=check_output(['vepo','read',ref,path,'--lines',f'{start}:{end}'])
    assert actual==b''.join(w for r,w in tests)
    print(label,mask,start,end,len(actual))
