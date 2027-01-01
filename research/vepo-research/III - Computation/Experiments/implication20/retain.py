from pathlib import Path
import os,sys,re,shutil,time,hashlib
log=Path(sys.argv[1]); dest=Path(sys.argv[2]);dest.mkdir()
for i in range(240):
 s=log.read_text(errors='replace')
 m=re.search(r'Running [^\n]*?\((/[^)]+/vj-[a-zA-Z0-9]+/CARGO_TARGET_DIR/debug/deps)/[^/)]+\)',s)
 if m:
  deps=Path(m[1])
  assert deps.is_relative_to(Path(os.environ['TMPDIR'])) or deps.resolve().is_relative_to(Path(os.environ['TMPDIR']).resolve())
  for key in ['vepo_project','vepo_direct','vepo_core','vepo_lift']:
   for f in deps.glob(key+'-*'):
    if not f.is_file() or not os.access(f,os.X_OK):continue
    if (dest/key).exists():continue
    shutil.copy2(f,dest/key)
    print(f,hashlib.sha256((dest/key).read_bytes()).hexdigest(),flush=True)
  if all((dest/key).is_file() for key in ['vepo_project','vepo_direct','vepo_core','vepo_lift']):break
 if '[vepo check]' in s:break
 time.sleep(2)
