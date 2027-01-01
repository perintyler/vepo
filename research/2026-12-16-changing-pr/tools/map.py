from pathlib import Path
import subprocess,re,sys
D=Path(__file__).resolve().parents[1]
draft=subprocess.check_output(['git','diff','--name-only','866f930d','7f0ad9d2'],text=True).splitlines()
print('edit','path','draft_touches','test_or_module_signal_not_execution',sep='\t')
for n in sys.argv[1:]:
    for block in (D/'inputs'/(n+'.patch')).read_text().split('diff --git ')[1:]:
        path=block.splitlines()[0].split(' b/')[-1]
        hints=re.findall(r'^[+-]\s*(?:fn \w+\(\)|mod \w+;|#\[test\])',block,re.M) if '/tests/' in path else []
        print(n,path,'yes' if path in draft else '-',','.join(h.strip() for h in hints),sep='\t')
