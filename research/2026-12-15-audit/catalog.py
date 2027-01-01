from pathlib import Path
import os,subprocess,collections,hashlib,re,csv
from urllib.parse import quote
H=Path.home()
A=Path(__file__).resolve().parent
R=A.parent
root=R.parent
def git(*args):return subprocess.check_output(['git','-C',str(root),*args])
def lines(*args):return git(*args).decode().splitlines()
files=collections.defaultdict(list)
def add(group,location,data,url):
    digest=hashlib.sha256(data).hexdigest()
    title=next((s.lstrip('# ').strip() for s in data.decode(errors='replace').splitlines() if s.startswith('# ')), '')
    files[digest].append((group,location,title[:120],url))
def report(f):
    return f.lower().endswith(('.md','.html','.rst','.markdown')) or bool(re.search(r'(?i)(notes|status|readme|report|review|summary|findings|recap|handoff|plan|ideas|results)\.txt$',f))
def scan(group,p):
    if p.is_symlink() or not p.exists():return
    def visit(f):
        if not f.is_symlink() and report(f.name) and f not in (R/'README.md',) and f.is_file():
            add(group,'~/'+str(f.relative_to(H)),f.read_bytes(),quote(os.path.relpath(f,A)))
    if p.is_file():visit(p)
    for d,ds,fs in os.walk(p):
        ds[:]=sorted(s for s in ds if s not in ('.git','.vepo','.claude','__pycache__','.venv','node_modules','venv','vendor','target',A.name))
        for f in sorted(fs):visit(Path(d)/f)
scan('Research',R)
refs=['origin/main']+lines('for-each-ref','--format=%(refname:short)','refs/heads/bench','refs/heads/research','refs/remotes/origin/bench','refs/remotes/origin/research')
with (A/'refs.tsv').open('w') as out:
    for ref in refs:
        sha=lines('rev-parse',ref)[0]
        print(ref,sha,sep='\t',file=out)
        names=lines('ls-tree','-r','--name-only',sha) if ref=='origin/main' else lines('diff','--name-only','--diff-filter=ACMR','origin/main...'+sha)
        for f in sorted(names):
            if report(f) and ('/' not in f or f.startswith(('research/','docs/'))):
                add('Upstream' if ref=='origin/main' else 'Branches',ref+'@'+sha[:7]+':'+f,git('show',sha+':'+f),'https://github.com/perintyler/vepo/blob/'+sha+'/'+quote(f))
for p in sorted((H/'Desktop').iterdir()):
    if 'vepo' in p.name.lower():scan('Desktop',p)
for w in lines('worktree','list','--porcelain'):
    if w.startswith('worktree ') and Path(w[9:])!=root:scan('Worktrees',Path(w[9:])/'research')
for p in [H/'.vepo/vepo',H/'.vepo/slots.noindex/vepo']:
    for s in sorted(p.glob('slot-*/research')):scan('Slots',s)
with (A/'inventory.tsv').open('w') as out:
    w=csv.writer(out,delimiter='\t',lineterminator='\n')
    w.writerow(['sha256','area','path','first heading','link'])
    for digest,locs in files.items():
        for x in locs:w.writerow([digest,*x])
n=sum(map(len,files.values()))
print(n,len(files),collections.Counter(v[0][0] for v in files.values()))
with (A/'CATALOG.md').open('w') as out:
    def write(s):print(s,file=out)
    write('# Research catalog · 15 December 2026\n\n[Review](REVIEW.md) · [All locations and SHA-256 hashes](inventory.tsv) · [Branch pins](refs.tsv)\n')
    write(f'{n} report locations, {len(files)} distinct file contents. Only identical bytes collapse. A copy count includes checkouts, archives and branch references. It measures duplication, never independent replication. Links to older Slots and local-only Git commits may expire. For a local commit use its full ID from the branch pins with \x60git show <id>:<path>\x60.\n')
    write('Scope includes Markdown, HTML, reStructuredText and report-named text files in primary research, Vepo-named Desktop items, research folders in registered worktrees and local Vepo Slots. Git coverage includes upstream root and docs plus research and changed reports on local and remote-tracking bench and research branches. Excludes build and dependency directories, this audit, raw ledgers, code and general logs. Some entries are copied project documentation or generated reports. A listing implies discovery, not individual validation.\n')
    for g in ['Research','Upstream','Branches','Desktop','Worktrees','Slots']:
        rows=sorted((v[0][1],v) for v in files.values() if v[0][0]==g)
        if not rows:continue
        write(f'## {g} · {len(rows)} distinct files first seen here\n')
        for loc,v in rows:
            name=loc.replace('~/repos/vepo/research/','').replace('~/Desktop/','')
            write(f'- [\x60{name}\x60]({v[0][-1]})'+(f' · {len(v)} locations' if len(v)>1 else ''))
        write('')

