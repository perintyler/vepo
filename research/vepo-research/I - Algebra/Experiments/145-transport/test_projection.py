import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from projection import _READER, decode

D = 'f'*64
B = '3'*40


def payload(rows):
    return (json.dumps(['/mount', rows], separators=(',', ':'))+'\n').encode()


def observe(paths, raw, delta=D):
    m = dict(delta_id=D, base_oid=B, repo_root='/repo', mount_path='/mount')
    return decode(delta, B, '/repo', paths, m, raw)


class Transport(unittest.TestCase):
    def test_bytes(self):
        raw = payload([['x', 'π\r\n\0', True]])
        self.assertEqual(observe(['x'], raw), {'x': ('π\r\n\0'.encode(), True)})
        for bad in [raw[:-1], raw+b'\n', payload([]), payload([['y', '', True]]),
                    payload([['x', '', 1]]), payload([['x', '', False]]*2)]:
            with self.assertRaises(ValueError):
                observe(['x'], bad)

    def test_identity(self):
        for paths in [[''], ['../x'], ['a//b'], ['/x'], ['x', 'x']]:
            with self.assertRaises(ValueError):
                observe(paths, payload([]))
        for v in ['ref', '0'*64]:
            with self.assertRaises(ValueError):
                observe([], payload([]), v)

    def test_reader(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            (base/'folder').mkdir()
            p = base/'folder'/'x'
            p.write_bytes(b'abc\r\n')
            p.chmod(0o755)
            (base/'link').symlink_to('folder')
            (base/'alias').symlink_to('folder/x')
            def read(path):
                return subprocess.run([sys.executable, '-I', '-B', '-S', '-c', _READER,
                                       path], cwd=d, capture_output=True)
            self.assertEqual(json.loads(read('folder/x').stdout)[1],
                             [['folder/x', 'abc\r\n', True]])
            for path in ['alias', 'link/x', 'folder', 'missing']:
                self.assertNotEqual(read(path).returncode, 0)
