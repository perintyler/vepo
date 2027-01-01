from rust_observations import (ARCHIVES,MANIFEST,TemporaryDirectory,os,Path,subprocess,
    sha256,tomllib,contextmanager,parse,pack)
import tarfile

monitor=r"""
use core::sync::atomic::{AtomicUsize as Count,Ordering::Relaxed};
static END: Count=Count::new(0);
static FIRST: Count=Count::new(0);
static READS: Count=Count::new(0);
static LEFT: Count=Count::new(0);
static ITEMS: Count=Count::new(0);
static TEST: Count=Count::new(0);
pub fn trace_reset(test:bool) {
    assert_eq!(END.load(Relaxed),0);
    for n in [&READS,&LEFT,&ITEMS] { n.store(0,Relaxed); }
    TEST.store(test as usize,Relaxed);
}
pub fn trace_take()->(usize,usize,usize) {
    (ITEMS.load(Relaxed),READS.load(Relaxed),LEFT.load(Relaxed))
}
pub(crate) fn trace_on(c:Cursor)->bool {
    assert_eq!(END.swap(c.scope as usize,Relaxed),0);
    FIRST.store(start_of_buffer(c) as usize,Relaxed);
    ITEMS.fetch_add(1,Relaxed);
    TEST.load(Relaxed)!=0
}
pub(crate) fn trace_off(){END.store(0,Relaxed);}
fn examine(p:*const Entry){
    if END.load(Relaxed)==p as usize { READS.fetch_add(1,Relaxed); }
}
"""
def replace(path,changes,extra=""):
    s=path.read_text()
    for a,b in changes:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    path.write_text(s+extra)
def build(root):
    cache=Path.home()/'.cargo/registry/cache'
    for name,digest in ARCHIVES.items():
        path,=cache.glob('*/'+name+'.crate')
        assert sha256(path.read_bytes()).hexdigest()==digest
        if name.startswith('syn-'):
            with tarfile.open(path) as t:t.extractall(root,filter='data')
            syn=root/name
    replace(syn/'src/buffer.rs',[
        ('fn entry(self) -> &\'a Entry {','fn entry(self) -> &\'a Entry { examine(self.ptr);'),
        ('pub fn eof(self) -> bool {','pub fn eof(self) -> bool { examine(self.ptr);'),
        ('match unsafe { &*self.ptr.add(1) } {','examine(self.ptr.wrapping_add(1)); match unsafe { &*self.ptr.add(1) } {'),
        ('pub fn prev_span(mut self) -> Span {','''pub fn prev_span(mut self) -> Span {
        if END.load(Relaxed)!=0 && self.ptr as usize==FIRST.load(Relaxed){LEFT.fetch_add(1,Relaxed);}''')
    ],monitor)
    replace(syn/'src/file.rs',[('items.push(input.parse()?);','''
        if crate::buffer::trace_on(input.cursor()) {
            let _=input.cursor().prev_span();
        }
        let next=input.parse();
        if std::env::var_os("TRACE_EXTRA_EOF").is_some(){ let _=input.is_empty(); }
        crate::buffer::trace_off();
        items.push(next?);
    ''')])
    manifest=MANIFEST+'\n[patch.crates-io]\nsyn = {path = "syn-3.0.10"}\n'
    (root/'Cargo.toml').write_text(manifest)
    import rust_observations
    rs=root/'reader.rs'
    rs.write_bytes(Path(rust_observations.__file__).with_name('syn_reader.rs').read_bytes())
    replace(rs,[('match syn::parse_file(text) {\n            Err(err)', '''syn::buffer::trace_reset(std::env::var_os("TRACE_EXTRA_EOF").is_some());
        let parsed = syn::parse_file(text);
        let (items,reads,left) = syn::buffer::trace_take();
        eprintln!("{} {} {}",items,reads,left);
        match parsed {
            Err(err)''')])
    env=dict(os.environ,CARGO_BUILD_BUILD_DIR=str(root/'work'),CARGO_TARGET_DIR=str(root/'target'))
    subprocess.run(['cargo','generate-lockfile','--offline','-q'],cwd=root,env=env,check=True)
    p=tomllib.loads((root/'Cargo.lock').read_text())['package']
    assert len(p)==4
    assert {z['name']+'-'+z['version']:z['checksum'] for z in p if 'source' in z}=={k:v for k,v in ARCHIVES.items() if not k.startswith('syn-')}
    assert any(z['name']=='syn' and z['version']=='3.0.10' and 'source' not in z for z in p)
    subprocess.run(['cargo','build','--offline','--locked','-j1','-q'],cwd=root,env=env,check=True)
    assert (root/'work').is_dir()
    return root/'target/debug/source_observations'

@contextmanager
def traced():
    assert 'TRACE_EXTRA_EOF' not in os.environ
    with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        yield build(Path(tmp))

def read(binary,parts,test=False):
    env=dict(os.environ)
    if test:env['TRACE_EXTRA_EOF']='1'
    data=b''.join(pack('<I',len(b))+b for b in parts)+bytes(4)
    assert all(0<len(b)<2**21 for b in parts) and sum(map(len,parts))<=40000000
    out=subprocess.run([binary],input=data,capture_output=True,env=env,check=True)
    lines=out.stdout.splitlines()
    assert len(out.stdout)<=80000000 and len(lines)-len(parts)<=400000
    assert sum(s==b'file 0' for s in lines)==len(parts)
    traces=[tuple(map(int,s.split())) for s in out.stderr.splitlines()]
    assert len(traces)==len(parts)
    return traces,sha256(out.stdout).hexdigest()

if __name__=='__main__':
    with traced() as binary:
        for t in [True,False]:
            print(read(binary,[b'fn f(){}\n',b'#![allow(unused)]\n',b'fn f(){}\nfn g(){}\n'],t))

