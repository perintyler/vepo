from pathlib import Path
import hashlib, json, os, subprocess, tarfile, sys
base=Path.cwd()
def inputs(root):
    sources={}
    for file in root.rglob('*'):
        assert not file.is_symlink()
        if file.is_file():
            data=file.read_bytes()
            sources[file.relative_to(root).as_posix()] = [
                '100755' if file.stat().st_mode & 0o111 else '100644',
                hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()]
    return sources
def prepare(case):
    root=base/("src-T" if case=="T" else case)
    info=json.loads((base/'trees.json').read_text())[case]
    if not root.exists():
        root.mkdir()
        with tarfile.open('base.tgz') as archive:
            archive.extractall(root)
        for part in info['chain']:
            subprocess.run(['git','apply','--whitespace=error',base/'patches'/(part+'.patch')],check=True,cwd=root)
    actual=inputs(root)
    assert actual==info['sources'], sorted(k for k in actual.keys()|info['sources'].keys() if actual.get(k)!=info['sources'].get(k))
    for path in actual:
        (root/path).touch()
    print('PREPARED',case,info['tree'],len(actual),'source paths matched',flush=True)
    return root
if __name__=='__main__':
    prepare(sys.argv[1])
