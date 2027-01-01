from lr2 import *
import sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='3e1c03abe71d6859f48db911d67c6d3598d05ed6d68166ecae1a1ed48df43682'
data=raw.decode()
rows=ast.literal_eval('['+data.split('294] = [')[1].split('];')[0]+']')
steps=[ast.literal_eval(s.strip()[1:-1]) for s in data.splitlines() if s.strip().startswith('&[(')]
lex={int(q):int(s) for q,s in re.findall(r'\[(\d+)\] = \{.lex_state = (\d+)\}',section('ts_lex_modes'))}
assert len(lex)==1425
machines=code.split('static bool ts_lex(')[1].split('static const TSLexMode')[0].split('static bool ts_lex_keywords(')
labels={}
for off,m in zip([0,165],machines):
    q=None
    for line in m.splitlines():
        if a:=re.search(r'^    case (\d+):',line):q=int(a[1])+off
        if a:=re.search(r'ACCEPT_TOKEN\((\w+)\)',line):
            assert q not in labels
            labels[q]=a[1]
obligations=set()
template=Path(__file__).with_name('close.py').read_text().replace('        while True:', '        obligations.add((s[-1],t))\n        while True:')
exec(compile(template,'close.py','exec'))
calls=Counter()
def run(q,word,after,kw=False):
    i=0;accepted=None;mark=None;start=0
    text=word+after
    while True:
        calls['visits']+=1
        assert calls['visits']<20000
        c=ord(text[i]) if i<len(text) else 0
        code,mask,accept=next((a,b,f) for hi,a,b,f in steps[rows[q]] if c<=hi)
        if accept:
            accepted=labels[q];mark=i
            assert (accepted=='sym_identifier')==(accept==1)
        if not code:break
        i+=int(c!=0)
        if code<0:start=i
        q=abs(code)-1+165*kw
    return accepted,start,mark,i
cases={'anon_sym_package':[('package',' ')],'sym_identifier':[(' p',';'),(' result',' ')],
       'anon_sym_SEMI':[(';','v'),(';','')],'anon_sym_var':[('var',' ')],
       'anon_sym_EQ':[(' =','0+')],
       'sym_int_literal':[('0','( ,;')],'anon_sym_PLUS':[('+','(')],
       'anon_sym_LPAREN':[('(','0+')],'anon_sym_RPAREN':[(')',' ,;'),(' )',' ,;')],
       'anon_sym_COMMA':[(',',')')],'ts_builtin_sym_end':[('','')]}
for s,t in sorted(obligations):
    for word,after in cases[t]:
        for b in after or ['']:
            sym,begin,end,i=run(lex[s],word,b)
            assert end==i==len(word) and begin==len(word)-len(word.lstrip()),(s,t,word,b,sym,begin,end,i)
            if sym=='sym_identifier':
                retry=run(165,word[begin:],b,True)
                if retry[0] and retry[2]==len(word)-begin:
                    assert ts[s].get(retry[0],0)
                    sym=retry[0]
            assert sym==t,(s,t,sym)
            calls['checks']+=1
print(len(obligations),sorted(obligations),dict(calls))
