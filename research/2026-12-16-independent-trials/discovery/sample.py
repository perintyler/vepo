"""Take an availability sample without opening any later commit subject or patch."""
import json
from pathlib import Path
import subprocess

def git(*args):
    return subprocess.check_output(['git', *args],text=True).strip()

def graph(refs):
    return [line.split() for line in git('rev-list','--timestamp','--parents',*refs).splitlines()]

def tips(graph, cutoff):
    visible={row[1]:row[2:] for row in graph if int(row[0])<=cutoff}
    parents={p for ps in visible.values() for p in ps}
    assert parents<=visible.keys()
    return sorted(visible.keys()-parents)

if __name__=='__main__':
    rows=graph(['--all'])
    trunk=git('rev-list','--first-parent','HEAD').splitlines()
    dates={r[1]:int(r[0]) for r in rows}
    modules={'01':'crates/vepo-cli/build.rs','03':'crates/vepo-project/src/save_guard.rs','07':'crates/vepo-core/src/recovery.rs'}
    events=git('log','--all','--format=%ct','--diff-filter=A','--',*modules.values()).splitlines()
    for t in sorted({int(x) for x in events if int(x)>1797299880}):
        base=next(c for c in trunk if dates[c]<=t)
        pool=tips(rows,t)
        paths=lambda c: git('ls-tree','--name-only',c,'--',*modules.values()).splitlines()
        absent=set(modules.values())-set(paths(base))
        available=absent.intersection({p for c in pool for p in paths(c)})
        if available:
            task=next(k for k,p in modules.items() if p in available)
            print(json.dumps(dict(task=task,cutoff=t,base=base,pool=pool),indent=2))
            break
    else:
        print('null')
