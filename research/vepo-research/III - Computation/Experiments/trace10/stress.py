import replay as r, tempfile,subprocess
from pathlib import Path
s=(r.here/'driver.c').read_text()
a='    if(eof){assert(off==len);return;}'
assert s.count(a)==1
s=s.replace(a,'    event(off,state,ch,eof);\n'+a)
s=s[:s.index('static void add(')]+s[s.index('static void add('):s.index('static int admits(')]
with tempfile.TemporaryDirectory() as t:
    tmp=Path(t)
    s=s.replace('void record_go(', (r.here/'stress.c').read_text().split('// MAIN')[0]+'\nvoid record_go(')
    (tmp/'driver.c').write_text(s+(r.here/'stress.c').read_text().split('// MAIN')[1])
    r.here=tmp
    subprocess.run([r.build(tmp)],input=r.encoded(),check=True)
