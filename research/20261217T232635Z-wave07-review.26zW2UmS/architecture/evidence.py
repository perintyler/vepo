from pathlib import Path
from subprocess import check_output
import hashlib,json,re,sys,os
dest=Path(__file__).parent
ev=Path(sys.argv[1])
manifest=json.loads((ev/'wave.json').read_bytes())
bundle=json.loads((ev/'bundle-wave.json').read_bytes())
assert manifest['id']==bundle['id'] and manifest['inputs']==bundle['inputs']
git=lambda *a:check_output(['git',*a])
base=git('rev-parse','HEAD').decode().strip()
assert base=='7734cbc3a323010a68550c624e07a0f270a4056c'
assert git('apply','--reverse','--check',ev/'wave.patch')==b''
changed={s[3:] for s in git('status','--porcelain','--untracked-files=all').decode().splitlines()}
assert changed==set(manifest['files'])
num={row.split('\t')[2]:tuple(map(int,row.split('\t')[:2])) for row in git('apply','--numstat',ev/'wave.patch').decode().splitlines()}
assert set(num)==changed
tests={'crates/vepo-'+k:v for k,v in {'cli/src/live.rs':121,'mcp/src/lib.rs':2491,'mcp/src/live.rs':122,'project/src/pnpm/mod.rs':284,'project/src/pnpm/linux.rs':274,'project/src/pnpm/attempt.rs':123,'project/src/live/mod.rs':380,'project/src/live/protocol.rs':174,'project/src/live/compose.rs':114,'project/src/live/queue.rs':111}.items()}
addtest=dict.fromkeys(changed,0)
for line in (ev/'wave.patch').read_text().splitlines():
    if line.startswith('+++ b/'):
        f=line[6:]
    elif line.startswith('@@ '):
        n=int(re.search(r'\+(\d+)',line)[1])
    elif line.startswith('+'):
        if n>=tests.get(f,999999): addtest[f]+=1
        n+=1
    elif line.startswith(' '): n+=1
with (dest/'coverage.tsv').open('w') as out:
    print('Path','Added','Removed','Inline test additions','Candidate SHA256',sep='\t',file=out)
    for f in sorted(changed):
        h=hashlib.sha256(Path(f).read_bytes()).hexdigest()
        assert h==manifest['files'][f]
        print(f,*num[f],addtest[f],h,sep='\t',file=out)
print('Coverage',len(changed),sum(a for a,d in num.values()),sum(d for a,d in num.values()),'inline test additions',sum(addtest.values()))
sources={
'composition':('project/src/live/compose.rs','1-112,173-276'),
'protocol':('project/src/live/protocol.rs','1-172'),
'queue':('project/src/live/queue.rs','1-109,129-200'),
'session':('project/src/live/mod.rs','24-378'),
'direct':('direct/src/lib.rs','303-317,3104-3136,3172-3197'),
'store':('core/src/store.rs','104-147,1027-1054,1339-1422,1438-1519,1799-1816'),
'config':('core/src/config.rs','322-353'),
'verification':('cli/src/verify_engine.rs','390-410,457-467,490-497,745-769'),
'prior-queue':('cli/src/main.rs','5232-5244,5796-5811,5861-5885,5989-6022'),
'cli':('cli/src/main.rs','585-608,1489-1512,4050-4097,6357-6365'),
'cli-adapter':('cli/src/live.rs','1-168'),
'mcp':('mcp/src/lib.rs','21-265,1443-1526,2048-2064,2286-2316,2348-2358,2378-2398,2491-2536'),
'mcp-adapter':('mcp/src/live.rs','32-120'),
'diagnostic':('project/src/diagnostic.rs','1-25'),
'selection':('project/src/pnpm/mod.rs','12-30,50-100,121-282'),
'lease':('project/src/lease_client.rs','63-86'),
'linux':('project/src/pnpm/linux.rs','13-94,96-272,295-303'),
'attempt':('project/src/pnpm/attempt.rs','13-162'),
'tools':('project/src/pnpm/installation.rs','52-80,352-390'),
'vfs':('project/src/vfs_engine.rs','305-353,385-404,523-533,808-834,1077-1087,1102-1119,1144-1168,1381-1396,1620-1633'),
'git':('project/src/git_lower.rs','30-42,81-109'),
'mount':('project/src/lazy_slot.rs','141-157'),
'policy':('project/src/execution.rs','11-40'),
'races':('cli/tests/virtual_source_live.rs','150-225,315-435'),
'refusal':('cli/tests/virtual_source_refusal.rs','94-165,212-273'),
'python':('cli/tests/virtual_source.rs','184-282'),
'discovery':('cli/tests/e2e.rs','215-240'),
'frozen':('../scripts/virtual-pnpm/live.py','90-129,163-214'),
'base-cli':('cli/src/main.rs','4030-4072'),
'base-linux':('project/src/pnpm/linux.rs','177-182,221-237'),
'base-selection':('project/src/pnpm/mod.rs','50-66,179-205'),
'base-mcp':('mcp/src/lib.rs','21-27,39-62,1336-1344,2141-2146')}
with (dest/'Source.md').open('w') as out:
    print('# Numbered excerpts\n\nCandidate `'+manifest['id']+'`. Sections prefixed with base come from `git show` at `'+base+'`.\n',file=out)
    for anchor,(f,ranges) in sources.items():
        f=os.path.normpath('crates/vepo-'+f) if not f.startswith('../') else f[3:]
        code=git('show',base+':'+f) if anchor.startswith('base-') else Path(f).read_bytes()
        lines=code.decode().splitlines()
        print('## '+anchor+'\n\n`'+f+'`\n',file=out)
        for pair in ranges.split(','):
            a,b=map(int,pair.split('-'))
            assert a<=b<=len(lines),(f,a,b,len(lines))
            print('~~~~',file=out)
            for n in range(a,b+1):print(f'{n:5} {lines[n-1]}',file=out)
            print('~~~~\n',file=out)
