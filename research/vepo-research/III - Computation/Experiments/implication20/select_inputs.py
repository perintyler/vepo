from pathlib import Path
import hashlib,sys
root=Path(sys.argv[1])/'src'
for name in ('bytes','strings','path','sort','strconv','errors','fmt','slices','maps','io'):
    for p in sorted((root/name).glob("*.go")):
        if not p.is_file() or p.is_symlink() or p.name.endswith("_test.go"):continue
        data=p.read_bytes()
        if not 1024<=len(data)<=65536 or not data.isascii():continue
        if any(b'go:build' in x or b'+build' in x for x in data.split(b'\n')[:10]):continue
        print(hashlib.sha256(data).hexdigest(),p.relative_to(root),len(data))
        break
    else:print('NONE',name,0)
