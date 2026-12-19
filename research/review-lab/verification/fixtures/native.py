"""Reproduce the classification issue with real libtest output on a private Git fixture."""
import os,sys,tempfile,json,subprocess as sp,hashlib
from pathlib import Path
binary=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=False)
sha=hashlib.sha256(binary.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as t:
 root=Path(t).resolve()
 repo=root/'repo'
 (repo/'src').mkdir(parents=True)
 env={k:v for k,v in os.environ.items() if not k.startswith(('GIT_','VEPO_','CARGO_'))}
 env.update(VEPO_DATA_DIR=str(root/'store'),VEPO_SKELETON_DIR=str(root/'slots'),GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM='1')
 def run(*args):
    return sp.check_output(args,text=True,env=env,cwd=repo,timeout=150).strip()
 (repo/'Cargo.toml').write_text('[package]\nname="fixture"\nversion="0.1.0"\nedition="2021"\n')
 (repo/'src/lib.rs').write_text('#[test] fn fixture_check(){std::fs::read_to_string("fixture.txt").unwrap();}\n')
 (repo/'fixture.txt').write_text('exists')
 run('git','init','-q')
 run('git','add','.')
 base=run('git','-c','user.name=Tester','-c','user.email=test@example.org','commit-tree',run('git','write-tree'),'-m','base')
 run('git','update-ref','HEAD',base)
 run(binary,'init')
 run(binary,'new','restored')
 run(binary,'new','deleted')
 run(binary,'run','deleted','--','rm','fixture.txt')
 for mode in ['deleted','passing','neutral']:
    if mode!='deleted':
        run(binary,'new',mode)
        message='No such file or directory' if mode=='passing' else 'expected absence'
        src=root/'replacement.rs'
        src.write_text('#[test] fn fixture_check(){eprintln!("'+message+'");}\n')
        run(binary,'edit',mode,'src/lib.rs','--file',src)
    head=json.loads(run(binary,'read',mode,'src/lib.rs','--json'))['delta_id']
    command=[binary,'review',head,'--base',base,'--expect-test','fixture_check','--replay-clean','--json']
    if mode=='deleted':command.extend(['--repair','restored'])
    report=json.loads(run(*command,'--','cargo','test','--offline','--lib','--','--show-output'))
    assert report['tool_identity']['executable_sha256']==sha and report['head_id']==head
    (out/(mode+'.json')).write_text(json.dumps(report,indent=2))
    rows=report['rows']
    print(mode,[(r['role'],r['exit_code'],r['status'],r['actual_tests']['total_executed']) for r in rows],report['approval_eligible'],flush=True)
    assert rows[0]['status']=='passed' and rows[1]['exit_code']==(101 if mode=='deleted' else 0)
    assert rows[1]['actual_tests']['failed' if mode=='deleted' else 'passed']==['fixture_check']
