"""Generate local-only PR #26126 slice reader. Inputs are Git objects, never the working tree."""
from pathlib import Path
import sys,os,re,json,hashlib,subprocess,tempfile,html
from collections import defaultdict
cache=Path(sys.argv[1])
sys.path.insert(0,str(cache/'deps'))
from pygments.lexers import get_lexer_by_name
from pygments.token import Token
from pygments import lex
here=Path(__file__).resolve().parent
def load(dir,name):
    return json.loads((here.parent/('2026-12-16-'+dir)/name).read_text())
p=load('core-26126','plan.json')
g=load('auto-decomposition','main-inputs.json')
issues=load('core-26126','routing.json')
B,H=p['base'],p['head']
files=p['paths']
ids={f['path']:i for i,f in enumerate(files)}
def git(*args,data=None):
    return subprocess.check_output(['git',*args],input=data)
def get(*args,**kw):return git(*args,**kw).decode().strip()
def check(v):
    if not v: raise ValueError('Unexpected #26126 revision or slice data')
check(os.environ['GIT_DIR'].endswith('/store.git') and len(files)==176 and g['head']==H and g['base']==B)
E=get('rev-parse',H+'^')
check(E=='0a1b997683c0c8a6a62b6c40bbd69f10fb5b8af1')
D=['diff','--no-color','--no-ext-diff','--no-textconv','--no-renames','--diff-algorithm=myers']
blocked=set(g['blocked'])
check(len(blocked)==12 and set(g['files'])==set(ids))
for path in ids:
    if path not in blocked:
        check(path.startswith(('app/','lib/','test/')) and Path(path).suffix in ('.rb','.vue','.ts','.py','.erb'))
def entries(rev):
    out=git('ls-tree','-r','-z',rev,'--',*ids)
    return {path:meta.split()[2] for row in out.decode().split('\0') if row for meta,path in [row.split('\t',1)]}
start,mid,end=map(entries,[B,E,H])
check({ids[k] for k in ids if mid.get(k)!=end.get(k)}=={71,112,113,114,161,175})
for k in ids:
    check([start.get(k,'0'*40),end.get(k,'0'*40)]==g['files'][k][2:4])
# Rebuild the mount model's intermediate blob using only the first hunk, in the private index.
m=files[10]['path']
patch=git(*D,'-U3',B,H,'--',m)
pos=[x.start() for x in re.finditer(b'^@@ ',patch,re.M)]
check(len(pos)==2)
git('read-tree',B)
git('apply','--cached','--whitespace=nowarn','-',data=re.sub(b'^index .*?\n',b'',patch[:pos[1]],flags=re.M))
partial=get('rev-parse',':'+m)
empty=get('hash-object','-w','--stdin',data=b'')
plain={empty:[]}
syntax={empty:[]}
classes=[(Token.Comment,'co'),(Token.Literal.String,'st'),(Token.Keyword,'kw'),(Token.Name.Function,'fn'),(Token.Name.Class,'ty'),(Token.Name.Namespace,'ty'),(Token.Name.Constant,'ty'),(Token.Name.Builtin,'kw'),(Token.Literal.Number,'nu'),(Token.Name.Decorator,'ty'),(Token.Name.Tag,'kw')]
def read(oid,path):
    check(path not in blocked)
    if oid not in plain:
        data=git('cat-file','blob',oid)
        check(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid)
        text=data.decode()
        check('\0' not in text and '\r' not in text)
        lang={'.rb':'ruby','.ts':'typescript','.vue':'vue','.py':'python','.erb':'erb'}[Path(path).suffix]
        lexer=get_lexer_by_name(lang,stripnl=False,ensurenl=False,stripall=False)
        lines=['']
        for t,v in lex(text,lexer):
            style=next((s for k,s in classes if t in k),'')
            for n,part in enumerate(v.split('\n')):
                if n: lines.append('')
                if part:
                    token=html.escape(part,quote=False)
                    lines[-1]+=f'<span class="{style}">{token}</span>' if style else token
        if text.endswith('\n'):lines.pop()
        raw=text.removesuffix('\n').split('\n')
        check(raw==[html.unescape(re.sub('<[^>]+>','',l)) for l in lines])
        syntax[oid]=lines
        plain[oid]=raw
    return plain[oid]
