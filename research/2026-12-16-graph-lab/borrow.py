"""Replay the core invoice result on Vepo Deltas with a separate test donor."""
from graph import lab, BIN, ROOT, sha, cubes
import json,runpy
fixture=runpy.run_path(str(ROOT/'contracts'/'contracts.py'))
archive=json.loads((ROOT/'contracts.json').read_text())
base=fixture['BASE']
actor=fixture['ACTOR']
chosen={'C':'ceil','A':'adjust','E':'enable'}
test='test_invoice.py'
with lab(base) as l:
    l.delta('tariff',*next(iter(actor.items())))
    for name in chosen.values(): l.delta(name,*next(iter(fixture['SIBLINGS'][name].items())))
    l.v('compose','tariff','ceil','--as','working','--fail-on-conflict')
    l.v('fork','working','future')
    l.v('edit','future',test,'--stdin',stdin=fixture['FUTURE'][test])
    borrowed=l.v('read','future',test)
    assert sha(borrowed.encode())==archive['test_sha256']
    execute=fixture['execute']
    execute.__globals__['FUTURE']={test:borrowed}
    results=[]
    for keys in cubes('CAE'):
        names=[chosen[k] for k in keys]
        for has_actor in (False,True):
            refs=(['tariff'] if has_actor else [])+names
            label='seed' if not refs else refs[0] if len(refs)==1 else '-'.join(refs)
            if len(refs)>1:
                l.v('compose',*refs,'--as',label,'--fail-on-conflict')
            expected=dict(base)
            if has_actor: expected.update(actor)
            for name in names: expected.update(fixture['SIBLINGS'][name])
            materialized=l.snapshot(label,expected)
            runs=[execute(materialized) for _ in range(2)]
            assert runs[0]==runs[1] and runs[0].get('discovered')==0
            outcome=runs[0]
            assert outcome['test_sha256']==archive['test_sha256']
            reference=next(t for t in archive['rows'] if t['siblings']==names) if len(names)<=2 else None
            if reference:
                prior=reference['with_actor' if has_actor else 'without_actor']['attempts'][0]
                for attr in ('actual','borrowed','discrepancies'):
                    assert outcome[attr]==prior[attr]
            passing=outcome['borrowed']=='pass' and not outcome['discrepancies']
            assert passing==(has_actor and ('C' in keys or ('A' in keys and 'E' in keys)))
            results.append(dict(candidate=label,actor=has_actor,siblings=names,runs=runs,passing=passing))
    winners=[set(r['siblings']) for r in results if r['passing']]
    minimal=[sorted(s) for s in winners if not any(t<s for t in winners)]
    assert minimal==archive['minimal_sibling_sets']
    report=dict(donor='future',assertion=borrowed,sha256=sha(borrowed.encode()),results=results,minimal=minimal,**l.evidence())
    (ROOT/'borrow.json').write_text(json.dumps(report,indent=2))
    print(len(results),'views. Minimal rescues',minimal)
