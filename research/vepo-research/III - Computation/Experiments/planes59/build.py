from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
old=here.parent/'cost58'
for entry in (old/'evidence.sha').read_text().splitlines():
    digest,name=entry.split()
    assert hashlib.sha256((old/name).read_bytes()).hexdigest()==digest
exec((old/'build.py').read_text().rsplit('subprocess.run(',1)[0])
s=s.replace('int main(void){',(here/'kernel.c').read_text()+'\nint main(void){\n evaluate_scores();')
(tmp/'experiment.c').write_text(s)
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',tmp/'experiment.c','-o',tmp/'probe'],check=True)
if len(sys.argv)>2 and sys.argv[2]=="kernel-only":sys.exit(0)
direct=(here.parent/'serial54/probe.c').read_text()
projection=direct[direct.index('static void projection'):direct.index('int main(void)')]
(tmp/'plain.c').write_text((here/'plain.c').read_text().replace('/* projection */',projection))
subprocess.run(['cc','-O0','-std=gnu11','-I',core/'include','-I',core/'src','-I',go/'src',core/'src/lib.c',tmp/'go.c',tmp/'plain.c','-o',tmp/'plain'],check=True)
