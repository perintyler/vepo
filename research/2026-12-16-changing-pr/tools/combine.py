from pathlib import Path
import subprocess,os,sys
S=Path(sys.argv[1])
for n in ('L','W','C'):
    for p in sorted(x.relative_to(S/'B') for x in (S/'B').rglob('*') if x.is_file()):
        g,a,b=(S/f/p for f in ('G',n,'B'))
        if not g.exists() or a.read_bytes()==g.read_bytes() or b.read_bytes()==g.read_bytes(): continue
        result=subprocess.run(['git','merge-file','-p','--diff3','-L',n,'-L','G','-L','B',str(a),str(g),str(b)],stdout=subprocess.PIPE)
        print(n,p,result.returncode,'conflicts')
        lines=result.stdout.decode().splitlines()
        for i,line in enumerate(lines):
            if line.startswith('<<<<<<< '):
                end=lines.index('>>>>>>> B',i)
                print(' ',i+1,'..',end+1, 'near',lines[max(0,i-2):i], 'examples', [s[:100] for s in lines[i:end] if s.strip().startswith(('pub ','fn ','mod ','use ','impl '))][:7])
