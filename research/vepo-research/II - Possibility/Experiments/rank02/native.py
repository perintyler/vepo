from pathlib import Path
from subprocess import check_output
from trial import real
base='d6036f206787580a4b0f6d8548b43e1579589ecf'
head='576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a'
saved='c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae'
src='crates/vepo-direct/src/source.rs'
prefix='research/possibility/'
for mask,ref,path in [(0,base,src),(4095,head,src),(2902,saved,prefix+'selected.txt')]+[
        (x,saved,prefix+f'rank{x}.txt') for x in (1430,854,3702)]:
    data=b''.join(pair[mask>>i&1] for i,pair in enumerate(real()))
    assert check_output(['vepo','read',ref,path])==data
    lines=data.splitlines(True)
    for r in (8,231,408,430,482,999):
        out=check_output(['vepo','read',ref,path,'--lines',f'{r}:{r}'])
        expected=lines[r-1] if r<=len(lines) else b''
        assert out==expected,(mask,r,out,expected)
        if mask in (1430,2902) and r==231:
            assert b'fn lookup' in out
        if (mask,r) in ((854,408),(3702,482)):
            assert out==real()[-1][int(r==482)].splitlines(True)[-1]
        print(mask,r,len(out),repr(out[:50]))
