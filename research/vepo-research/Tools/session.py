"""Launch the installed Vepo shim. The shim owns the pin and the Slot."""
import argparse, datetime, fcntl, json, os, shutil, subprocess, uuid
from pathlib import Path
from binding import write, read, validate, startup_lock, require_initial_head
root=Path(__file__).resolve().parents[1]
repo=Path.home()/'repos/vepo'
cfg=json.loads((root/'BASELINE.json').read_text())
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('role',choices=cfg['programs'])
m=ap.add_mutually_exclusive_group()
ap.add_argument('--test',action='store_true',help='Exercise the wrapper, CLI and MCP without inference')
m.add_argument('--resume',type=uuid.UUID,metavar='THREAD_ID')
m.add_argument('--fresh',action='store_true',help='Explicit recovery with a new thread after reviewing the prior session')
m.add_argument('--copy',action='store_true',help='Copy only the goal')
ap.add_argument('--dangerously-bypass-approvals-and-sandbox',dest='bypass',action='store_true',help='Disable Codex approvals and sandbox for this invocation only')
args=ap.parse_args()
program=cfg['programs'][args.role]
folder=root/program['directory']
ref=program['ref']
goal=(folder/'PROMPT.txt').read_text().strip()
if not goal.startswith('/goal ') or ref not in goal: raise SystemExit('Check prompt identity')
if args.copy and args.test: ap.error('Choose either --copy or --test')
if args.copy:
    copy_lock=startup_lock(root,args.role,copy=True)
    subprocess.run(['pbcopy'],input=goal,text=True,check=True)
    raise SystemExit()
lock=(folder/'.session.lock').open('a')
try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError: raise SystemExit('This role is already open in another launcher.')
previous=read(root/'Operations'/'Threads'/(args.role+'.json'))
if args.resume and not args.test:
    validate(root,args.role,ref,args.resume)
elif previous and not args.test and not args.fresh:
    raise SystemExit('Existing session. Use --resume '+previous['thread']+' or --fresh for deliberate recovery.')
catalog=Path(os.getenv('CODEX_HOME',Path.home()/'.codex'))/'models_cache.json'
if catalog.is_file():
    options={m['slug']:{i['effort'] for i in m['supported_reasoning_levels']} for m in read(catalog)['models']}
    if program['effort'] not in options.get(program['model'],set()):
        raise SystemExit('Requested model/effort absent from local Codex catalog. Refresh the catalog and review.')
binary=shutil.which(os.getenv('VEPO_BIN','vepo'))
if not binary: raise SystemExit('Vepo unavailable')
binary=str(Path(binary).absolute())
def vepo(*cmd):
    return subprocess.check_output([binary,'-C',str(repo),*cmd],text=True).strip()
def head():
    return json.loads(vepo('read',ref,'vepo.toml','--json'))['delta_id']
before=head()
require_initial_head(before,cfg['baseline'],args.resume,args.fresh)
if args.resume and not args.test:
    prior=root/'Operations'/'Runs'/args.role/previous['run']
    last=read(prior/'exit.json')
    if last.get('code')!=0 or not last.get('head') or last['head']!=before:
        raise SystemExit('Missing or changed last saved head. Check RESUME.md and ref history before --fresh recovery.')
if subprocess.run([binary,'-C',str(repo),'slot','path',ref],capture_output=True).returncode==0:
    raise SystemExit('Slot already active. Check the current owner before using it.')
shim=Path.home()/'.local/bin/codex'
real=Path('/opt/homebrew/bin/codex')
if 'vepo-codex-shim' not in shim.read_text() or not real.is_file():
    raise SystemExit('Check installed Codex wrapper and CLI')
gate=None if args.test else startup_lock(root,args.role)
run=root/'Operations'/('Tests' if args.test else 'Runs')/args.role/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ'))
run.mkdir(parents=True)
env=os.environ.copy()
for key in list(env):
    if key.startswith(('VEPO_','VFR_')) or key in ('CODEX_THREAD_ID','CARGO_TARGET_DIR','CARGO_BUILD_BUILD_DIR','GOCACHE','COMPOSE_PROJECT_NAME'):
        del env[key]
env.update(VEPO_REAL_CODEX=str(root/'Tools/entry.py'),VEPO_TASK=ref,VEPO_DATA_DIR=str(run/'lifecycle'),
           VEPO_TRACE_LOG='',VFR_RUN=str(run),VFR_ROLE=args.role,VFR_HEAD=before,VFR_REAL=str(real),
           VFR_MODE='test' if args.test else ('resume' if args.resume else 'start'))
env['PYTHONDONTWRITEBYTECODE']='1'
env['VEPO_BIN']=binary
cwd=repo
if args.test:
    env['VEPO_CODEX_AUTO_TRUST']='0'
    # Also support verification from an existing, isolated development Slot.
    if os.environ.get('VEPO_SLOT_DIR') and Path.cwd()==Path(os.environ['VEPO_SLOT_DIR']):
        if args.resume: raise SystemExit('Run the resume probe from an initialized owner repository, outside an active Slot.')
        cwd=Path.cwd()
        env['VEPO_AUTO_INIT']='1'
cmd=[str(shim),'--add-dir',str(root),'-m',program['model'],'-c','agents.max_concurrent_threads_per_session='+str(program['threads']),'-c','model_reasoning_effort='+json.dumps(program['effort']),
     '-c','mcp_servers.vepo.env.VEPO_DATA_DIR='+json.dumps(str(run/'work')),
     '-c','mcp_servers.vepo.env.VEPO_TRACE_LOG=""','-c','mcp_servers.vepo.required=true']
if args.bypass:cmd.append('--dangerously-bypass-approvals-and-sandbox')
if args.resume:
    cmd+=['resume',str(args.resume),f'Before any edits on this resume, use vepo_read on vepo.toml at {ref}. Run ~/repos/vepo-research/check-in {args.role} <returned-delta_id>. Stop if it fails. Then continue the existing goal.']
print('Role',args.role,'Delta',ref,'telemetry',run,flush=True)
write(run/'intent.json',dict(role=args.role,ref=ref,model=program['model'],fresh=args.fresh,bypass=args.bypass))
rc=None
after=None
try:
    with subprocess.Popen(cmd,env=env,cwd=cwd) as proc:
        while gate and proc.poll() is None:
            if (run/'checkin.json').exists():
                gate.close()
                gate=None
                break
            try:proc.wait(timeout=1)
            except subprocess.TimeoutExpired:pass
        rc=proc.wait()
finally:
    try: after=head()
    finally: write(run/'exit.json',dict(code=rc,head=after,readback_ok=bool(after)))
if args.test and after!=before: raise SystemExit('Unexpected ref movement')
if rc or not (run/'verified.json').exists(): raise SystemExit('Launch or cleanup failed. Inspect '+str(run))
if not args.test and not (run/'checkin.json').exists():
    raise SystemExit('No confirmed check-in. Inspect this run and the saved head before recovery: '+str(run))
print('Saved',ref,after)
