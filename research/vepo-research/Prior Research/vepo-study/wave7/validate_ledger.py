from verify_pairs import *
import os
sys.path.insert(0,str(w))
from validate import suites
def suite(before=False):
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp)
        for f in [*(w/'base').glob('*.py'),*(w/'held').glob('*.py'),w/'cross.py',*(w/'final').glob('*.py'),*base.glob('adjudicate_*.py'),*(base/'repair').glob('*.py')]:
            if before and f.parent.name=='repair'and not f.name.startswith('test_'):continue
            (d/f.name).write_bytes(f.read_bytes())
        tests=['test_queue_bench.QueueReportTests']if before else [*suites,'adjudicate_Q','adjudicate_B']
        p=sp.run([sys.executable,'-B','-m','unittest',*tests],cwd=tmp,env=dict(os.environ,PYTHONPATH='',VEPO_DATA_DIR=str(d/'state')),text=True,capture_output=True)
        if before:
            assert p.returncode==1 and 'KeyError' in p.stderr and 'TypeError' in p.stderr,p.stderr
            print('Confirmed missing fields and invalid objects on previous revision.')
        else:
            print(p.stderr)
            p.check_returncode()
if __name__=='__main__':
    suite(True);suite()
