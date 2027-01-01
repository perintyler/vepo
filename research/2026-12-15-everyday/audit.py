"""Audit recorded outcomes before reporting times. Run from any directory, without -O."""
from pathlib import Path
import hashlib,json,statistics,collections
if not __debug__: raise SystemExit('Assertions required')
D=Path(__file__).resolve().parent
def read(p):
    return [json.loads(x) for x in p.read_text().splitlines()]
def md(ms):
    return f"{statistics.median(ms):,.1f}"
def spread(ms):
    return f"{md(ms)} ({min(ms):,.1f}–{max(ms):,.1f})"
print('# Everyday workflow evidence\n')
print('[Summary](README.md) · [Methods](METHODS.md) · [Ledger audit](audit.py)\n')
print('## Fresh task after releasing a staged Slot\n')
print('| Filesystem | Binary | Staged content inherited | Unstaged controls clean | Original working files restored |')
print('|---|---|---:|---:|---:|')
hashes={}
for fs in ['mac','ext4','btrfs']:
    allrows=[r for p in D.glob(fs+'*-isolation.jsonl') for r in read(p)]
    for v in ['out-src','out-candidate']:
        rr=[r for r in allrows if r['version']==v]
        assert len(rr)==18 and len({r['binary'] for r in rr})==1
        hashes[fs,v]=rr[0]['binary']
        assert len({(r['round'],r['case']) for r in rr})==18
        assert all(r['host_ok'] and r['reused'] and r['b']['work']=='base' and r['b']['ref'] for r in rr)
        staged=[r for r in rr if r['case']!='unstaged']
        controls=[r for r in rr if r['case']=='unstaged']
        leak=sum(r['b']['index']=='stage-a' and not r['fresh_clean'] and r['b']['staged']=='source.txt' for r in staged)
        print('|',fs.replace('mac','APFS'),'|',('Upstream' if v=='out-src' else 'Preview'),'|',f'{leak}/{len(staged)}','|',str(sum(r['fresh_clean'] for r in controls))+'/3','|',str(sum(r['content_ok'] for r in rr))+'/18','|')
print('\nEach row covers five staged scenarios and one unstaged control repeated three times. Tests use the same physical Slot for A and B. A was then reopened. Correct working bytes and an incorrect index can coexist.\n')
print('## Proposed preflight\n')
print('| Filesystem | Policy | Trials | Unrelated write-tree includes A | Wrong HEAD | Wrong working files | Refused release | A preserved after refusal |')
print('|---|---|---:|---:|---:|---:|---:|---:|')
for f in sorted(D.glob('*-guard.jsonl')):
    rows=read(f)
    assert len(rows)==36 and len({(r['version'],r['case'],r['guard']) for r in rows})==36
    for guard in [False,True]:
        rr=[r for r in rows if r['guard']==guard]
        assert all('error' not in r and r['host_ok'] for r in rr),[r for r in rr if 'error' in r or not r['host_ok']]
        counts=[len(rr),sum(r['would_commit']!=['b.txt'] for r in rr),sum(not r['head_ok'] for r in rr),sum(not r['work_ok'] for r in rr),sum(r['refuse'] for r in rr),sum(r.get('a_preserved',0) for r in rr)]
        print('|',f.name.split('-')[0],'|','Refuse' if guard else 'Default','|',' | '.join(map(str,counts)),'|')
