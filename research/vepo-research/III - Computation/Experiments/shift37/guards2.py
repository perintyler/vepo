from pathlib import Path
from itertools import product
import re,sys,hashlib
src=Path(sys.argv[1])
for line in Path('locked.sha').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256((src/name).read_bytes()).hexdigest()==digest
go=(src/'tree-sitter-go-0.23.4/src/parser.c').read_text()
modes=re.findall(r'^  \[(\d+)\] = \{\.lex_state = (\d+)\},',go,re.M)
assert len(modes)==1425 and max(int(s) for _,s in modes)<165
assert go.count('RECOVER()')==1 and go.count('ACCEPT_INPUT()')==1
parse=go.split(' ts_parse_table[')[1].split(' ts_parse_actions[')[0]
tail=parse.split('  [1] = {',1)[1]
assert 'ACTIONS(1)' not in tail
assert tail.count('ACTIONS(2906)')==1
assert tail.count('= STATE(1363)')==1 and '[sym_source_file] = STATE(1363)' in tail
assert not re.search(r'\bSHIFT(?:_REPEAT)?\((?:0|1|1363)\)',go)
assert '[sym_comment] = ACTIONS(3)' in tail.split('  [2] = {')[0]
assert '  [SMALL_STATE(1363)] = 60924,' in tail
assert 'ACTIONS(2906), 1,\n      ts_builtin_sym_end' in tail.split('  [60924] =')[1].split('  [60931] =')[0]
print('source checks',len(modes),max(int(s) for _,s in modes))
# Path bits count ordinary or null edges, with an implicit leading extra.
# Unique abstract states except at both ends of that extra.
def summary(paths):
    records=[]
    for i in range(2+max(map(len,paths))):
        for j,p in enumerate(paths):
            if i>len(p)+1:continue
            depth=sum(p[:i])
            state=(j,i) if i<len(p) else 'initial'
            duplicate=False
            for d,s,origin in reversed(records):
                if d<depth:break
                if d==depth and s==state:
                    duplicate=True
                    break
            if not duplicate:
                records.append((depth,state,i>len(p)))
    return records
remaining=1000
for n in (1,2,3):
    for sizes in product(range(1,9),repeat=n):
        if remaining<=0:raise SystemExit('too many paths')
        remaining-=1
        assert not any(x[2] for x in summary([(1,)*k for k in sizes]))
print('guarded path systems',1000-remaining)
for p,q in product(product((1,0),repeat=3),repeat=2):
    if remaining<=0:raise SystemExit('too many paths')
    remaining-=1
    s=summary([p,q])
    if any(x[2] for x in s):
        print('mixed extra alias',p,q,s)
        break
else:raise AssertionError
print('arithmetic cases',1000-remaining)
