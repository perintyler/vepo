"""Replay offline records and, optionally, disposable Git discovery probes."""
from analysis import score
from costs import ledger
from width import widths
from checks import summary
from echo import check
from pins import *
import argparse
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--records-only',action='store_true')
    args=parser.parse_args()
    assert json.loads(json.dumps(score()))==read('results')
    assert ledger()==read('ledger')
    assert widths()==read('width')
    assert summary()==read('checks')
    print('Verified manifests, receipts, anonymous copies, acquisition sets, usage ledger and Pareto frontier.',flush=True)
    if args.records_only:return
    assert check()==read('echo')
    for k in ('base','final','a','b'):
        folder=base/k if k in ('base','final')else base/'submissions'/k
        with tempfile.TemporaryDirectory()as tmp:
            staged=Path(tmp)
            shutil.copytree(folder/'scripts',staged/'scripts')
            # zip extraction may discard executable mode. Restore the pinned mode.
            for p in (staged/'scripts').iterdir():p.chmod(0o755)
            raw=sp.check_output([sys.executable,'-B',base/'held/check.py',staged])
        out={r['case']:r['status']for r in map(json.loads,raw.splitlines())}
        expected={r['case']:r['status']for r in read('held-'+k)}
        assert out.keys()==expected.keys()
        changes={case:(expected[case],v) for case,v in out.items() if expected[case]!=v}
        print(k,Counter(out.values()),'changes',changes,flush=True)
        if k=='base':
            assert all(out[t]=='fail'for t in ('tracked_controls','untracked_controls','diff_failure'))
        else:
            assert all(v=='pass' or (case=='invalid_utf8'and v=='skip')for case,v in out.items())
if __name__=='__main__':
    from collections import Counter
    main()
