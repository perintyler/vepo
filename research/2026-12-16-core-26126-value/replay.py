"""Read-only retrospective. Provide a bare scratch object store via demo.sh."""
import collections
import json
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile

HERE = Path(__file__).resolve().parent
A = '2560393c85dbd8b706cf6d3c5878febd177303f3'
B = '724796718c6871eb6ad58380994b3e4f3dbdd971'
BASE = '5f1b04565b09fe233881db4eb805d4412a2cd7e3'
FIX = '0531f20d02ac30c44a11aaceb834f76e1b9f14f9'
TO = '75593b360c08cd683912778e7fc81d14daf51ffb'
EARLIER = '87e9136706783b3cdb88d70f482ec02da731ea81'
END = '10644e224845c482b0e016c9d73ad677d1944e4d'
P = 'app/services/data_warehouse_export/databricks/prepare_regional_connection.rb'
T = P.replace('app/', 'test/').replace('.rb', '_test.rb')
M = 'app/services/data_warehouse_export/provisioning/ensure_emr_application.rb'
TEST = M.replace('app/', 'test/').replace('.rb', '_test.rb')
DIFF = ['diff', '--no-renames', '--no-textconv', '--no-ext-diff']
ARCHIVE = json.loads((HERE/'anchors.json').read_text())


def run(*args, data=None, check=True):
    return sp.run(['git', *args], input=data, capture_output=True, check=check)


def git(*args):
    return run(*args).stdout.decode().strip()


def edits(a, b):
    result = {}
    for line in git(*DIFF, '--raw', '--no-abbrev', a, b).splitlines():
        meta, path = line.split('\t')
        om, nm, old, new, _ = meta[1:].split()
        result[path] = (om + ' ' + old, nm + ' ' + new)
    return result


def entry(h, p):
    mode, _, oid = git('ls-tree', h, '--', p).split('\t')[0].split()
    return mode + ' ' + oid


def commits(a, b):
    span = a + '..' + b
    assert not git('rev-list', '--merges', span)
    return git('rev-list', '--reverse', span).splitlines()


def movement():
    a = '753d9348c45f8d72f6f8391d482dbfc139133012'
    b = 'cac2f474acce094d854772afc80dcab58ad5dde5'
    old = 'bc3b6ad63fd366e8c40d71c427d314fd2a933a09'
    new = '4d599747ac6eb629e916e6eadf1497f4a5b0a673'
    assert git('merge-base', a, new) == old and git('rev-parse', b+'^2') == new
    prev, now = set(edits(old,a)), set(edits(new,b))
    upstream, all_edits = set(edits(old,new)), set(edits(a,b))
    overlap = (prev | now) & upstream
    focus = all_edits - upstream
    assert focus == set(edits(a,b+'^1'))
    finding = 'app/temporal/data_warehouse_export/databricks/record_connection_failure_activity.rb'
    assert finding in now and finding not in (focus | overlap)
    following='929635cff555948712955b8f06ead7d049853a97'
    assert git('rev-parse', following+'^') == b
    assert set(edits(b,following)) == {finding,finding.replace('app/','test/').replace('.rb','_test.rb')}
    return dict(next_commit=following, before=a, after=b, old_base=old, new_base=new, upstream=len(upstream),
                all_edits=len(all_edits), previous_pr=len(prev), current_pr=len(now),
                focus=sorted(focus), overlap=sorted(overlap), missed=4803458466,
                unchanged_path=finding, earlier_comments=[4801166173,4801166206])


def transfer(target):
    assert set(edits(FIX+'^',FIX)) == {P,T}
    patch = run(*DIFF, '--full-index', FIX+'^', FIX, '--', P,T).stdout
    git('read-tree', target)
    direct = run('apply','--cached','--check',data=patch,check=False)
    assert direct.returncode and T.encode() in direct.stderr
    three = run('apply','--cached','--3way',data=patch,check=False)
    assert three.returncode and git('rev-parse',':'+P) == git('rev-parse',FIX+':'+P)
    conflicts = git('ls-files','-u').splitlines()
    assert len(conflicts) == 3 and all(line.split('\t')[1] == T for line in conflicts)
    result = dict(target=target, ordinary_applies=False, three_way_clean=[P], conflicts=[T],
                  entries={p:dict(before=entry(FIX+'^',p),after=entry(FIX,p),target=entry(target,p))
                           for p in [P,T]})
    # Diagnostic only. No staging a reduced-context insertion.
    git('read-tree',target)
    result['zero_context_passes_check'] = not run('apply','--cached','--check','-C0',
                                                  data=patch,check=False).returncode
    return result


def baseline(shared,changes):
    # Explicit file allowlist, with opaque paths left out before reading content.
    clear = sorted({P,T,M,TEST,
                    'app/services/data_warehouse_export/provisioning/ensure_regional_bucket.rb',
                    'test/services/data_warehouse_export/provisioning/ensure_export_artifacts_bucket_test.rb',
                    'app/temporal/data_warehouse_export/provisioning/regional_workflow_steps.rb',
                    'app/temporal/temporal_workflow.rb',
                    'lib/data_warehouse_export/emr/iceberg_ingest_v2.py'})
    assert set(clear) <= shared
    # Use two scopes to expose path sensitivity. The full scope includes unrelated changes.
    extra = set().union(*(set(d) for d in changes.values())) - shared
    assert all(p.endswith('.rb') and p.startswith(('app/','lib/','test/')) and
               not re.search('secret|key|token|credent|config|fixture|deploy|password|encrypted',p,re.I)
               for p in extra)
    def compare(paths):
        lines = git('range-diff','--no-color','--no-patch',B+'..'+TO,A+'..'+FIX,'--',*paths)
        records = [line.split()[:5] for line in lines.splitlines()]
        return dict(paths=paths, rows=records, counts=dict(collections.Counter(i[2] for i in records)))
    return dict(shared=compare(clear), wider=compare(sorted(set(clear)|extra)))


