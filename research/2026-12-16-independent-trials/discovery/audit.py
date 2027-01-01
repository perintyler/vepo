"""Run from any directory in a Vepo clone with the pinned objects. Python 3, Git only."""
import hashlib
import json
import re
from rank import (here, base1, base, pool, manifest, report, producer, mcp, shared,
                  entry, core, git, tree, graph, plan_dir)

def check(value, msg):
    if not value:
        raise ValueError(msg)

def preflight():
    checksums=(here/'SHA256SUMS').read_bytes()
    check(hashlib.sha256(checksums).hexdigest() ==
          '522b66080d67c2212d2dc8ea44abc1c75a895915757cee84289171a46fc2772c',
          'Unrecognized lock')
    for line in checksums.decode().splitlines():
        h,name=line.split()
        check(hashlib.sha256((here/name).read_bytes()).hexdigest()==h,name)
    # Confirm first availability using the historical prefix alone.
    rows=graph([base,*pool])
    cutoff=manifest['cutoff']
    additions=git('log','--format=%ct','--diff-filter=A',base,*pool,'--',
                  producer,'crates/vepo-project/src/save_guard.rs',core+'recovery.rs')
    check(min(t for t in map(int,additions.splitlines()) if t>1797299880)==cutoff,'first addition')
    check(len(rows)==227 and git('rev-list','--first-parent','-1','--until=@1797299880',base)==base1,'base1')
    check(not git('ls-tree',base,'--',producer,shared),'already present')
    result=report()
    check(result==json.loads((here/'ranked.json').read_text()),'ranking drift')
    a,b,*_=result['identity']
    check(tree(a['parent'])==tree(b['parent']) and a['tree']==b['tree'],'duplicate pair')
    check(not any(x['producer'] for x in result['identity'] if x['tree']!=a['tree']),'masked')
    # Confirm the initial negative with direct body comparison, including the setup function.
    for row in result['mcp']:
        if not row['create']:
            continue
        for path, pattern in [(mcp,r'fn ensure_writable_store.*?\n\}'),
                              (mcp,r'"vepo_delta_create" => .*?\n        \}'),
                              ('crates/vepo-cli/src/setup.rs',r'fn merge_codex_mcp_server.*?\n\}')]:
            def part(rev):
                return re.search(pattern,git('show',rev+':'+path),re.S).group()
            check(part(base1)==part(row['tip']),pattern)
    draft=next(c for c in pool if c.startswith('98da83c'))
    spec=git('show',draft+':'+plan_dir+'dog-01.md')
    check(all(k in spec for k in ['VEPO_BUILD_SHA','VEPO_BUILD_DIRTY','--version --full']),'spec')
    check('build: BuildId' in git('show',draft+':'+plan_dir+'dog-03.md'),'consumer request')
    return result

def outcomes(result):
    # These are the only post-cutoff constants. Do not import into rank.py.
    through='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
    consumer='2d6377d718b403710a1e8ab8dd6e08338efea48b'
    donor=result['identity'][0]['tip']
    def first(b,path):
        return git('log','--first-parent','--reverse','--format=%H',b+'..'+through,'--',path).splitlines()[0]
    landing=first(base,producer)
    check(landing=='cf0ae10e5fce4cdfac7a05fdec9fe483ba024f79','landing')
    check(git('rev-parse',consumer+'^')==donor and git('merge-base',consumer,landing)==consumer,'lineage')
    check(not git('ls-tree',landing+'^1','--',producer),'earlier introduction')
    for rev in [consumer,landing]:
        events=git('show',rev+':'+core+'events.rs')
        check(all(s in events for s in ['use crate::build::build_info;','let info = build_info();',
              'sha: info.sha.to_string()', 'dirty: info.dirty']),'use')
    proposed=result['proposal']
    print('Integration',landing,'tree match',tree(landing)==proposed['tree'])
    for line in proposed['stats']:
        added,deleted,p=line.split('\t')
        blob=git('rev-parse',landing+':'+p)
        # Check every line's origin, not just whether the commit is an ancestor.
        blame=git('blame','--line-porcelain',landing,'--',p)
        original=git('show',donor+':'+p).splitlines()
        retained=re.findall('^'+donor+r' (\d+) (\d+)(?: \d+)?$',blame,re.M)
        landed=git('show',landing+':'+p).splitlines()
        check(len(retained)==int(added) and all(original[int(i)-1]==landed[int(j)-1]
             for i,j in retained),'attribution '+p)
        print(p,'retained',len(retained),'of',added,'exact blob',blob==proposed['blobs'][p],blob)
    for rev in [donor,landing]:
        body=git('show',rev+':'+producer)
        check('VEPO_BUILD_SHA' not in body and 'VEPO_BUILD_DIRTY' not in body and
              '--short=7' in body and 'format!("{pkg_version} (unknown)")' in body,'overrides')
    print('Consumer',consumer,'reads the shared identity. Overrides absent at integration.')
    neg=first(base1,mcp)
    check(neg=='c130e1a44d80e122a01118b7ef46372ea241265a','negative')
    check(git('rev-parse',neg+'^2') in [v['tip'] for v in result['mcp'] if v['create']],'near miss landed')
    body=git('show',neg+':'+mcp)
    check('or_else(|_| VepoStore::init(repo_root))' in body and
          re.search(r'"vepo_delta_create" => \{\s+let store = ensure_writable_store',body),'negative changed')
    print('MCP near miss',neg,'landed with implicit initialization still present.')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Rerun without -O')
    result=preflight()
    print('Lock, ranking and controls reproduced using historical prefix only.')
    outcomes(result)
