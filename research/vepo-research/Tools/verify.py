"""Compare immutable Vepo controls and verify current ref metadata."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
config = json.loads((root / 'BASELINE.json').read_text())
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--resume', action='store_true')
parser.add_argument('--role', choices=config['programs'],
                    help='check one role; omit for the Director’s shared ref inventory')
args = parser.parse_args()


def read(*cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=45, check=True)
    except subprocess.CalledProcessError as error:
        detail = error.stderr.strip() or f'Vepo exited with status {error.returncode}'
        sys.exit(f'{detail}\nThe verifier ran from {Path.cwd()}. Use the assigned Vepo Slot.')
    sys.stderr.write(result.stderr)
    return result.stdout.strip()


def portfolio(pin):
    paths = sorted(path for path in read('vepo', 'ls', pin, 'research/portfolio').splitlines()
                   if path.endswith('.py'))
    if len(paths) != 10:
        sys.exit('Expected ten portfolio Python files at ' + pin)
    files = {}
    for path in paths:
        row = json.loads(read('vepo', 'read', pin, path, '--json'))
        if (row['delta_id'], row['path']) != (pin, path) or row['executable'] is not False:
            sys.exit(f'Unexpected pinned path, revision or mode at {pin} {path}')
        files[path] = row['content']
    result, = json.loads(read('vepo', 'syntax', '--json', '--delta', pin, *paths))['results']
    if (result['delta_id'] != pin or result['status'] != 'clean' or result.get('draft') is not None
            or [entry['path'] for entry in result['files']] != paths
            or any(entry['issue'] is not None or entry['executable'] for entry in result['files'])):
        sys.exit('Unexpected syntax receipt at ' + pin)
    return files


print(read('vepo', '--version'), flush=True)
if portfolio(config['study']) != portfolio(config['baseline']):
    sys.exit('Portfolio bytes or paths differ between the two immutable controls')
print('MATCH', config['study'], config['baseline'], 'ten paths, bytes, modes and clean syntax')

seen = set()
for key, program in config['programs'].items():
    if args.role and args.role != key:
        continue
    ref = program['ref']
    if ref in seen or not (root / program['directory'] / 'Experiments').is_dir():
        sys.exit('Invalid program layout '+key)
    seen.add(ref)
    entry = json.loads(read('vepo','op','log','--ref',ref,'-l','1','--json'))[0]
    current = entry['new_delta_id']
    if (entry['ref_name'] != ref or not isinstance(current, str)
            or len(current) != 64 or any(c not in '0123456789abcdef' for c in current)):
        sys.exit('Invalid ref metadata '+ref)
    if args.role:
        observed = json.loads(read('vepo','read',ref,'vepo.toml','--json'))['delta_id']
        if current != observed:
            sys.exit('Ref changed during inspection '+ref)
    print(ref, current, entry['action'])
    if not args.resume and (current != config['baseline'] or entry['action'] != 'create'):
        sys.exit('Inspect moved ref before dispatch '+ref)
if not args.role and set(config['programs']) != {'algebra','possibility','computation','foundations','director','usability','lean'}:
    sys.exit('Unexpected program inventory')