def replay():
    left, right = edits(BASE,A), edits(B+'^',B)
    shared = set(left) & set(right)
    assert shared == set(right)
    large, foundation = commits(A,FIX), commits(B,TO)
    changes = {h: edits(h+'^',h) for h in large+foundation}
    stamp = {h:int(git('show','-s','--format=%ct',h)) for h in changes}
    # First edit on a path proposes reuse only if the sibling has that exact preimage.
    # The next edit on that path in the other branch confirms or rejects the proposal.
    states = [{p: d[p][1] for p in shared} for d in [left,right]]
    pending, decisions = {}, []
    for h in sorted(stamp,key=stamp.get):
        side = int(h in foundation)
        for p,(old,new) in changes[h].items():
            if p not in shared:
                continue
            assert states[side][p] == old
            states[side][p] = new
            if p in pending:
                row = pending.pop(p)
                assert side != int(row['first'] in foundation)
                row.update(second=h,exact=row['old']==old and row['new']==new)
            else:
                row = dict(path=p,first=h,old=old,new=new, offer=states[1-side][p]==old)
                pending[p] = row
                decisions.append(row)
    pairs = {}
    for d in decisions:
        if 'second' not in d:
            continue
        f,l = sorted([d['first'],d['second']],key=lambda h:h in large)
        row = pairs.setdefault(f,dict(foundation=f,large=l,touches=[],delta_seconds=stamp[f]-stamp[l],
                                      large_extra_paths=sorted(set(changes[l])-set(changes[f]))))
        assert l == row['large']
        p = d['path']
        row['touches'].append(dict(path=p,foundation_before=changes[f][p][0],
                                   foundation_after=changes[f][p][1],large_before=changes[l][p][0],
                                   large_after=changes[l][p][1],exact=d['exact']))
    assert list(pairs) == foundation
    assert sum(len(i['touches']) for i in pairs.values()) == sum(len(changes[h]) for h in foundation)
    pair_rows = list(pairs.values())
    offers = [r for r in decisions if r['offer']]
    rest = [r for r in decisions if 'second' not in r]
    assert all(entry(EARLIER,p)==entry(TO,p) for p in (P,T))
    assert all(entry(TO,p)==entry(END,p) for p in (P,T))
    squash='e92efeda49d854dce24424e5269ebaedec6aa628'
    assert all(entry(FIX,p)==entry(squash,p) for p in (P,T))
    # Verify bot anchors resolve within the selected history.
    for n,heads in [('26126',large),('26519',[B]+foundation)]:
        for _,_,p,h in ARCHIVE[n]['roots']:
            assert h in heads and entry(h,p)
    same_reviews = [r for pr in ARCHIVE.values() for r in pr['roots'] if r[0] in (4857919763,4857970584)]
    assert len(same_reviews)==2 and all(r[2]==M for r in same_reviews)
    assert all(entry(same_reviews[0][3],p)==entry(same_reviews[1][3],p) for p in (M,TEST))
    return dict(squash_with_pair=squash, start=dict(large=A,foundation=B,large_base=BASE,foundation_base=git('rev-parse',B+'^'),
                           large_paths=len(left),foundation_paths=len(right),shared=len(shared),
                           same=sum(left[p][1]==right[p][1] for p in shared)),
                cutoff=FIX, foundation_at_cutoff=TO, foundation_closed=END,
                large_commits=large, large_touches=sum(len(changes[h]) for h in large),
                pairs=pair_rows, perfectly_contained=sum(all(t['exact'] for t in r['touches']) for r in pair_rows),
                observed_touches=sum(len(changes[h]) for h in foundation),
                exact_touches=sum(d.get('exact',False) for d in decisions),
                decisions=len(decisions), offers=len(offers), confirmed=sum(r.get('exact',False) for r in offers),
                unmatched=rest, raw_endpoint_diff=len(edits(FIX,TO)),
                shared_diff=sorted(shared & set(edits(FIX,TO))),
                transfer=transfer(TO), prior_transfer=transfer(EARLIER), closing_transfer=transfer(END),
                both_reviewed=[r[0] for r in same_reviews], range_diff=baseline(shared,changes), moving=movement())


if __name__ == '__main__':
    # The index and any Git writes are confined to a disposable bare repository.
    source = str(Path(os.environ['OBJECTS']).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(GIT_DIR=tmp, GIT_INDEX_FILE=tmp+'/index',
                          GIT_ALTERNATE_OBJECT_DIRECTORIES=source, GIT_NO_LAZY_FETCH='1',
                          GIT_OPTIONAL_LOCKS='0', GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        git('init','--quiet','--bare',tmp)
        print(json.dumps(replay(),indent=2))
