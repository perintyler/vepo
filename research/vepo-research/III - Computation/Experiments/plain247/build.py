from pathlib import Path
import subprocess,shutil,sys,hashlib
here=Path(__file__).parent
out=Path(sys.argv[1])
registry=Path.home()/'.cargo/registry/src'
core,=registry.glob('*/tree-sitter-0.25.10')
go,=registry.glob('*/tree-sitter-go-0.23.4')
def verify(root,dirs,digest):
    names=sorted(str(f.relative_to(root)) for d in dirs for f in (root/d).rglob('*') if f.is_file())
    output=''.join(hashlib.sha256((root/f).read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in names)
    assert hashlib.sha256(output.encode()).hexdigest()==digest
verify(core,['src','include'],'2aaf6169f722a4a51dd0ba417551d8ef876075f504e191b5f36c652a0bd836f7')
verify(go,['src'],'17fe0cbd320bec17bc47ab9896019a0ca7a5fdb9ef88383d919733ec2e50314f')

out.mkdir()
direct=(here.parent/'serial54/probe.c').read_bytes()
assert hashlib.sha256(direct).hexdigest()=='8c79df3094e05028ed13a3f081c1598e120ae45b8d932efa4e2652331aaad23f'
direct=direct.decode()
projection=direct[direct.index('static void projection'):direct.index('int main(void)')]
driver=direct.split('static unsigned count;')[0]+projection+r"""
static TSPoint pt(const char *s,unsigned n){
  TSPoint p={0,0};
  for(unsigned i=0;i<n;i++){
    if(s[i]=='\n'){++p.row;p.column=0;}else ++p.column;
  }
  return p;
}
static TSTree *parse(const char *b,unsigned m,const TSTree *old){
  TSParser *p=ts_parser_new();assert(ts_parser_set_language(p,tree_sitter_go()));
  TSTree *t=ts_parser_parse_string(p,old,b,m);
  assert(t);ts_parser_delete(p);return t;
}
static void nodes(TSNode x){
  TSPoint a=ts_node_start_point(x), b=ts_node_end_point(x);
  unsigned n=ts_node_child_count(x);
  printf("%s/%u/%u/%u/%u/%u/%u/%u/%u/%u%u%u%u ",ts_node_type(x),ts_node_symbol(x),n,
     ts_node_start_byte(x),ts_node_end_byte(x),a.row,a.column,b.row,b.column,
     ts_node_is_error(x),ts_node_is_missing(x),ts_node_is_extra(x),ts_node_is_named(x));
  for(unsigned i=0;i<n;i++){
    const char *field=ts_node_field_name_for_child(x,i);
    if(field)printf("%s=",field);
    nodes(ts_node_child(x,i));
  }
}
static void show(TSTree *t){
  nodes(ts_tree_root_node(t));putchar('\t');projection(t);
}
int main(void){
  unsigned n,m,i,j,k,mode,ar,ac,br,bc,cr,cc,used=0;
  char a[128],b[128];
  while(scanf("%u %u %u %u %u %u %u %u %u %u %u %u",&n,&m,&i,&j,&k,&mode,&ar,&ac,&br,&bc,&cr,&cc)==12){
    assert(n<=128 && m<=128 && i<=j && i<=k && j<=n && k<=m && n-j==m-k && getchar()=='\n');
    assert(fread(a,1,n,stdin)==n && fread(b,1,m,stdin)==m);
    assert(!memcmp(a,b,i) && !memcmp(a+j,b+k,n-j));
    TSPoint x=pt(a,i),y=pt(a,j),z=pt(b,k);
    assert(ar==x.row && ac==x.column && br==y.row && bc==y.column && cr==z.row && cc==z.column);
    assert((used+=mode?6:3)<=30000);
    TSTree *orig=parse(a,n,NULL);
    if(mode)show(orig);
    TSTree *base=ts_tree_copy(orig);
    TSInputEdit e={i,j,k,x,y,z};
    ts_tree_edit(base,&e);
    TSTree *inc=NULL,*fresh=NULL;
    if(mode==2)fresh=parse(b,m,NULL);
    inc=parse(b,m,base);
    if(!fresh)fresh=parse(b,m,NULL);
    show(inc);show(fresh);
    if(mode){
      show(orig);
      TSTree *dup=parse(b,m,NULL);
      TSTree *noop=parse(b,m,fresh);
      TSInputEdit f={0,n,m,{0,0},pt(a,n),pt(b,m)};
      ts_tree_edit(orig,&f);
      TSTree *all=parse(b,m,orig);
      show(dup);show(noop);show(all);
      ts_tree_delete(dup);ts_tree_delete(noop);ts_tree_delete(all);
    }
    ts_tree_delete(orig);ts_tree_delete(base);ts_tree_delete(inc);ts_tree_delete(fresh);
  }
  assert(feof(stdin));
}
"""
(out/'driver.c').write_text(driver)
print(sys.version,flush=True)
subprocess.run(['cc','--version'],check=True)
subprocess.run(['cc','-O0','-std=gnu11','-I',go/'src','-I',core/'include','-I',core/'src',core/'src/lib.c',go/'src/parser.c',out/'driver.c','-o',out/'probe'],check=True)
print(hashlib.sha256((out/'probe').read_bytes()).hexdigest())
