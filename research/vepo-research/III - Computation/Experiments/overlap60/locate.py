from pathlib import Path
import sys,hashlib,shutil,subprocess
here=Path(__file__).resolve().parent
prev=here.parent/'planes59'
for r in (prev/'evidence.sha').read_text().splitlines():
    h,n=r.split()
    assert hashlib.sha256((prev/n).read_bytes()).hexdigest()==h
tmp=Path(sys.argv[1])
# Copy generated sources of the verified amended planes59 build only.
seed=Path(sys.argv[2])
for name in ('include','src'):shutil.copytree(seed/name,tmp/name)
for name in ('go.c','experiment.c'):shutil.copy(seed/name,tmp/name)
def edit(f,a,b):
    p=tmp/f
    s=p.read_text()
    assert s.count(a)==1,a
    p.write_text(s.replace(a,b))
edit('src/length.h','static inline Length length_add(Length len1, Length len2) {','''#include <stdio.h>
extern int compressing;
#define length_add(a,b) traced_sum(a,b,__func__,__LINE__)
static inline Length traced_sum(Length len1, Length len2,const char* name,int line) {
 if(len1.extent.active & len2.extent.active)
   fprintf(stderr,"overlap %s %d stage %d left %u %llu right %u %llu\\n", name,line,compressing,
   len1.bytes,(unsigned long long)len1.extent.active,len2.bytes,(unsigned long long)len2.extent.active);''')
edit('src/subtree.c','void ts_subtree_compress(', 'int compressing;\nvoid ts_subtree_compress(')
edit('src/subtree.c','    ts_subtree_summarize_children(grandchild, language);','    compressing=1;\n    ts_subtree_summarize_children(grandchild, language);')
edit('src/subtree.c','    ts_subtree_summarize_children(tree, language);','    ts_subtree_summarize_children(tree, language);\n    compressing=0;')
go,=(Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4')
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',tmp/'experiment.c','-o',tmp/'probe'],check=True)
