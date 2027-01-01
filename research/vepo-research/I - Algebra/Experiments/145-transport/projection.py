"""Differential regular-file projection through an isolated Vepo checkout."""

import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


_READER = r'''
import json, os, stat, sys
directories = {}
def entries(prefix, d):
    if prefix not in directories:
        directories[prefix] = set(os.listdir(d))
    return directories[prefix]

def read(path):
    d = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    try:
        names = path.split('/')
        prefix = ()
        for name in names[:-1]:
            if name not in entries(prefix, d):
                raise ValueError('directory name mismatch')
            child = os.open(name, os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW, dir_fd=d)
            os.close(d)
            d = child
            prefix += (name,)
        name = names[-1]
        if name not in entries(prefix, d):
            raise ValueError('file name mismatch')
        fd = os.open(name, os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK, dir_fd=d)
        with os.fdopen(fd, 'rb') as f:
            meta = os.fstat(f.fileno())
            if not stat.S_ISREG(meta.st_mode):
                raise ValueError('expected regular file')
            return [path, f.read().decode('utf-8'), bool(meta.st_mode & 0o111)]
    finally:
        os.close(d)
print(json.dumps([os.getcwd(), [read(p) for p in sys.argv[1:]]], separators=(',',':')))
'''


def _request(delta, paths):
    if not re.fullmatch('[a-f0-9]{64}', delta):
        raise ValueError("expected immutable ID")
    if len(set(paths)) != len(paths):
        raise ValueError("duplicate")
    for p in paths:
        if not isinstance(p, str) or '\0' in p or set(p.split('/')) & {'', '.', '..'}:
            raise ValueError("invalid component")
        p.encode('utf-8')


def decode(delta, base, owner, paths, manifest, raw):
    _request(delta, paths)
    if not (manifest['delta_id'] == delta and manifest['base_oid'] == base
            and os.path.realpath(manifest['repo_root']) == os.path.realpath(owner)):
        raise ValueError("wrong checkout")
    data = json.loads(raw)
    if raw != (json.dumps(data, separators=(',', ':'))+'\n').encode():
        raise ValueError("noncanonical transport")
    cwd, entries = data
    if os.path.realpath(cwd) != os.path.realpath(manifest['mount_path']):
        raise ValueError("wrong working directory")
    if len(entries) != len(paths):
        raise ValueError("incomplete response")
    result = {}
    for p, (q, s, x) in zip(paths, entries):
        if p != q or type(s) is not str or type(x) is not bool:
            raise ValueError("bad file record")
        result[p] = s.encode('utf-8'), x
    return result


def project(delta, base, owner, paths):
    """Requires an independent path sequence and clean trusted local Vepo.

    Bounded to one system argument vector. Never run untrusted repository
    scripts. Requires an isolated, quiescent no-capture checkout.
    """
    paths = tuple(paths)
    _request(delta, paths)
    with tempfile.TemporaryDirectory() as d:
        m = Path(d)/'manifest.json'
        raw = subprocess.check_output(['vepo', 'run', delta, '--no-capture',
                                       '--manifest', str(m), '--', 'python3.13',
                                       '-I', '-B', '-S', '-c', _READER, *paths])
        return decode(delta, base, owner, paths, json.loads(m.read_bytes()), raw)
