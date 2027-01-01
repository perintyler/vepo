"""Check recorded attempts. Run under Python 3 from a checkout containing draft #50."""
from pathlib import Path
import subprocess as sp,re,hashlib
D=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok: raise ValueError(msg)
src=sp.check_output(['git','show','7f0ad9d2aed32112f0d2e756b09ad1e5de0fa0c2:crates/vepo-cli/tests/workspace_switch.rs']).decode()
ws=set(re.findall(r'#\[test\]\nfn (\w+)\(',src))
reg={n for n in ws if n.startswith('switch_reconciliation_')}
need(len(ws)==18 and len(reg)==3,'unexpected draft test inventory')
split=(D/'evidence/split.txt').read_text()
trees={'control':'6fa616a0f0ccf862c3e11440cfa2449a18a24f05','first':re.search('^first (\\w+)',split,re.M)[1],'combined':'2214dc80ca6ee0c7182f06d815829cb2202ba0e1','moved':'e83375d0a91beeb7f19e5f3c36d90b9a35ea6217'}
for row in (D/'evidence/original-patches.sha256').read_text().splitlines():
    h,fn=row.split(maxsplit=1)
    need(hashlib.sha256((D/'solution'/Path(fn).name).read_bytes()).hexdigest()==h,fn)
for cell,sha in trees.items():
    txt=(D/'evidence'/(cell+'.log')).read_text()
    need('checked tree '+sha+' expected '+sha in txt and 'DONE '+cell in txt,cell)
    records=re.findall(r'^test (\S+) \.\.\. (\w+)',txt,re.M)
    if cell=='control':
        need(set(records)=={(i,'FAILED') for i in reg} and '0 passed; 3 failed; 0 ignored' in txt,cell)
        print('parent fails all 3 expected regressions')
        continue
    need('FMT_PASS' in txt and 'returned nonzero' not in txt,cell)
    need(txt.count('test result: ok.')==(3 if cell=='moved' else 2) and ' ignored;' in txt and not re.search('[1-9][0-9]* ignored;',txt),cell)
    need(all(s=='ok' for n,s in records),cell)
    names={n for n,s in records}
    rec={n for n in names if n.startswith('reconcile::')}
    pub={n for n in names if n.startswith('workspace_publication::')}
    need(names==ws|rec|pub and ws<=names and len(rec)>=5 and len(pub)==(7 if cell=='moved' else 0) and len(names)==len(records),cell)
    print(cell, 'workspace',len(ws),'reconciliation',len(rec),'publication',len(pub),'all passed')
pool=(D/'evidence/pool.log').read_text()
need('checked tree '+trees['combined'] in pool and '2 passed; 0 failed; 0 ignored' in pool and pool.count('test mac_skeleton::tests::pool_reconciliation_')==2,'pool')
print('combined also passes the two new pool cases')
