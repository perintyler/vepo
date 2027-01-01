#!/usr/bin/env python3.13
"""Fail closed if the Vepo shim did not supply the expected launch context."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
from probe import verify
from binding import write
env=os.environ
run=Path(env['VFR_RUN'])
root=Path(__file__).resolve().parents[1]
role=env['VFR_ROLE']
program=json.loads((root/'BASELINE.json').read_text())['programs'][role]
ref=program['ref']
args=sys.argv[1:]
if args[:1]!=['-C'] or env.get('VEPO_DELTA')!=ref or env.get('VEPO_SLOT_DIR')!=args[1]:
    raise SystemExit('Vepo shim did not bind the intended role and Slot')
os.chdir(args[1])
real=env['VFR_REAL']
pin=Path(env['VEPO_BIN'])
if not pin.samefile(shutil.which('vepo')): raise SystemExit('Shell Vepo mismatch')
flags=args[:args.index('resume')] if 'resume' in args else args
bypass=json.loads((run/'intent.json').read_text()).get('bypass',False)
if flags.count('--dangerously-bypass-approvals-and-sandbox')!=int(bypass):
    raise SystemExit('Unexpected approval or sandbox override')
if flags.count('-m')!=1 or flags[flags.index('-m')+1]!=program['model'] or 'agents.max_concurrent_threads_per_session='+str(program['threads']) not in flags:
    raise SystemExit('Unexpected primary model or session concurrency limit')
info=json.loads(subprocess.check_output([real,*flags,'mcp','get','vepo','--json']))
transport=info['transport']
if not ('model_reasoning_effort='+json.dumps(program['effort']) in flags and info['enabled'] and pin.samefile(transport['command']) and transport['args']==['mcp']
        and transport['env']['VEPO_DATA_DIR']==str(run/'work') and not transport['env']['VEPO_TRACE_LOG']
        and 'allow_login_shell=false' in flags and any('developer_instructions=' in a and ref in a for a in flags)):
    raise SystemExit('Check shim settings, slot guidance and telemetry configuration')
env['VEPO_DATA_DIR']=str(run/'work')
# Keep launch diagnostics separate from productive work.
check=dict(env,VEPO_DATA_DIR=str(run/'setup'))
build=verify(ref,env['VFR_HEAD'],check)
receipt=dict(bypass=bypass,role=role,model=program['model'],threads=program['threads'],ref=ref,head=env['VFR_HEAD'],build=build,mode=env['VFR_MODE'],
             sha256=hashlib.sha256(pin.read_bytes()).hexdigest(),effort=program['effort'],
             slot=env['VEPO_SLOT'],base=env['VEPO_BASE_OID'])
if env['VFR_MODE']=='test':
    verify(ref,env['VFR_HEAD'],dict(env,**transport['env']))
write(run/'verified.json',receipt)
print('Verified CLI and MCP',build,ref,'requested',program['model'],program['effort'],flush=True)
if env['VFR_MODE']=='test':
    raise SystemExit()
if env['VFR_MODE']=='start':
    prompt=(root/program['directory']/'PROMPT.txt').read_text().strip()
    subprocess.run(['pbcopy'],input=prompt,text=True,check=True)
    print('Goal copied for',role,ref,'— check the role before pressing Return.',flush=True)
for k in ('VEPO_REAL_CODEX','VFR_REAL','VFR_MODE','VFR_HEAD'):
    env.pop(k,None)
os.execv(real,[real,*args])
