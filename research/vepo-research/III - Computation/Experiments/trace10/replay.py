from pathlib import Path
import os,hashlib,sys,struct,subprocess,runpy,contextlib,io,tempfile
here=Path(__file__).resolve().parent
reg=Path.home()/'.cargo/registry/src'
core,=reg.glob('*/tree-sitter-0.25.10')
go,=reg.glob('*/tree-sitter-go-0.23.4')
with contextlib.redirect_stdout(io.StringIO()):
    src=runpy.run_path(str(here.parent/'lex9/classes.py'))
rows=src['rows']
cols=[x.split(b';')[:-1] for x in rows]
def mask(i,c):
    k=i if i<165 else i+165
    return sum(1<<j for j in range(1,128) if cols[c][k]==cols[j][k] and (c==10)==(j==10))
def encoded():
    # For every machine state construct the partition of ASCII and tabulate
    # the inverse image of each observed transition. Newline is fixed.
    out=bytearray()
    for i in range(294):
        k=i if i<165 else i+165
        buckets={}
        for c in range(1,128):
            label=(cols[c][k],c==10)
            buckets[label]=buckets.get(label,0)|(1<<c)
        for c in range(128):
            out.extend(buckets.get((cols[c][k],c==10),0).to_bytes(16,'little'))
    return out
def canon(s):
    for group in [b'234567',b'89',b'ACDF',b'GHIJKLMNQRSTVWYZjqz',b'$@']:
        for c in group[1:]:s=s.replace(bytes([c]),group[:1])
    return s
def inputs():
    prefix='package p\n'+''.join('var Fixed%d = %d\n'%(i,i) for i in range(64))
    for family in ('global','identifier','decimal','comment','recover','octal'):
        seen={}
        yield family.encode()+b'\n'
        for i in range(64):
            bits=f'{i:06b}'
            end={
                'global':'var X'+bits.replace('0','G').replace('1','H')+' = 2\n',
                'identifier':f'var X{bits} = 2\n',
                'decimal':f'var X = 3{bits}\n',
                'comment':'// '+bits.replace('0','a').replace('1','*')+'\nvar X = 2\n',
                'recover':f'var X{bits} = 2\nfunc Bad( {{\n',
                'octal':'var X = 0'+bits.replace('0','7').replace('1','8')+'\n',
            }[family]
            s=(prefix+end).encode('ascii')
            anchor=seen.setdefault(canon(s),i)
            yield f'{len(s)} {anchor}\n'.encode()+s
def build(tmp):
    source=(go/'src/parser.c').read_text()
    start=source.index('static bool ts_lex(')
    split=source.index('static bool ts_lex_keywords(')
    pattern='  eof = lexer->eof(lexer);'
    assert source.count(pattern)==2
    def traced(s,base):
        return s.replace(pattern,pattern+f'\n  record_go(lexer, state+{base}, lookahead, eof);')
    (tmp/'go.c').write_text(source[:start]+'extern void record_go(const void *,int,int,int);\n'+traced(source[start:split],0)+traced(source[split:],165))
    out=tmp/'trace'
    # Calls to the generated lexer are instrumented only with passive counts and mask intersections.
    args=['cc','-std=gnu11','-O0','-I',go/'src','-I',core/'include','-I',core/'src',core/'src/lib.c',tmp/'go.c',here/'driver.c','-o',out]
    subprocess.run(args,check=True)
    return out
if __name__=='__main__':
    assert sys.byteorder=='little'
    table=encoded()
    assert len(table)==294*128*16
    for i in (0,12,152,165,293):
        for c in range(1,128):
            j=(i*128+c)*16
            assert int.from_bytes(table[j:j+16],'little')==mask(i,c)
    data=b''.join(inputs())
    print('table',len(table),hashlib.sha256(table).hexdigest(),'inputs',len(data),hashlib.sha256(data).hexdigest(),flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([build(Path(tmp))],input=table+data,check=True)
