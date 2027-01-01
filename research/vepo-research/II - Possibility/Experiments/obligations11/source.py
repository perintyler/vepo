"""Contract on exact LF records. All source data is inert."""
import json,hashlib,re
from pathlib import Path
from collections import defaultdict,Counter
from difflib import SequenceMatcher
from itertools import combinations
from acquire import pins

decl=re.compile(rb'\bfn[ \t]+([a-zA-Z_]\w*)[ \t]*\(')
call=re.compile(rb'\b([a-zA-Z_]\w*)[ \t]*\(')

def scan(line):
    heads={m.start(1) for m in decl.finditer(line)}
    for m in call.finditer(line):
        yield m.group(1),m.start(1) in heads

def lines(b):
    a=b.split(b'\n')
    return [x+b'\n' for x in a[:-1]]+([a[-1]] if a[-1] else [])

def fetch(index,root,ref):
    files={}
    for path,h in sorted(index[ref].items()):
        b=(Path(root)/h).read_bytes()
        assert hashlib.sha256(b).hexdigest()==h
        files[path]=b
    return files

def make(old,new,whole=False):
    blocks=[]
    gains=[]
    for p in sorted(old.keys()|new.keys()):
        a,b=lines(old.get(p,b'')),lines(new.get(p,b''))
        if a==b:
            blocks.append((p,0,a))
            continue
        ops=[('replace',0,len(a),0,len(b))] if whole else SequenceMatcher(None,a,b).get_opcodes()
        prev=None
        for tag,i,j,k,l in ops:
            if tag=='equal':
                blocks.append((p,0,a[i:j]))
            else:
                assert prev in (None,'equal')
                count=lambda seq:sum(bool(x.strip()) for x in seq)
                gains.append(count(b[k:l])-count(a[i:j]))
                v=len(gains)
                blocks.extend([(p,-v,a[i:j]),(p,v,b[k:l])])
            prev=tag
    assert len(gains)<=8000
    return blocks,gains

def active(v,mask):
    return v==0 or bool(mask & (1<<(abs(v)-1)))==(v>0)

def assemble(blocks,mask):
    out=defaultdict(list)
    for p,v,rows in blocks:
        if active(v,mask):
            out[p].extend(rows)
    return {p:b''.join(seq) for p,seq in out.items() if seq}

def discover(blocks):
    counts=Counter()
    defs=defaultdict(list)
    for p,v,rows in blocks:
        counts['records']+=len(rows)
        for row in rows:
            counts['bytes']+=len(row)
            for m in decl.finditer(row):
                defs[m.group(1)].append((p,row,v))
                counts['declarations']+=1
    defs={n:sites for n,sites in defs.items() if all(sum(v*s>=0 for _,_,v in sites)<=1 for s in (1,-1))}
    counts['names']=len(defs)
    uses=defaultdict(set)
    for p,v,rows in blocks:
        for row in rows:
            for n,head in scan(row):
                if head:
                    continue
                counts['calls']+=1
                if n in defs:
                    uses[n,p,row].add(v)
                    counts['tracked']+=1
    rules=set()
    def add(*clause):
        counts['candidates']+=1
        if 0 in clause or any(-v in clause for v in clause):
            counts['tautology']+=1
            return
        rules.add(tuple(sorted(set(clause))))
        assert len(rules)<=100000
    for sites in defs.values():
        for (_,_,u),(_,_,v) in combinations(sites,2):
            add(-u,-v)
    for (n,p,row),guards in uses.items():
        sigs=set()
        for s in (1,-1):
            if any(s*v>=0 for v in guards):
                seen={(q,x) for q,x,u in defs[n] if s*u>=0}
                if not seen:
                    counts['exempt']+=1
                    break
                sigs.update(seen)
        else:
            eligible=[u for q,x,u in defs[n] if (q,x) in sigs]
            for v in guards:
                if 0 in eligible:
                    counts['tautology']+=1
                    counts['candidates']+=1
                elif v==0:
                    # In this position 0 is a true antecedent, not a true disjunct.
                    add(*eligible)
                else:
                    add(-v,*eligible)
    for c in rules:
        assert 0<min(map(abs,c)) and min(c)<0<max(c) and len(c)<=3,c
        counts['arity'+str(len(c))]+=1
    return tuple(sorted(rules)),dict(counts)

def index_file(files):
    """Independent full projection on reconstructed files."""
    providers=defaultdict(list)
    demands=set()
    for p,buf in files.items():
        for line in re.findall(rb'[^\n]*\n|[^\n]+\Z',buf):
            declarations=list(decl.finditer(line))
            for m in declarations:
                providers[m[1]].append((p,line))
            for m in call.finditer(line):
                if all(d.start(1)!=m.start(1) for d in declarations):
                    demands.add((m[1],p,line))
    return providers,demands

def direct(old,new):
    a,b=index_file(old),index_file(new)
    names={n for n in a[0].keys()|b[0].keys() if max(len(a[0][n]),len(b[0][n]))==1}
    accept={}
    for key in a[1]|b[1]:
        n=key[0]
        if n not in names:
            continue
        matches=[p[n] for p,d in (a,b) if key in d]
        if all(matches):
            accept[key]=set().union(*matches)
    def check(files):
        p,d=index_file(files)
        if any(len(p[n])>1 for n in names):
            return False
        return all(set(p[key[0]])&accept[key] for key in d&accept.keys())
    return check
