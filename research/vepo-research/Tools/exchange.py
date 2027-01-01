"""Freeze a public report or release four previously sealed reports together."""
import argparse, datetime, hashlib, json, os, re, shutil, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
roles=json.loads((root/'BASELINE.json').read_text())['programs']
roles={k:v for k,v in roles.items() if v['researcher']}
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('action',choices=['seal','release','check'])
parser.add_argument('round',type=int)
parser.add_argument('role',nargs='?',choices=roles)
parser.add_argument('run',nargs='?')
parser.add_argument('--json',action='store_true',help='emit a verified manifest receipt for check')
args=parser.parse_args()
if args.round<1: parser.error('Use a positive round number')
if args.json and args.action!='check': parser.error('--json requires check')
name=f'round-{args.round:03d}'
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def location(k): return root/roles[k]['directory']
def seal(k): return location(k)/'Outbox'/(name+'.json')
target=root/'Exchange'/name
def report(k,run):
    path=location(k)/'Experiments'/run/'REPORT.md'
    if path.resolve()!=path: raise SystemExit('Unexpected report path for '+k)
    return path

def load_seal(k):
    item=json.loads(seal(k).read_text())
    if (set(item)!={'role','round','run','utc','sha256'} or item['role']!=k or
        type(item['round'])!=int or item['round']!=args.round or
        not re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]*',item['run']) or
        not re.fullmatch('[0-9a-f]{64}',item['sha256']) or
        datetime.datetime.fromisoformat(item['utc']).utcoffset()!=datetime.timedelta(0)):
        raise SystemExit('Invalid seal for '+k)
    return item

def verify_release(directory):
    expected={'manifest.json','UTC'}|{k+'.md' for k in roles}
    if {p.name for p in directory.iterdir()}!=expected:
        raise SystemExit('Unexpected release inventory')
    manifest_bytes=(directory/'manifest.json').read_bytes()
    manifest=json.loads(manifest_bytes)
    if set(manifest)!=set(roles): raise SystemExit('Unexpected release members')
    try:
        released=datetime.datetime.fromisoformat((directory/'UTC').read_text().strip())
    except ValueError:
        raise SystemExit('Invalid release UTC') from None
    if released.utcoffset()!=datetime.timedelta(0): raise SystemExit('Invalid release UTC')
    for k in roles:
        item=load_seal(k)
        if item!=manifest[k] or sha(directory/(k+'.md'))!=item['sha256']:
            raise SystemExit('Mismatch for '+k)
        if sha(report(k,item['run']))!=item['sha256']:
            raise SystemExit('Changed original for '+k)
    return {'round':args.round,'released_utc':released.isoformat(),
            'manifest_sha256':hashlib.sha256(manifest_bytes).hexdigest()}

if args.action=='seal':
    if not args.role or not args.run or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]*',args.run):
        parser.error('Supply role and a simple experiment folder name')
    content=report(args.role,args.run).read_bytes()
    if not content.strip(): raise SystemExit('Invalid report')
    value=dict(role=args.role,round=args.round,run=args.run,utc=now(),sha256=hashlib.sha256(content).hexdigest())
    with tempfile.NamedTemporaryFile('w',dir=seal(args.role).parent,delete=False) as f:
        json.dump(value,f,indent=2)
    try:os.link(f.name,seal(args.role))
    finally:os.unlink(f.name)
    print('Sealed',seal(args.role))
else:
    if args.role or args.run: parser.error('No role or run needed')
    if args.action=='release':
        if target.exists(): raise SystemExit('Already released')
        temp=Path(tempfile.mkdtemp(prefix='.staging-',dir=root/'Exchange'))
        try:
            manifest={k:load_seal(k) for k in roles}
            (temp/'manifest.json').write_text(json.dumps(manifest,indent=2))
            for k,item in manifest.items():
                shutil.copyfile(report(k,item['run']),temp/(k+'.md'))
            (temp/'UTC').write_text(now()+'\n')
            verify_release(temp)
            os.rename(temp,target)
        finally:
            if temp.exists(): shutil.rmtree(temp)
    else:
        receipt=verify_release(target)
    if args.json:
        print(json.dumps(receipt))
    else:
        print('Verified',target)
