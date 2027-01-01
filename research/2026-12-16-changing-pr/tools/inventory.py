from pathlib import Path
import re
A=Path('/Users/tyler/.vepo/slots.noindex/vepo/slot-1/research/2026-12-15-architecture-review')
print('checkpoint','source','line','name','outcome',sep='\t')
prev=set()
for k,f,n in zip('MPLWCU',('milestone-1','private-execution','link-rebase','warm-pool','capture-save','workspace-publication'),(9,15,22,37,47,47)):
    path=Path(f)/('workspace-final.log' if k!='U' else 'suites.log')
    found=set()
    active=False
    for i,line in enumerate((A/path).read_text().splitlines(),1):
        if 'Running tests/verification_boundary.rs' in line: active=True
        if active and line.startswith('test result:'): break
        if active and (m:=re.match(r'^test (\S+) \.\.\. (\w+)',line)):
            print(k,path,i,*m.groups(),sep='\t')
            found.add(m[1])
    assert len(found)==n and prev<=found,(k,len(found),prev-found)
    prev=found
