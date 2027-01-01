"""Replay both frozen retrievals. Read-only Git. No refs or later revisions needed."""
import json, re
from pathlib import Path
from sample import git, graph, tips

here = Path(__file__).resolve().parent
base1 = '441bdc3f7c2a9e0fad6b3fcdd6ea9f88ed04a395'
pool1 = (here/'frontier.txt').read_text().splitlines()
manifest = json.loads((here/'sample.json').read_text())
base, pool = manifest['base'], manifest['pool']
plan_dir = 'planning/adr-0001-dogfood-reliability/items/'
cli = 'crates/vepo-cli/'
core = 'crates/vepo-core/src/'
mcp = 'crates/vepo-mcp/src/lib.rs'
setup = cli+'src/setup.rs'
entry = cli+'src/main.rs'
producer = cli+'build.rs'
shared = core+'build.rs'
override = ['VEPO_BUILD_SHA','VEPO_BUILD_DIRTY']

def validate(b, p, deadline):
    rows = graph([b,*p])
    assert max(int(r[0]) for r in rows) <= deadline
    assert tips(rows,deadline)==p and b not in p
    assert git('rev-list','--first-parent',b,'-1') == b
    return len(rows)

def paths(rev):
    return re.findall(r'`([^`]+)`', next(line for line in
        git('show',rev+':'+plan_dir+'dog-01.md').splitlines() if 'May touch:' in line))

def changed(a,c,*files):
    return git('diff','--no-ext-diff','--no-textconv','--no-renames','--name-only',a,c,'--',*files).splitlines()

def lines(a,c,*files):
    diff = git('diff','--no-ext-diff','--no-textconv','--no-renames','-U0',a,c,'--',*files)
    return '\n'.join(line[1:] for line in diff.splitlines()
                    if line.startswith(('+','-')) and not line.startswith(('+++','---')))

def tree(c):
    return git('rev-parse',c+'^{tree}')

def report():
    r = {'first_commits':validate(base1,pool1,1797299880),
         'second_commits':validate(base,pool,manifest['cutoff'])}
    first = []
    for c in pool1:
        a = git('merge-base',base1,c)
        hits = changed(a,c,setup,mcp)
        delta = lines(a,c,setup,mcp)
        first.append(dict(tip=c,overlap=len(hits),create='vepo_delta_create' in delta,
                          helper='ensure_writable_store' in delta,
                          parser_change='Mcp' in lines(a,c,entry)))
    r['mcp'] = sorted(first,key=lambda v:(-v['overlap'],v['tip']))
    assert not any(v['helper'] or v['parser_change'] for v in first)
    assert not any(v['overlap']==2 or v['create'] for v in first if not v['create'])
    old = paths(next(c for c in pool1 if c.startswith('3607cb37')))
    new = paths(next(c for c in pool if c.startswith('98da83c')))
    assert len(old)==5 and len(new)==8
    second = []
    for c in pool:
        a = git('merge-base',base,c)
        files = changed(a,c)
        parent = git('rev-parse',c+'^')
        patch = changed(parent,c)
        delta = lines(a,c,'crates','scripts/dogfood-install.sh')
        code = lines(parent,c,producer,entry,shared)
        body = git('show',c+':'+producer) if producer in patch else ''
        second.append(dict(tip=c,tree=tree(c),parent=parent,base_tree=tree(parent)==tree(base),
            direct=parent==base, old_overlap=len(set(files)&set(old)),
            new_overlap=len(set(files)&set(new)),literal=[w for w in override if w in delta],
            producer=bool(body),overrides=[w for w in override if w in body],
            short_sha='--short=7' in body, version='version = env!("VEPO_BUILD_VERSION")' in code,
            core='pub struct BuildInfo' in code,format_test='fn format_version_handles' in code,
            cli_test=cli+'tests/build_identity.rs' in files,
            installer='scripts/dogfood-install.sh' in files,patch_size=len(patch)))
    def score(v):
        return (-(v['producer'] and v['version'] and v['format_test']),
                -len(v['overrides']), -v['base_tree'], -v['direct'], v['patch_size'], v['tip'])
    ordered = sorted(second,key=score)
    winner = ordered[0]
    assert winner['direct'] and winner['producer'] and winner['version'] and winner['format_test']
    assert not any(v['overrides'] or v['installer'] or v['cli_test'] for v in second)
    others = [v for v in second if v['tree']!=winner['tree']]
    assert len(others)==5 and not any(v['producer'] or v['version'] for v in others)
    r['identity'] = ordered
    w = winner['tip']
    r['proposal'] = dict(tree=tree(w),stats=git('diff','--numstat',base,w).splitlines(),
        blobs={p:git('rev-parse',w+':'+p) for p in changed(base,w)})
    return r

if __name__=='__main__':
    print(json.dumps(report(),indent=2))
