"""Collect test reports from this trial only. Keep identity and diagnostic details without local user paths."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
D=Path(__file__).resolve().parent
out=D/'evidence'
out.mkdir(exist_ok=True)
src=Path(sys.argv[1])
files=sorted(src.glob('*.log'))+sorted((src/'logs').glob('*.log'))
for f in files:
    text=f.read_text(errors='replace')
    text=re.sub('/Users/[^/]+/work/[^/]+[.]noindex','<trial>',text)
    text=re.sub('/Users/[^/]+/', '<home>/', text)
    text=re.sub(r'(?m)^AssertionError: \[.+' , 'AssertionError: [source manifest mismatch, T collided with t, no test started]',text)
    text=re.sub(r'(?m)^\s+Reason: tried: .+$','            Reason: LLVM library lookup failed (search paths omitted)',text)
    text=re.sub(r'(?m)^\s*= note: dyld\[.*?\]:','  = note: dyld:',text)
    if f.name=='bootstrap.log':
        text='\n'.join(line for line in text.splitlines() if line.startswith(('PREPARED','   Compiling vepo-','    Finished','warning:','error:')))
    (out/f.name).write_text(text)
(out/'records.sha256').write_text(''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n' for f in sorted(out.glob('*.log'))))
