"""Record references to earlier Mac results. Does not run any candidate."""
from pathlib import Path
import sys,re,hashlib,datetime
D=Path(__file__).resolve().parents[1]
A=Path('/Users/tyler/.vepo/slots.noindex/vepo/slot-1/research/2026-12-15-architecture-review')
jobs={
'M':('milestone-1','control-final patched-final workspace-final final-inputs'),
'P':('private-execution','before focused-final workspace-final final-inputs inputs slot-full'),
'L':('link-rebase','red-final focused workspace-final inputs baseline-chain final-chain'),
'W':('warm-pool','baseline compare-probe after red-final compare focused-final workspace-final inputs handoff-compare handoff-repo'),
'C':('capture-save','control focused-final workspace-final stale-build rebuild inputs control-inputs slot-first slot-final'),
'U':('workspace-publication','red final suites store final-inputs red-inputs inputs'),
'K':('concurrency','merge stack repo draft repeat-stack')}
print('series','artifact','passes','fails','ignored','summary_line_numbers',sep='\t')
for k,(directory,names) in jobs.items():
    for name in ['README.md']+[n+'.log' for n in names.split()]:
        path=A/directory/name
        t=path.stat()
        data=path.read_bytes()
        assert path.read_bytes()==data and path.stat().st_mtime_ns==t.st_mtime_ns
        dest='-'
        if 'inputs' in name:
            dest='evidence/'+k+'-'+name
            lines=data.decode().splitlines()
            assert all(re.fullmatch(r'[0-9a-f]{64}  (?:crates/.*|docs/.*|README.md)',s) for s in lines)
            (D/dest).write_bytes(data)
        with (D/'inputs/manifest.tsv').open('a') as out:
            print(datetime.datetime.now(datetime.timezone.utc).isoformat(),datetime.datetime.fromtimestamp(t.st_mtime,datetime.timezone.utc).isoformat(),path,dest,len(data),hashlib.sha256(data).hexdigest(),sep='\t',file=out)
        groups=[]
        ix=[]
        for i,line in enumerate(data.decode(errors='replace').splitlines(),1):
            m=re.match(r'^test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored;',line)
            if m: groups.append(list(map(int,m.groups())));ix.append(str(i))
        if groups: print(k,directory+'/'+name,*map(sum,zip(*groups)),','.join(ix),sep='\t')