def comparison(a,b,path):
    left,right=read(a,path),read(b,path)
    hunks=[]
    for line in git(*D,'-U0',a,b).decode().splitlines():
        if not line.startswith('@@ '):continue
        h=re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',line)
        x,n,y,k=[int(i or '1') for i in h.groups()]
        hunks.append([x-int(n>0),n,y-int(k>0),k])
    i=j=0
    for x,n,y,k in hunks:
        check(left[i:x]==right[j:y])
        i=x+n;j=y+k
    check(left[i:]==right[j:])
    return dict(a=a,b=b,h=hunks,add=sum(z[3] for z in hunks),delete=sum(z[1] for z in hunks))
views={}
for i,f in enumerate(files):
    path=f['path']
    f['blocked']=path in blocked
    f['pair']=None
    f['links']=[]
    f['threads']=[c['id'] for c in issues if c['path']==path]
    if f['blocked']:continue
    a,b=start.get(path,empty),end.get(path,empty)
    v=views[str(i)]=comparison(a,b,path)
    check((v['add'],v['delete'])==(f['add'],f['delete']))
    if len(f['owners'])>1:
        c=partial if i==10 else mid[path]
        for s,l,r in zip(f['owners'],[a,c],[c,b]):
            views[f'{s}-{i}']=comparison(l,r,path)
    if i in {112,113}:check(mid[path]==a)
for s in p['slices']:
    for key in ('add','delete'):
        check(sum(views.get(s['id']+'-'+str(i),files[i])[key] for i in s['files'])==s[key])
# Compare the earlier reading assignment with the next observed Iceberg update.
history=load('review-handoff','watch.json')
intro=history['scope_events'][0]['commit']
recheck=history['iceberg_workflow_and_test_updates'][0]['next_observed_revision']
observed=entries(recheck)
baseline=entries(intro)
for i in [114,175]:
    path=files[i]['path']
    check(mid[path]==observed[path])
    views[f'ice-{i}']=comparison(start[path],baseline[path],path)
    views[f'recheck-{i}']=comparison(baseline[path],observed[path],path)
check(sum(views[f'recheck-{i}']['add']+views[f'recheck-{i}']['delete'] for i in [114,175])==43)
for a,b in g['matching']:
    if a in ids and b in ids:
        files[ids[a]]['pair']=ids[b]
        files[ids[b]]['pair']=ids[a]
refs=defaultdict(set)
for a,_,b,sym,side,_ in g['refs']:
    if side=='+' and a not in blocked and b not in blocked:
        refs[ids[a],ids[b]].add(sym)
for (a,b),names in refs.items():
    for orig,target,kind in [(a,b,'Uses'),(b,a,'Used by')]:
        if files[orig]['pair']==target:continue
        txt=plain[views[str(target)]['b']]
        line=next((i for i,l in enumerate(txt,1) if any(n in l for n in names)),1)
        files[orig]['links'].append([target,kind,sorted(names),line])
# Use bytes from verified revisions, without exposing any code in research/.
bundle=dict(base=B,head=H,early=E,files=files,slices=p['slices'],views=views,lines=syntax)
def dump(path,body):
    with tempfile.NamedTemporaryFile(mode='w',dir=cache,delete=False) as tmp:
        tmp.write(body)
    os.replace(tmp.name,cache/path)
dump('source.json',json.dumps(bundle,ensure_ascii=False,separators=(',',':')))
print('Verified',len(views),'diffs for',len(files)-len(blocked),'paths and',len(p['slices']),'slices.',len(blocked),'paths metadata only.')
if (here/'reader.html').exists():
    import assemble
    assemble.render(cache)
