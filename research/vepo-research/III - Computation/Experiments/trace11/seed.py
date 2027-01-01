from pathlib import Path
import shutil,hashlib,json
index='index.crates.io-1949cf8c6b5b557f'
reg=Path('local/registry')
(reg/'index'/index/'config.json').write_text(json.dumps(dict(dl='https://static.crates.io/crates',api='https://crates.io')))
for name,digest in json.loads(Path('sums.json').read_text()).items():
    key=Path('cache')/index/name
    src=Path.home()/'.cargo/registry'/key
    if not (reg/key).exists() and src.is_file(): shutil.copyfile(src,reg/key)
    if (reg/key).exists(): assert hashlib.sha256((reg/key).read_bytes()).hexdigest()==digest
