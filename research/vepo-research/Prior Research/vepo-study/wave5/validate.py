from pathlib import Path
import os,sys,subprocess,tempfile,shutil
r=Path(__file__).resolve().parent
new=['test_proc_sampler.TreeTrackerTests','test_bench_guard.BenchGuardTests','test_replay_trace.TraceTimingTests','test_queue_bench.QueueReportTests']
suites=['test_proc_sampler.'+x for x in ('ParseTest','TrackerTest','SamplerTest','TreeTrackerTests')]+['test_bench_guard.JudgeTest','test_bench_guard.BenchGuardTests','test_queue_bench','test_replay_trace','held_P','held_Q','held_B','held_R','cross']
def run(before=False):
    with tempfile.TemporaryDirectory()as d:
        d=Path(d)
        for f in [*(r/'base').glob('*.py'),*(r/'held').glob('*.py'),r/'cross.py',*(r/'final').glob('*.py')]:
            if before and f.parent.name=='final' and not f.name.startswith('test_'):continue
            shutil.copy(f,d/f.name)
        for ids in ([[t] for t in new]if before else [suites]):
            p=subprocess.run([sys.executable,'-B','-m','unittest',*ids],cwd=d,env=dict(os.environ,PYTHONPATH='',VEPO_DATA_DIR=str(d/'state')),text=True,capture_output=True)
            if before:
                assert p.returncode==1 and 'FAILED' in p.stderr and 'ImportError' not in p.stderr,p.stderr
                print('Reproduced on base',ids[0])
            else:
                print(p.stderr)
                p.check_returncode()
if __name__=='__main__':
    print(sys.version)
    run(True)
    run()
