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
import runpy
out.mkdir()
tab=runpy.run_path(str(here.parent/'trace10/generator.py'))['tape']
assert hashlib.sha256(tab).hexdigest()=='0d2b1b95fee23e2bfd412923123c5fbe1cd863ccfb962fd0b73c498dd671f076'
(out/'table').write_bytes(tab)
s=(go/'src/parser.c').read_text()
sig='  eof = lexer->eof(lexer);'
assert s.count(sig)==2
s='extern unsigned visits;\nextern void start_call(const void *,unsigned);\nextern void stop_call(const void *,int);\n'+s.replace(sig,sig+' ++visits;')
for name,k in [('ts_lex',0),('ts_lex_keywords',165)]:
    sig='static bool '+name+'(TSLexer *lexer, TSStateId state) {'
    assert s.count(sig)==1
    s=s.replace(sig,sig[:-2]+';\n'+sig.replace(name,'run_'+name))
    s+=f'\n{sig} start_call(lexer,state+{k}); bool ok=run_{name}(lexer,state); stop_call(lexer,ok); return ok; }}\n'
(out/'go.c').write_text(s)
base=here.parent/'serial54/probe.c'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='8c79df3094e05028ed13a3f081c1598e120ae45b8d932efa4e2652331aaad23f'
direct=base.read_text()
projection=direct[direct.index('static void projection'):direct.index('int main(void)')]
for d in ('src','include'):shutil.copytree(core/d,out/d)
core=out
def inject(file,sig,text):
    p=core/'src'/file
    s=p.read_text()
    assert s.count(sig)==1
    p.write_text('extern unsigned flags,accepts,decisions,slots;\n'+s.replace(sig,sig+'\n    '+text))
inject('parser.c','    if (found_token) break;','flags|=1;')
inject('parser.c','  StackSliceArray pop = ts_stack_pop_count(self->stack, version, count);','if(pop.size!=1 || initial_version_count!=1)flags|=2;')
inject('parser.c','        case TSParseActionTypeRecover: {','flags|=4;')
inject('parser.c','        case TSParseActionTypeAccept: {','++accepts;')
inject('parser.c','    LOG("detect_error lookahead:%s", TREE_NAME(lookahead));','flags|=8;')
inject('stack.c','static bool stack__subtree_is_equivalent(Subtree left, Subtree right) {','flags|=16;')
inject('subtree.c','int ts_subtree_compare(Subtree left, Subtree right, SubtreePool *pool) {','flags|=32;')
inject('parser.c','    bool did_reduce = false;',"""
    unsigned ways=0;
    ++decisions;
    for(unsigned i=0;i<table_entry.action_count;i++){
        TSParseAction a=table_entry.actions[i];
        ++slots;
        if(a.type!=TSParseActionTypeShift || !a.shift.repetition)++ways;
    }
    if(ways!=1)flags|=64;
    if(ts_stack_version_count(self->stack)!=1)flags|=128;
    if(did_reuse)flags|=256;""")

inject('parser.c','  StackSliceArray pop = ts_stack_pop_all(self->stack, version);','if(pop.size!=1 || self->finished_tree.ptr)flags|=512;')
inject('stack.c','bool ts_stack_merge(Stack *self, StackVersion version1, StackVersion version2) {','flags|=1024;')
inject('parser.c','static bool ts_parser__select_tree(TSParser *self, Subtree left, Subtree right) {','flags|=2048;')
inject('stack.c','static bool stack__subtree_is_equivalent(Subtree left, Subtree right) {',"""
    if(left.ptr && right.ptr){
        extern unsigned eq,watch_eq;
        ++eq;
        TSSymbol a=ts_subtree_symbol(left),b=ts_subtree_symbol(right);
        if((a==86 || a==87) && (b==86 || b==87))++watch_eq;
    }""")
inject('subtree.c','    int result = 0;',"""
    extern unsigned cmp,watch_cmp;
    ++cmp;
    TSSymbol a=ts_subtree_symbol(left),b=ts_subtree_symbol(right);
    if((a==86 || a==87) && (b==86 || b==87))++watch_cmp;""")
inject('parser.c','      lookahead = ts_parser__lex(self, version, state);',"""
      if(ts_stack_position(self->stack,version).bytes!=position)flags|=4096;""")
