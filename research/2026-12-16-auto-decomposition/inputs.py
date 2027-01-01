"""Private read-only analysis of two pinned diffs. No use of the Core checkout."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import os, re, subprocess

B='e2c362737e3991e885208ebed7c2bca7bc1f7880'
H='dcccfb395bcf3fc126175da29c32adb2be03b3f4'
P='1ddeabf60681aade66adb2854392212d4ade55c2'
S='e92efeda49d854dce24424e5269ebaedec6aa628'
OTHER=('09bb17571305ad5339693b24aaae523f4d708638','fb17290e5df6b5f537d85b1c5256c3c36d02b05b')
BLOCK=re.compile(r'(^|/)(config|\.github|deploy|fixtures?|\.env[^/]*)(/|$)|secret|credential|password|passwd|private.?key|token|\.enc$|\.pem$|\.key$',re.I)
def opaque(path):
    return bool(BLOCK.search(path) or Path(path).suffix not in {'.rb','.vue','.ts','.py','.erb'})
def test(path):
    return path.startswith(('test/','spec/')) or '/__tests__/' in path
def stem(path):
    return re.sub(r'(?:[._](?:integration_)?(?:spec|test))?$','', Path(path).stem).lower()
def canonical(path):
    return re.sub('^(app/|test/|spec/)','',str(Path(path).parent).replace('/__tests__',''))+'/'+stem(path)
def git(*args,data=None):
    assert os.getenv('GIT_DIR') and os.getenv('GIT_NO_LAZY_FETCH')=='1'
    return subprocess.check_output(['git','--no-lazy-fetch',*args],input=data)
def raw(base,head):
    out=git('diff','--raw','--no-abbrev','--no-renames','--no-ext-diff','-z',base,head).decode().split('\0')
    return {path:meta[1:].split() for meta,path in zip(out[::2],out[1::2])}
def content(path,oid):
    if opaque(path): raise ValueError("metadata only")
    return b'' if not oid.strip('0') else git('cat-file','blob',oid)

@dataclass
class Region:
    i:int
    j:int
    k:int
    l:int
    minus:str
    plus:str
    @property
    def mass(self):
        return self.j-self.i+self.l-self.k
    @property
    def span(self):
        return [self.i,self.j,self.k,self.l]
def regions(base,head,path):
    if opaque(path): raise ValueError("metadata only")
    patch=git('diff','--no-ext-diff','--no-textconv','--no-renames','--diff-algorithm=myers','-U0',base,head,'--',':(literal)'+path)
    result=[]
    for line in patch.decode().split('\n'):
        if line.startswith('@@ '):
            m,n=re.match(r'@@ -([\d,]+) \+([\d,]+) @@',line).groups()
            def span(x):
                start,size=map(int,x.split(',') if ',' in x else (x,1))
                start-=int(size>0)
                return start,start+size
            result.append(Region(*span(m),*span(n),'',''))
        elif result and line.startswith('+'):result[-1].plus+=line[1:]+'\n'
        elif result and line.startswith('-'):result[-1].minus+=line[1:]+'\n'
    return result

def history(base,head,paths):
    out=git('log','--reverse','--topo-order','--no-merges','--no-renames','--format=:%H','--name-only',base+'..'+head).decode()
    h=[]
    for line in out.splitlines():
        if line.startswith(':'):h.append(set())
        elif line in paths:h[-1].add(line)
    return h
def methods(text):
    return set(re.findall(r'^\s*def\s+(?:self\.)?([a-z][a-z_0-9]{6,}[?!]?)', text,re.M))
def types(text):
    return {s.split('::')[-1] for s in re.findall(r'^\s*(?:class|module)\s+([A-Z][\w:]*)', text,re.M)}
def tokens(text):
    text=re.sub(r'^\s*#.*$','',text,flags=re.M)
    return set(re.findall(r'\b[A-Z][A-Za-z0-9]{3,}\b|(?<=\.)[a-z][a-z_0-9]{6,}[?!]?',text))
def normalize(x):
    return re.sub('[^a-z0-9]','',x.lower())
class Case:
    def __init__(self,base,head):
        self.base,self.head=base,head
        self.files=raw(base,head)
        self.blocked=sorted(p for p in self.files if opaque(p))
        self.paths=sorted(set(self.files)-set(self.blocked))
        self.hist=history(base,head,set(self.paths))
        cut=len(self.hist)*2//3
        self.train,self.hold=self.hist[:cut],self.hist[cut:]
        self.hunks={p:regions(base,head,p) for p in self.paths}
        self.size={p:20+sum(r.mass for r in self.hunks.get(p,[])) for p in self.files}
        self.pairs=[]
        for t in self.paths:
            if test(t):
                match=[p for p in self.paths if not test(p) and stem(p)==stem(t)]
                exact=[p for p in match if canonical(p)==canonical(t)]
                if len(exact or match)==1:self.pairs.append(((exact or match)[0],t))
        self.refs=[]
        self.defs=defaultdict(dict)
        owners=defaultdict(set)
        for p in self.paths:
            if test(p) or not p.endswith('.rb'):continue
            old,new=[content(p,oid).decode() for oid in self.files[p][2:4]]
            for side,txt in [('-',old),('+',new)]:
                keys={k for k in methods(txt) if '_' in k and (k.startswith(('get_', 'set_', 'add_', 'create_', 'ensure_', 'delete_', 'update_', 'assign_', 'prepare_', 'run_', 'fetch_', 'assert_', 'record_', 'build_', 'start_', 'execute_', 'publish_', 'enqueue_', 'remove_', 'check_', 'perform_', 'generate_', 'refresh_', 'list_')) or k.endswith(('!', '?')))}|{k for k in types(txt) if normalize(k)==normalize(stem(p))}
                self.defs[p][side]=keys
                for k in keys:owners[k].add(p)
        # A changed use of a locally unambiguous definition. This is not resolution of a Ruby receiver.
        self.owner={k:next(iter(v)) for k,v in owners.items() if len(v)==1}
        for p in self.paths:
            if not p.endswith(('.rb','.erb')):continue
            for i,h in enumerate(self.hunks[p]):
                for side,txt,other in [('+',h.plus,h.minus),('-',h.minus,h.plus)]:
                    for key in sorted(tokens(txt)):
                        target=self.owner.get(key)
                        if not target or target==p or key not in self.defs[target][side]:continue
                        hard=key not in self.defs[target]['-' if side=='+' else '+'] and key not in tokens(other)
                        self.refs.append((p,i,target,key,side,hard))
        self.edges=sorted(set((p,q) for p,i,q,*_ in self.refs))
        self.arcs=sorted(set((q,p) if side=='+' else (p,q) for p,i,q,k,side,hard in self.refs if hard))
    def metadata(self):
        return dict(base=self.base,head=self.head,files=self.files,blocked=self.blocked,
                    effort=self.size,spans={p:[r.span for r in v] for p,v in self.hunks.items()},
                    matching=self.pairs,refs=self.refs,precedence=self.arcs,
                    commits=len(self.hist),held_out=len(self.hold))
