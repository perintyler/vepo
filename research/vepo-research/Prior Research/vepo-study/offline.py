"""From an unpacked research bundle, verify the archived comparisons without a Vepo store."""
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from collections import Counter
r=Path(__file__).resolve().parent
def read(path):
 return json.loads((r/path).read_bytes())
def run(*args):
 return subprocess.check_output([sys.executable,'-B',*args],cwd=r)
if not __debug__: raise SystemExit('Run with assertions enabled')
if (r/'SHA256SUMS').exists():
 for line in (r/'SHA256SUMS').read_text().splitlines():
  digest,name=line.split('  ',1)
  assert hashlib.sha256((r/name).read_bytes()).hexdigest()==digest,name
with tempfile.TemporaryDirectory() as d:
 s,g=Path(d)/'summary.json',Path(d)/'graph.json'
 run('independence/measure.py','analyze','independence/capture.json','--summary',s,'--graph',g)
 assert read(s)==read('independence/summary.json') and read(g)==read('independence/graph.json')
 assert len(read(g)['edges'])==496
print('Contribution graph and retained operations verified.')
a,b=[read('space/'+k+'/evidence.json') for k in ('run-03','final')]
strict=read('space/strict/evidence.json')
assert a['summary']==b['summary']==strict['summary']
for run_record in (a,b,strict):
 samples=run_record['bounded_experiment_rows']
 assert len(samples)==len({x['mask'] for x in samples})==37
 for entry in samples:
  expected=entry['outcome'] if entry['outcome'] in ('pass','fail') else 'inconclusive'
  assert entry['check_outcome']==expected
rows=lambda x:[(r['mask'],r['facts'],r['outcome']) for r in x['oracle_rows']]
assert rows(a)==rows(b)==rows(strict) and len(rows(a))==256
assert Counter(r[2] for r in rows(a))=={"pass":90,"fail":76,"unknown":26,"conflict":64}
assert json.loads(run('choose/replay.py'))==read('choose/evidence.json')
assert run('choose/check_separator.py').strip()==(r/'choose/separator.log').read_bytes().strip()
print('Exhaustive compositions, search replay and separator calculations verified.')
modules=[p.relative_to(r/'width') for p in sorted((r/'width').glob('t?/*.py'))]
output=subprocess.check_output([sys.executable,'-B','validator.py',*modules],cwd=r/'width')
assert output.splitlines()==(r/'width/results.jsonl').read_bytes().splitlines()
assert json.loads(run('observe.py'))==read('graphs.json')
assert json.loads(run('study.py'))==read('study.json')
graphs=read('graphs.json')
assert [graphs[k]['costs']['four-implementations']['calls'] for k in ('count0','countchecked','countverified','countchild','countunion')]==[168,128,116,88,76]
assert (r/'final-stream.jsonl').read_bytes()==(r/'replay/report.jsonl').read_bytes()
for name in ('checked','verified','union'):
 receipt=read(name+'.oracle')
 assert receipt['status']=='pass' and receipt['rows']==83 and receipt['requests']==35
print('All width submissions, outcomes, operation counts, forecast and archived validation receipts verified.')
