"""Summarize only suites whose test harness produced a result."""
import sys,re,json
from pathlib import Path
log=Path(sys.argv[1]).read_text(errors="replace")
suite=None; rows=[]
for line in log.splitlines():
 if re.match(r'\s*(Running |Doc-tests )',line):
  suite=line.strip().split(' (')[0]
 m=re.match(r'test result: \S+ (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out',line)
 if m: rows.append([suite,*map(int,m.groups())]);suite=None
print(json.dumps(dict(suites=rows,totals=dict(zip(['passed','failed','ignored','measured','filtered'],map(sum,zip(*(r[1:] for r in rows))))),failures=re.findall(r"^thread .(syntax::[^' ]+). .*panicked",log,re.M),started_without_result=suite),indent=2))