inject('parser.c','          ts_parser__shift(self, version, next_state, lookahead, action.shift.extra);','extern unsigned permit;permit=0;')
sig='          ts_parser__shift(self, version, next_state, lookahead, action.shift.extra);'
p=core/'src/parser.c'
s=p.read_text()
assert s.count(sig)==1
p.write_text(s.replace(sig,"""
          extern unsigned permit;
          if(ts_stack_position(self->stack,version).bytes!=position || did_reuse)flags|=4096;
          permit=1;
"""+sig))
inject('stack.c','    if (subtree.ptr) {\n      node->error_cost += ts_subtree_error_cost(subtree);',"""
      if(ts_subtree_symbol(subtree)==86 || ts_subtree_symbol(subtree)==87){
        extern unsigned permit,pushed;
        ++pushed;
        if(!permit || ts_subtree_missing(subtree) || !ts_subtree_size(subtree).bytes ||
           ts_subtree_is_keyword(subtree) || ts_subtree_child_count(subtree))flags|=8192;
      }""")
inject('stack.c','  if (link.node == self) return;',"""
  if(link.node->position.bytes+(link.subtree.ptr?ts_subtree_total_bytes(link.subtree):0)!=self->position.bytes)flags|=16384;""")
driver=r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <tree_sitter/api.h>
#include "lexer.h"
const TSLanguage *tree_sitter_go(void);
#include "language.h"
unsigned flags,accepts,decisions,slots;
unsigned permit,pushed;
unsigned eq,cmp,watch_eq,watch_cmp;
unsigned visits;
static bool track;
static unsigned state;
void start_call(const void *p,unsigned s){
  const Lexer *l=p;
  state=s;
  if(track)printf("%u,%u,",s,l->current_position.bytes);
}
void stop_call(const void *p,int ok){
  const Lexer *l=p;
  if(track)printf("%u,%d,%u,%u,%d,%d ",l->token_start_position.bytes,
      length_is_undefined(l->token_end_position)?-1:(int)l->token_end_position.bytes,
      l->current_position.bytes,l->data.result_symbol,ok,
      state<165 && !ok?l->data.lookahead:-1);
}
static TSPoint pt(const char *a,unsigned n){
  TSPoint p={0,0};
  for(unsigned i=0;i<n;i++){
    if(a[i]=='\n'){++p.row;p.column=0;}else ++p.column;
  }
  return p;
}
"""+projection+r"""
int main(int argc, char **argv){
  const TSLanguage *lang=tree_sitter_go();
  if(argc>1){
    printf("%u %u %u\n",lang->state_count,lang->token_count,lang->keyword_capture_token);
    for(unsigned j=0;j<lang->token_count;j++){
      TSSymbolMetadata m=lang->symbol_metadata[j];
      printf("%u %u%u%u",j,m.visible,m.named,m.supertype);
      for(unsigned i=0;i<lang->state_count;i++)printf(" %u",ts_language_lookup(lang,i,j));
      putchar('\n');
    }
    return 0;
  }
  unsigned n,k,calls=0;
  char s[1024],a[1024];
  TSTree *base=NULL;
  while(scanf("%u %u",&n,&k)==2){
    assert(n && n<=sizeof s && ++calls<=3600 && getchar()=='\n');
    assert(fread(s,1,n,stdin)==n);
    TSParser *p=ts_parser_new();
    assert(ts_parser_set_language(p,tree_sitter_go()));
    TSTree *old=NULL;
    track=k<2;permit=pushed=0;eq=cmp=watch_eq=watch_cmp=0;visits=flags=accepts=slots=decisions=0;
    if(k==1){
      if(base)ts_tree_delete(base);
      memcpy(a,s,n);
    }else if(k==2){
      old=ts_tree_copy(base);
      unsigned i=n;
      while(i){
        if(a[i-1]==s[i-1]){--i;continue;}
        unsigned j=i;
        while(i && a[i-1]!=s[i-1])--i;
        TSInputEdit e={i,j,j,pt(a,i),pt(a,j),pt(a,j)};
        ts_tree_edit(old,&e);
      }
    }
    TSTree *t=ts_parser_parse_string(p,old,s,n);
    assert(t);
    printf("\t%u\t%u,%u,%u,%u,%u,%u,%u,%u,%u\t",visits,flags,accepts,decisions,slots,eq,cmp,watch_eq,watch_cmp,pushed);
    projection(t);
    if(k==2){ ts_tree_delete(base); memcpy(a,s,n); } base=t;
    if(old)ts_tree_delete(old);
    ts_parser_delete(p);
  }
  if(base)ts_tree_delete(base);
  assert(feof(stdin));
}
"""
(out/'driver.c').write_text(driver)
subprocess.run(['cc','-O0','-std=gnu11','-I',go/'src','-I',core/'include','-I',core/'src',core/'src/lib.c',out/'go.c',out/'driver.c','-o',out/'probe'],check=True)

