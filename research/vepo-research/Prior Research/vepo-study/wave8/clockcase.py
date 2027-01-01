"""Counterexample showing when the previous test detects regressions by chance."""
from experiment import *
from types import SimpleNamespace
p='scripts/test_queue_bench.py'
revision=(root/'boundaries.id').read_text().strip()
target='test_queue_bench.Search.test_flake_votes_and_audit'
newguard='''                patch.object(verifier, "time") as clock,
                patch.object(verifier, "identify", return_value="abcd"),'''
newsetup='''                # Give the ledger both zero and fractional durations on every platform.
                clock.monotonic.side_effect = [0, 0, 1, 1.25, 2, 2, 3, 3.25, 4, 4, 5, 5.25]
                self.assertEqual(verifier.main(spec), 0)
                self.assertEqual(verifier.main(spec), 0)'''
requests=[[p,'                patch.object(verifier, "identify", return_value="abcd"),',newguard],
          [p,'                self.assertEqual(verifier.main(spec), 0)\n                self.assertEqual(verifier.main(spec), 0)',newsetup],
          [p,'            self.assertEqual([e["pass"] for e in events], [False, True, True, True, True, False])','''            self.assertEqual([e["pass"] for e in events], [False, True, True, True, True, False])
            self.assertEqual([e["seconds"] for e in events], [0, 0.25] * 3)''']]
def publish():
    packet=editor.packet(revision,{p:['Search']})
    plan=editor.prepare(packet,requests)
    tag=prefix+'clock'
    if head(tag)is None:cli('fork',revision,tag)
    if head(tag)==revision:print(editor.apply(tag,packet,requests))
    tip=head(tag)
    info=inspect(tip,{p:plan[0]['content'].encode()})
    (base/'clock').mkdir(exist_ok=True)
    (base/'clock/test_queue_bench.py').write_text(plan[0]['content'])
    save(base/'clock.json',dict(packet=packet,requests=requests,**info))
    (root/'clockcase.id').write_text(tip+'\n')
def demonstrate():
    core={f.name:f.read_bytes()for f in (base/'base').glob('*.py')}
    items={n:b for n,_,_,b,_,_ in variants()if n in ('Q0','Q1')}
    items['ref']=core['queue_report.py']
    out={}
    for stage in ['base','clock']:
        for duration in ('zero','quarter','mixed'):
            ticks=[i+x for i in range(6)for x in (0,0 if duration=='zero'else .25 if duration=='quarter'else .25*(i%2))]
            prelude='import queue_verify, types\nqueue_verify.time=types.SimpleNamespace(monotonic=iter('+repr(ticks)+').__next__)\n'
            for k,b in items.items():
                files={**core,'queue_report.py':b,'test_queue_bench.py':(base/stage/'test_queue_bench.py').read_bytes()}
                files['fake_clock.py']=(prelude+'from test_queue_bench import Search\n').encode()
                out[stage+'/'+duration+'/'+k]=attempt(files,dict(probe=['fake_clock.Search.test_flake_votes_and_audit']))
    return out
if __name__=='__main__':
    publish()
    out=demonstrate();save(base/'counterexample.json',out)
    print({k:good(v['groups']['probe'])for k,v in out.items()})

def deterministic_filter():
    import experiment
    from unittest.mock import patch
    def controlled(inputs,groups):
        src=b'import types, queue_verify\nqueue_verify.time=types.SimpleNamespace(monotonic=iter([0,0,1,1.25,2,2,3,3.25,4,4,5,5.25]).__next__)\n'
        more={**groups,'original':['fixedclock',*groups['original']]}
        return attempt({**inputs,'fixedclock.py':src},more)
    with patch.object(experiment,'attempt',side_effect=controlled):
        return experiment.collect()
def checked():
    import validate
    from unittest.mock import patch
    original_files=validate.finalfiles()
    original_files['test_queue_bench.py']=(base/'clock/test_queue_bench.py').read_bytes()
    with patch.object(validate,'finalfiles',return_value=original_files):
        return validate.full()