print('\nThe preflight holds A open when its index or HEAD differs from the pinned base. B then gets a separate directory. Both builds contribute equally. The write-tree check compares the proposed tree to the original host base. No commit is sent to a remote.\n')
print('## Timed loops\n')
print('Every number below is in milliseconds unless marked otherwise. Parentheses show the range across rounds. Ready includes the first clean status. Active is the time from the first edit through the return status, including the test. Retask includes release, reuse and first clean status of the second task. The total adds timed steps within each run before calculating the median. RSS is sampled. Pool size is allocated KiB from du converted to MiB.\n')
labels={'git':'Git','tuned':'Configured Git','sparse':'Sparse Git','wt':'Worktrunk','main':'Vepo upstream','preview':'Vepo preview'}
for f in sorted(D.glob('*.json')):
    meta=json.loads(f.read_text())
    if 'guard' not in meta:continue
    guard=meta['guard']
    rows=read(f.with_suffix('.jsonl'))
    print(f"### {f.stem}\n")
    print(f"[Environment]({f.name}) · [Raw observations]({f.stem}.jsonl) · load {guard['start']['loadavg'][0]} → {guard['end']['loadavg'][0]} · {len(rows)} rows\n")
    failed=[r for r in rows if r['errors']]
    if failed or guard['exit']!=0 or guard['noisy']:
        print(f"Excluded from timing comparisons. Noise flag {guard['noisy']}, exit {guard['exit']}, {len(failed)} failed rows.\n")
        continue
    assert meta['harness'] in {hashlib.sha256((D/h).read_bytes()).hexdigest() for h in ['loop.py','initial-loop.py','private_loop.py','full_loop.py']}
    assert len(rows)==meta['n']*len(meta['methods'])==len({(r['round'],r['method']) for r in rows})
    assert all(r['same_directory'] for r in rows)
    assert all(set(['clean','dirty','diff','staged_diff','independent_host','dirty_return','work_return','index_return','reuse_clean','reuse_bytes','host_final'])<=set(r['checks']) for r in rows)
    fs=f.stem.split('-')[0]
    if fs=='apfs':fs='mac'
    for m,v in [('main','out-src'),('preview','out-candidate')]:
        if m in meta['versions']:assert hashes[fs,v]==meta['versions'][m][1]
    labels['git']='Git, kept private copy' if 'private' in f.stem else 'Git'
    labels['fresh']='Git, renewed copy'
    labels['private']='Git, private copy'
    if 'full' in f.stem:
        print('The host includes 11 package-level dependency directories. The harness checked all eleven directories in every worktree.\n')
        for m in meta['methods']:
            rr=[r for r in rows if r['method']==m]
            assert all(r['package_dirs']==11 for r in rr)
            if m=='git':
                assert all(r['pnpm_shared'] for r in rr)
                print('- Git shared the host pnpm root in all trials. No marker was written to the shared installation.')
                continue
            print(f"- {labels[m]} shared the host pnpm root in {sum(r['pnpm_shared'] for r in rr)}/{len(rr)} trials. The probe marker remained in {sum(r['dependency_marker_retained'] for r in rr)} trials.")
        print()
    if 'private' in f.stem:
        assert all('deps_private' in r['checks'] for r in rows)
        print('Dependency probe still present on reuse by method (count over all rounds) — '+', '.join(m+' '+str(sum(r['dependency_marker_retained'] for r in rows if r['method']==m)) for m in meta['methods'])+'.\n')
    print('| Method | Ready | First status | Focused test | Active | Retask | Complete loop |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    extra=[]
    for m in meta['methods']:
        rr=[r for r in rows if r['method']==m]
        assert len(rr)==meta['n']
        def values(keys):
            return [sum(r['ms'].get(k,0) for k in keys.split()) for r in rr]
        cols=[spread(values('open first_status')),md(values('first_status')),md(values('test')),md(values('edit_stage dirty_status diff cached_diff test away lookup return_status')),md(values('park reuse reuse_status')),spread([sum(r['ms'].values()) for r in rr])]
        print('|',labels[m],'|',' | '.join(cols),'|')
        more=[md(values(k)) for k in ['open','edit_stage','dirty_status','diff cached_diff','away lookup return_status','discard','remove drop_old']]
        more+= [md([r[k]/1024 for r in rr if r.get(k)]) if all(r.get(k) for r in rr) else '—' for k in ['sampled_peak_kib','pool_kib']]
        extra.append('| '+labels[m]+' | '+' | '.join(more)+' |')
    print('\n| Method | Open | Edit + stage | Dirty status | Both diffs | Away + return | Discard edits | Final cleanup | Peak RSS MiB | Retained pool MiB |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    print(*extra,sep='\n')
    print()

print('\n## Primary workspace and experimental build\n')
print('| Source | Dirty switches leaking into B | Marker in git add -A | Blocked switches still creating B | Host stayed clean |')
print('|---|---:|---:|---:|---:|')
for path in sorted(D.glob('*-primary.jsonl')):
    rows=read(path)
    expected=5 if 'experiment' in path.name else 10
    assert len(rows)==expected
    assert len({(r['mode'],r['build']) for r in rows})==expected
    dirty=[r for r in rows if r['mode'] in ('dirty','existing')]
    blocked=[r for r in rows if r['mode'] in ('staged','add-all')]
    marker=[r for r in rows if r['mode']=='add-all']
    def count(rows,pred):return f"{sum(bool(pred(r)) for r in rows)}/{len(rows)}"
    assert all(r['code']==0 and r['one']==['edited','one only'] and r['two']==['base',None] and r['captured']==2 for r in dirty)
    assert all(r['code']!=0 and r['after']==r['before'] for r in blocked)
    leak=count(dirty,lambda r:r['after']['work']=='edited' and r['after']['scratch']=='one only' and r['two_after']==r['one'])
    exposed=count(marker,lambda r:'.vepo-slot-meta' in r['before']['cached'])
    created=count(blocked,lambda r:r['ref_created'])
    print('|',f'[{path.stem}]({path.name})','|',leak,'|',exposed,'|',created,'|',count(rows,lambda r:r['host_clean']),'|')
    if 'experiment' in path.name:
        assert all(r['two_after']==['base',None] and r['after']['work']=='base' and r['after']['scratch'] is None and r['back']['work']=='edited' and r['back']['scratch']=='one only' for r in dirty)
        assert not any(r['ref_created'] for r in blocked)
    else:
        assert all(r['two_after']==r['one'] for r in dirty)
for path in sorted(D.glob('*experiment-same-ref.jsonl')):
    rows=read(path)
    assert len(rows)==1 and rows[0]['after']==rows[0]['before']==rows[0]['back'] and rows[0]['one']==['edited','one only']
for path in sorted(D.glob('*experiment-release.jsonl')):
    rows=read(path)
    assert len(rows)==18 and len({(r['no_capture'],r['case']) for r in rows})==18
    for r in rows:
        assert all(r[k] for k in ('clean','work_ok','head_ok','index_ok','host_ok'))
        assert r['refuse']==(r['case'] not in ('clean','dirty'))
        assert r['would_commit']==['b.txt']
        if r['refuse']:assert r['a_preserved'] and not r['same_dir']
    print(f"\n[{path.stem}]({path.name}) passed 18/18 disposable release scenarios. Fourteen refusals kept the original task available. Four releases with no staged work completed.")
print('\nThe first-pass archive demonstrates why switching to the current ref needs a separate test. Its candidate incorrectly projected stale bytes. The revised build must also pass the same-ref check above. The marker remains visible to Git in the primary workspace.')


installed=read(D/'installed/isolation.jsonl')
assert len(installed)==6 and all(r['binary']==(D/'installed/binary.sha256').read_text().strip() for r in installed)
assert all(r['fresh_clean']==(r['case']=='unstaged') and r['host_ok'] for r in installed)
current=read(D/'installed/primary.jsonl')
assert len(current)==5
assert all(r['two_after']==['edited','one only'] for r in current if r['mode'] in ['dirty','existing'])
print('\nA separate check of the [installed build](installed/version.txt) reproduced five staged leaks out of five and passed the unstaged control. Both dirty primary switches contaminated the second ref. These observations are outside the main counts.')

latest=read(D/'current/isolation.jsonl')
assert len(latest)==6 and all(r['binary']==(D/'current/binary.sha256').read_text().strip() for r in latest)
assert all(r['fresh_clean']==(r['case']=='unstaged') and r['host_ok'] for r in latest)
workspace=read(D/'current/primary.jsonl')
assert len(workspace)==5 and all(r['host_clean'] for r in workspace)
assert all(r['two_after']==['edited','one only'] for r in workspace if r['mode'] in ['dirty','existing'])
print('The [later installation](current/version.txt) after PR 28 also reproduced five staged leaks and both dirty workspace failures. The independently tested CLI copies had dirty version stamps.')
