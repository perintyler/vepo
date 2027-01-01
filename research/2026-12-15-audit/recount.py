from pathlib import Path
from collections import defaultdict
from statistics import median
import json,subprocess
A=Path(__file__).resolve().parent
refs=dict(l.split() for l in (A/'refs.tsv').read_text().splitlines())
def read(ref,path):
    return subprocess.check_output(['git','-C',str(A.parent.parent),'show',refs[ref]+':docs/benchmarks/'+path])
def make():
    print("""# Corrected directory timings · December 14 datasets

[Review](REVIEW.md) · [Recalculate](recount.py) · [Pinned source revisions](refs.tsv)

These two summaries selected `vepo new (no directory)` for every runnable-open row. This table uses the recorded directory medians in milliseconds. Git means a fresh full worktree, sparse means only the kernel's `lib/` cone. Clove used a prepared image. A dash means no successful median available. Ratios divide full Git time by Slot time, so values above 1 favor the Slot. Warm and cold refer to the Vepo pool. Nothing here times reuse of an existing Git directory.

Vue includes dependency preparation in the Git workflow. Comparisons include that setup difference. The macOS Vue single-open row attributes about 1,701 ms to offline dependency installation and 163 ms to adding the Git worktree. The Linux kernel label identifies source code. Host and filesystem are separate. These are historical samples, with no new timing runs or guarantees on current main.""")
    count=0
    for title,ref,folder,filenames in [
        ('macOS M4','origin/main','2026-12-14-quiet',['vue-open.json','linux.json']),
        ('Linux ext4','origin/bench/cloud-linux-2026-12-14','2026-12-14-cloud-linux',['small/results.json','linux/results.json'])]:
        groups=defaultdict(dict)
        path='https://github.com/perintyler/vepo/blob/'+refs[ref]+'/docs/benchmarks/'+folder+'/'
        print('\n## '+title+'\n')
        print(' · '.join('['+s+']('+path+s+')' for s in ['summary.md','results.md']+filenames))
        for f in filenames:
            doc=json.loads(read(ref,folder+'/'+f))
            for row in doc['results']:
                if row['scenario'].startswith('open '):
                    key=(row['repo'],int(row['scenario'].split()[1]))
                    assert row['tool'] not in groups[key]
                    groups[key][row['tool']]=row.get('median_ms')
        assert len(groups)==read(ref,folder+'/summary.md').count(b'no directory')
        print('\n| Source | Dirs | Git | Sparse | Worktrunk | Clove | Cold Slot | Warm Slot | Git / cold | Git / warm |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        for (repo,n),m in sorted(groups.items()):
            count+=1
            cold=m['vepo slot (cold pool)']
            warm=m['vepo slot (warm pool)']
            git=m['git worktree']
            assert m['vepo new (no directory)']<min(cold,warm)
            vals=[git,m.get('git worktree (sparse: lib/)'),m.get('Worktrunk'),m.get('clove'),cold,warm]
            print('|',repo.replace('linux','kernel'),'|',n,'|',' | '.join('—' if v is None else f'{v:,.2f}' for v in vals),f'| {git/cold:.2f}× | {git/warm:.2f}× |')
    assert count==13
    print("""
The M4 dataset is named “quiet” but the Vue load average started at 11.87 and ended at 32.25 on 10 CPUs. Load average alone cannot attribute contention. Use these figures for historical comparisons only. The Linux [report]("""+path+"""README.md) explicitly warns about the mixed ranking. The ext4 four-directory kernel case favors sparse Git even over warm full Slots. Use each option's coverage to decide which fits.

## Queue accounting

Recomputed from the [saved ledger](../2026-12-15-graph/archive/docs/benchmarks/2026-12-15-queue/runs.jsonl). The first numeric column includes all nine cases and all three rounds. The remaining columns cover the seven deterministic Jinja cases per round, excluding the synthetic fixture and injected flake. Each total includes independent audits. Wall time is the median of round totals.

| Method | Calls across nine cases × three | Calls per deterministic round | Retained out of 52 | Seconds |
|---|---:|---:|---:|---:|""")
    folder='2026-12-15-queue/runs.jsonl'
    data=read('origin/bench/queue-rescue-cost',folder)
    assert data==(A.parent/'2026-12-15-graph/archive/docs/benchmarks'/folder).read_bytes()
    rows=[json.loads(l) for l in data.splitlines()]
    assert len(rows)==len({(r['case'],r['method'],r['trial']) for r in rows})==108
    assert all(r['ok'] and len(r['runs'])==r['total'] for r in rows)
    assert sum(r['total'] for r in rows)==1050
    assert sum(r['total']-r['checks'] for r in rows)==132
    for method in dict.fromkeys(r['method'] for r in rows):
        subset=[r for r in rows if r['method']==method]
        rounds=[]
        for i in range(3):
            batch=[r for r in subset if r['trial']==i and len(r['labels'])!=6 and not r['case'].startswith('flak')]
            assert len(batch)==7 and sum(len(r['labels']) for r in batch)==52
            rounds.append([sum(r['total'] for r in batch),sum(len(r['selected']) for r in batch),sum(r['wall_s'] for r in batch)])
        calls,retained,seconds=map(median,zip(*rounds))
        print(f"| {method} | {sum(r['total'] for r in subset)} | {calls} | {retained} | {seconds:.2f} |")
    print('\nAll 108 decisions recorded a passing audit. Of 1,050 invocations, 132 were audits. The saved candidate sets are proposals in a controlled trial. Nothing here measures subsequent retries, reviewer time or adoption.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    make()

