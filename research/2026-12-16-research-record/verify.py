"""Check the private archive using Python 3.9+. No external commands or network."""
from pathlib import Path
from urllib.parse import unquote
import hashlib, re, sys
d=Path(__file__).resolve().parent
r=d.parent
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(root,manifest):
    failure=[]
    lines=manifest.read_text().splitlines()
    for line in lines:
        h,name=line.split(None,1)
        p=root/name
        if not p.is_file() or digest(p)!=h: failure.append(name)
    if failure:raise SystemExit('Missing or changed files: '+str(failure))
    return len(lines)
a=d/'track-a/research/2026-12-15-architecture-review'
print('Verified Track A manifest',verify(a,a/'SHA256SUMS'))
def included(p):
    return p.is_file() and not p.is_symlink() and p!=d/'SHA256SUMS' and not set(p.parts)&{'.DS_Store','__pycache__'} and p.suffix!='.pyc'
files=[r/'VEPO-PROJECT-ROADMAP.md']+[p for p in sorted(r.glob('2026-12-16-*/**/*')) if included(p)]
broken=[]
seen=0
for f in [r/'README.md']+files:
    if f.suffix!='.md' or f.name=='VEPO-PROJECT-ROADMAP.md' or set(f.parts)&{'historical','original-text'}:continue
    for item in re.findall(r'\]\(([^)\n]+)\)',f.read_text()):
        if item.startswith(('http:', 'https:','#','mailto:')) or ' ' in item:continue
        target=Path(unquote(item.split('#')[0].removeprefix('file://')))
        if sys.argv[1:]==['--create'] and f.parent/target==d/'SHA256SUMS':continue
        if not (f.parent/target).exists():broken.append((str(f.relative_to(r)),str(target)))
        seen+=1
if broken:raise SystemExit('Broken local links: '+str(broken))
print('Local Markdown file targets checked',seen)
manifest=d/'SHA256SUMS'
if sys.argv[1:]==['--create']:
    with manifest.open('x') as out:
        for p in files: print(digest(p),p.relative_to(r),sep='  ',file=out)
print('Verified December 16 inventory',verify(r,manifest))
