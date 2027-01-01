"""Replay of the no-recovery action relation. Not a Tree-sitter runtime."""
from pathlib import Path
import ast,re,json,random,hashlib
from collections import Counter
from itertools import product
folder,=(Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4/src')
code=(folder/'parser.c').read_text()
assert hashlib.sha256(code.encode()).hexdigest()=='3e412fb341a5ccb20455b34a8e3c1068cc064bd044146255fd47442458f5d575'
def section(name):
    return code.split(' '+name+'[',1)[1].split(' = {',1)[1].split('\n};',1)[0]
def tables():
    ts={}
    for i,row in re.findall(r'^  \[(\d+)\] = \{(.*?)\n  \},',section('ts_parse_table'),re.M|re.S):
        ts[int(i)]={sym:int(n) for sym,n in re.findall(r'\[(\w+)\] = (?:ACTIONS|STATE)\((\d+)\)',row)}
    assert set(ts)==set(range(29))
    offsets={int(j):int(i) for i,j in re.findall(r'SMALL_STATE\((\d+)\)\] = (\d+)',section('ts_small_parse_table_map'))}
    small=re.split(r'^  \[(\d+)\] = ',section('ts_small_parse_table'),flags=re.M)
    for off,part in zip(small[1::2],small[2::2],strict=True):
        chunks=re.findall(r'(?:ACTIONS|STATE)\((\d+)\), (\d+),\n((?:      \w+,\n?)+)',part)
        assert len(chunks)==int(part.split(',')[0])
        size=1+sum(2+int(k) for _,k,_ in chunks)
        if int(off)!=max(offsets):assert offsets[int(off)+size]==offsets[int(off)]+1
        row={}
        for number,count,items in chunks:
            names=re.findall(r'\w+',items)
            assert len(names)==int(count)
            for s in names:
                assert s not in row
                row[s]=int(number)
        ts[offsets[int(off)]]=row
    assert set(ts)==set(range(1425))
    actions={}
    for line in section('ts_parse_actions').strip().splitlines():
        key,count=re.search(r'\[(\d+)\].*?count = (\d+)',line).groups()
        entries=re.findall(r'([A-Z_]+)\(([^)]*)\)',line)
        assert len(entries)==int(count)
        actions[int(key)]=[(op,arg.split(', ')) for op,arg in entries if op!='SHIFT_REPEAT']
    return ts,actions

ts,actions=tables()
def tokens(a,b):
    prefix='package p;var result = '
    src=prefix+''.join('+(' if x else 'f(' for x in a)+'0'+''.join(',)' if y else ' )' for y in b[::-1])+';'
    symbols={'f':'sym_identifier','+':'anon_sym_PLUS','(':'anon_sym_LPAREN',')':'anon_sym_RPAREN','0':'sym_int_literal',',':'anon_sym_COMMA',';':'anon_sym_SEMI'}
    return (['anon_sym_package','sym_identifier','anon_sym_SEMI','anon_sym_var','sym_identifier','anon_sym_EQ']+
            [symbols[c] for c in src[len(prefix):] if c!=' ']+['ts_builtin_sym_end'])

def parse(tokens,w,log=False):
    stacks={(1,)}
    for i,token in enumerate(tokens):
        live=list(stacks);done=set();stacks=set()
        while live:
            s=live.pop()
            if s in done:continue
            done.add(s)
            act=actions[ts[s[-1]].get(token,0)]
            if log:print(i,token,s,act)
            w['lookups']+=1;w['forks']+=int(len(act)>1)
            w['max_stacks']=max(w['max_stacks'],len(live)+len(stacks)+1)
            if not act:w['dead']+=1
            for op,args in act:
                w['actions']+=1;assert w['actions']<=200000
                if op=='SHIFT':stacks.add(s+(int(args[0]),))
                elif op=='REDUCE':
                    k=int(args[1]);p=s[:len(s)-k]
                    live.append(p+(ts[p[-1]][args[0]],))
                elif op=='ACCEPT_INPUT':
                    assert i+1==len(tokens)
                    return True
                else:raise ValueError(op)
        if not stacks:return False
    return False

def compare(A,B,d,w):
    hits=[];masks=[0]*d
    for j,b in enumerate(B):
        for i in range(d):
            w['post_tests']+=1
            if b>>i&1:masks[i]|=1<<j
    for a in A:
        clean=(1<<len(B))-1
        for i in range(d):
            w['bit_tests']+=1
            if a>>i&1:
                w['intersections']+=1
                clean&=~masks[i]
                if not clean:break
        hits.append(clean)
    for i,a in enumerate(A):
        for j,b in enumerate(B):
            w['packed_pairs']+=1
            assert (not a&b)==bool(hits[i]>>j&1)
    w['clean_pairs']+=sum(x.bit_count() for x in hits)
    w['rows']+=len(A)
    w['instances']+=1

def main():
    w=Counter()
    for d in range(1,5):
        v=list(product((0,1),repeat=d))
        for a in v:
            for b in v:
                out=parse(tokens(a,b),w)
                assert out==(not any(i and j for i,j in zip(a,b))),(a,b,out)
                w['yes' if out else 'no']+=1
        print(d,dict(w))
    r=random.Random(341219)
    total=Counter()
    for _ in range(300):
        h=r.randint(1,18);d=r.randint(1,13)
        def side():return [r.getrandbits(d) for _ in range(h)]
        compare(side(),side(),d,total)
    print('random',dict(total))
    for tag,A,B,d in [
        ('disjoint',list(range(64)),[x<<6 for x in range(64)],12),
        ('last',[(1<<12)+x for x in range(64)],[(1<<12)+(x<<6) for x in range(64)],13),
        ('first',[1+(x<<1) for x in range(64)],[1+(x<<7) for x in range(64)],13),
        ('tiny',[1],[0],10)]:
        w=Counter();compare(A,B,d,w);print(tag,dict(w))
if __name__=='__main__':main()

