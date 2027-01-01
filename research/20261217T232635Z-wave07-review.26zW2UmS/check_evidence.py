"""Read-only cross-check from a pristine base archive with wave.patch applied. Pass pristine Git repository and wave.json."""
import csv,hashlib,json,re,subprocess,sys
from pathlib import Path
dest=Path(__file__).resolve().parent
arch=dest/'architecture'
base='7734cbc3a323010a68550c624e07a0f270a4056c'
files=json.loads(Path(sys.argv[2]).read_bytes())['files']
rows=list(csv.reader((arch/'coverage.tsv').read_text().splitlines(),delimiter='\t'))[1:]
assert len(rows)==len(files)==20
assert {f:h for f,a,b,t,h in rows}==files
assert all(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in files.items())
print('Verified candidate coverage and hashes. Added, deleted, inline tests',*[sum(int(row[i]) for row in rows) for i in (1,2,3)])
count=0
for section in (arch/'Source.md').read_text().split('\n## ')[1:]:
    heading,_,name,*lines=section.splitlines()
    f=name.strip('`')
    data=(subprocess.check_output(['git','-C',sys.argv[1],'show',base+':'+f]) if heading.startswith('base-') else Path(f).read_bytes()).decode().splitlines()
    for line in lines:
        if line and line!='~~~~':
            assert data[int(line[:5])-1]==line[6:],(heading,line)
            count+=1
print('Verified numbered candidate and base excerpts',count)
