from pathlib import Path
import contextlib,runpy,io,sys
here=Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    rows=runpy.run_path(str(here.parent/'lex9/classes.py'))['rows']
steps=[[tuple(map(int,s.split(b','))) for s in row.split(b';')[:-1]] for row in rows]
def label(q,c):
    k=q if q<165 else q+165
    if c==0:k+=165 if q<165 else 129
    return steps[c][k]
masks=[]; transitions=[]; data=[]
for q in range(294):
    groups={}
    for c in range(128):
        step,skip,mark,sym,ret=label(q,c)
        assert mark in (0,1) and ret==mark and (mark or sym==65535)
        assert step< (165 if q<165 else 129)
        if step==-1:assert not skip
        key=(label(q,c),c==10,c==0)
        groups[key]=groups.get(key,0)|(1<<c)
    row=[]
    for c in range(128):
        step,skip,mark,sym,ret=label(q,c)
        bits=groups[(label(q,c),c==10,c==0)]
        if bits not in masks:masks.append(bits)
        code=(step+1)*(-1 if skip else 1)
        action=0 if not mark else (1 if sym==1 else 2)
        item=code,masks.index(bits),action
        if row and row[-1][1:]==item:row.pop()
        row.append((c,)+item)
    if row not in transitions:transitions.append(row)
    data.append(transitions.index(row))
print('states',len(data),'rows',len(transitions),'ranges',sum(map(len,transitions)),'masks',len(masks))
assert len(masks)<256 and len(transitions)<256
for q in range(294):
    for c in range(128):
        hi,n,m,a=next(e for e in transitions[data[q]] if e[0]>=c)
        step,skip,mark,sym,ret=label(q,c)
        assert abs(n)-1==step and (n<0)==bool(skip) and a==(0 if not mark else (1 if sym==1 else 2))
        assert masks[m]>>c&1
        for b in range(128):
            assert bool(masks[m]>>b&1)==(label(q,c)==label(q,b) and (b==10)==(c==10) and (b==0)==(c==0))
with Path(sys.argv[1]).open('w') as f:
    print('// Generated from tree-sitter-go 0.23.4 parser.c (3e412fb341a5ccb20455b34a8e3c1068cc064bd044146255fd47442458f5d575).',file=f)
    print('// Index 0 encodes EOF. Each row uses inclusive upper endpoints, signed next state + 1',file=f)
    print('// (negative skips, zero stops), equality mask index, mark (0 none, 1 identifier, 2 other).',file=f)
    print('#[rustfmt::skip]\npub(super) static ROWS: [u8;294] = [',file=f)
    for k in range(0,len(data),20):print('    '+','.join(map(str,data[k:k+20]))+',',file=f)
    print('];\n#[rustfmt::skip]\npub(super) static MASKS: &[u128] = &[',file=f)
    for m in masks:print(f'    0x{m:032x},',file=f)
    print('];\n#[rustfmt::skip]\npub(super) static STEPS: &[&[(u8,i16,u8,u8)]] = &[',file=f)
    for row in transitions:print('    &['+','.join(str(e).replace(' ','') for e in row)+'],',file=f)
    print('];',file=f)
