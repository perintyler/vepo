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
for name,k in [('ts_lex',0),('ts_lex_keywords',165)]:
    old=f'bool ok=run_{name}(lexer,state);'
    assert s.count(old)==1
    s=s.replace(old,f'extern bool jump(TSLexer*,TSStateId,unsigned,bool(*)(TSLexer*,TSStateId)); bool ok=jump(lexer,state,state+{k},run_{name});')
for base in [0,165]:
    sig='  START_LEXER();\n  eof = lexer->eof(lexer); ++visits;'
    assert sig in s
    s=s.replace(sig,'''  extern unsigned first_boundary;unsigned left=first_boundary;
  START_LEXER();
  if(!left){
    extern unsigned stream_step(TSLexer*,TSStateId*,unsigned,bool*);
    left=stream_step(lexer,&state,BASE,&result);lookahead=lexer->lookahead;
  }
  --left;
  eof = lexer->eof(lexer); ++visits;'''.replace('BASE',str(base)),1)
assert 'lexer->result_symbol' not in s
for text in (s,(go/'src/tree_sitter/parser.h').read_text()):
    for f in ['get_column','is_at_included_range_start']:
        assert '->'+f not in text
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
        if((a>=86 && a<=89) && (b>=86 && b<=89))++watch_eq;
    }""")
inject('subtree.c','    int result = 0;',"""
    extern unsigned cmp,watch_cmp;
    ++cmp;
    TSSymbol a=ts_subtree_symbol(left),b=ts_subtree_symbol(right);
    if((a>=86 && a<=89) && (b>=86 && b<=89))++watch_cmp;""")
inject('parser.c','    ts_language_table_entry(self->language, state, ts_subtree_symbol(cache->token), table_entry);',"""
    extern unsigned force,pending,probes,hits;
    TSSymbol c=ts_subtree_symbol(cache->token);
    if(c>=86 && c<=89){
      ++probes;
      hits+=ts_parser__can_reuse_first_leaf(self,state,cache->token,table_entry);
      if(force){
        if(pending)flags|=4096;
        pending=1;
        return NULL_SUBTREE;
      }
    }""")
inject('parser.c','      lookahead = ts_parser__lex(self, version, state);',"""
      extern unsigned pending,origin;
      if(pending){
        pending=0;
        Subtree prior=self->token_cache.token;
        if(!lookahead.ptr || !prior.data.is_inline || !lookahead.data.is_inline){
            flags|=4096;
        }else{
          if(ts_subtree_parse_state(prior)!=ts_subtree_parse_state(lookahead))++origin;
          if(ts_subtree_symbol(prior)!=ts_subtree_symbol(lookahead)
            || ts_subtree_padding(prior).bytes!=ts_subtree_padding(lookahead).bytes
            || ts_subtree_size(prior).bytes!=ts_subtree_size(lookahead).bytes
            || ts_subtree_lookahead_bytes(prior)!=ts_subtree_lookahead_bytes(lookahead)
            || ts_subtree_extra(prior) || ts_subtree_extra(lookahead)
            || ts_subtree_missing(prior) || ts_subtree_missing(lookahead)
            || ts_subtree_is_keyword(prior) || ts_subtree_is_keyword(lookahead)
            || ts_stack_position(self->stack,version).bytes!=position)flags|=4096;
        }
      }""")
inject('parser.c','    bool did_reduce = false;',"""
    printf("A%u,%u,%u,%u,%u,",state,version,position,ts_stack_version_count(self->stack),table_entry.action_count);
    for(unsigned j=0;j<table_entry.action_count;j++){
      TSParseAction a=table_entry.actions[j];
      printf("%u.",a.type);
      if(a.type==TSParseActionTypeShift)printf("%u.%u.%u.",a.shift.state,a.shift.extra,a.shift.repetition);
      if(a.type==TSParseActionTypeReduce)printf("%u.%u.%d.%u.",a.reduce.symbol,a.reduce.child_count,a.reduce.dynamic_precedence,a.reduce.production_id);
    }
    printf(" ");""")
inject('parser.c','      ++probes;','printf("P%u,%zu ",state,position);')
def wrap(file,head,name,args,params):
    p=core/'src'/file
    s=p.read_text()
    sig=head+name+'('+args+')'
    assert s.count(sig+' {')==1
    s=s.replace(sig+' {',head+'inner_'+name+'('+args+');\n'+sig+' {bool z=inner_'+name+'('+params+');printf("Z'+name+'%d ",z);return z;}\n'+head+'inner_'+name+'('+args+') {')
    p.write_text('#include <stdio.h>\n'+s)
wrap('parser.c','static bool ','ts_parser__select_tree','TSParser *self, Subtree left, Subtree right','self,left,right')
wrap('stack.c','static bool ','stack__subtree_is_equivalent','Subtree left, Subtree right','left,right')
wrap('stack.c','bool ','ts_stack_merge','Stack *self, StackVersion version1, StackVersion version2','self,version1,version2')
editcode=core/'src/subtree.c'
ec=editcode.read_text()
a=ec.index('Subtree ts_subtree_edit(')
b=ec.index('Subtree ts_subtree_last_external_token',a)
part=ec[a:b]
for needle,inc in [('EditEntry entry = array_pop(&stack);','++edit_calls;'),('Subtree *child = &ts_subtree_children(*entry.tree)[i];','if(++child_tests>=15000000)abort();'),('ts_subtree_set_has_changes(&result);','++edit_marks;')]:
    assert part.count(needle)==1
    part=part.replace(needle,needle+inc)
editcode.write_text('extern unsigned edit_calls,child_tests,edit_marks;\n'+ec[:a]+part+ec[b:])
header=core/'src/subtree.h'
sub=header.read_text()
pos=sub.rindex('  bool is_keyword : 1;')
header.write_text(sub[:pos]+sub[pos:].replace('  bool is_keyword : 1;','  bool empty241 : 1;\n  bool bad242 : 1;\n  bool first242 : 1;\n  bool last242 : 1;\n  bool is_keyword : 1;'))
ec=editcode.read_text()
a=ec.index('void ts_subtree_summarize_children(')
b=ec.index('    Subtree child = children[i];',a)
c=ec.index('  self.ptr->named_child_count = 0;',a)
ec=ec[:c]+'  self.ptr->empty241=self.ptr->bad242=self.ptr->first242=self.ptr->last242=false;\n'+ec[c:b]+'''    ++sums241;
    Subtree s242=children[i];
    bool z242=!ts_subtree_total_bytes(s242);
    bool internal242=ts_subtree_child_count(s242)>0;
    bool first242=internal242?s242.ptr->first242:z242;
    bool last242=internal242?s242.ptr->last242:z242;
    bool bad242=internal242?s242.ptr->bad242:(z242 && !ts_subtree_missing(s242) && !ts_subtree_is_error(s242));
    if(!i)self.ptr->first242=first242;
    self.ptr->bad242|=bad242 || (self.ptr->last242 && first242) || (self.ptr->child_count==1 && z242);
    self.ptr->last242=last242;
    if(!ts_subtree_total_bytes(children[i]) || (ts_subtree_child_count(children[i]) && children[i].ptr->empty241))self.ptr->empty241=true;
'''+ec[b:]
needle='MutableSubtree result = ts_subtree_make_mut(pool, *entry.tree);'
assert ec.count(needle)==1
ec=ec.replace(needle,'if(!entry.tree->data.is_inline && entry.tree->ptr->ref_count>1)++clones241;'+needle)
editcode.write_text('extern unsigned sums241,clones241;\n'+ec)
rn=core/'src/reusable_node.h'
h='''typedef struct {unsigned a,b,size,after,key;} Change241;
'''+rn.read_text()
h=h.replace('  uint32_t byte_offset;', '  uint32_t byte_offset, width, cursor;\n  bool marked,cross,edge,covered,first245,origin245;\n  unsigned left,next,hi,limit,ic;')
h=h.replace('static inline ReusableNode reusable_node_new',r'''
#include <assert.h>
#include <stdio.h>
extern Subtree audit_root;
extern unsigned lazy_enabled,diff[1025],count,lazy_cursor,lazy_last,moves233,queries233,answers233,oracle233,paths233,push233,depth233,entry_bytes,prior233,skip237,jump237,succ237,fail237;
extern Change241 edits241[1025];
extern unsigned probes241,prefix245;
static unsigned rank241(unsigned a,unsigned b,unsigned x){
  unsigned l=a,h=b;
  for(unsigned s=1;l<h;s*=2){
    unsigned j=a+s-1<h?a+s-1:h-1;
    ++probes241;
    if(edits241[j].key>=x){h=j;break;}
    l=j+1;
    if(l==h)break;
    j=b>=s && b-s>l?b-s:l;
    ++probes241;
    if(edits241[j].key<x){l=j+1;break;}
    h=j;
  }
  while(l<h){
    unsigned j=(l+h)/2;
    ++probes241;
    if(edits241[j].key<x)l=j+1;else h=j;
  }
  return l;
}
static unsigned endpoint241(unsigned x,unsigned k){
  if(!k)return x;
  Change241 t=edits241[k-1];
  return t.after+(x>t.b?x-t.b:0);
}
static inline void annotate233(ReusableNode *r){
  StackEntry *v=array_back(&r->stack);
  unsigned n=r->stack.size,w=ts_subtree_total_bytes(v->tree),h=ts_subtree_lookahead_bytes(v->tree);
  v->width=w;
  v->marked=ts_subtree_has_changes(v->tree);
  if(lazy_enabled){
    assert(++push233<15000000);
    if(n>depth233)depth233=n;
    entry_bytes=sizeof(*v);
    assert(!ts_subtree_depends_on_column(v->tree));
    unsigned lo=0;
    if(n==1){
      v->limit=w;
      v->ic=w+1;
      v->first245=v->origin245=true;
      lo=!!prefix245;
      v->hi=count;
      v->cross=true;
    }else{
      StackEntry *p=v-1;
      v->left=p->cursor;
      p->cursor+=w;
      lo=p->next;
      v->hi=rank241(lo,p->hi,p->cursor);
      p->next=v->hi;
      unsigned cap=p->cursor+h;
      v->limit=p->limit<cap?p->limit:cap;
      v->cross=w || v->left>p->left || (h && p->cross);
      unsigned ci=p->cursor+(h?h:1);
      v->ic=p->ic<ci?p->ic:ci;
      v->first245=p->first245 && !v->child_index;
      v->origin245=v->first245 || (p->origin245 && !v->left && !w && h);
      v->edge=!w && h && (v->left>p->left || p->edge);
    }
    v->cursor=v->left;
    v->next=lo;
    unsigned l=v->left,b=l+w;
    assert((v->first245?0:endpoint241(l,lo))==v->byte_offset);
    v->width=endpoint241(b,v->hi)-v->byte_offset;
    bool before=lo && (edits241[lo-1].b>l?v->cross:edits241[lo-1].b==l && v->edge);
    v->covered=w && !v->width && ts_subtree_child_count(v->tree) &&
        (skip237==2?!v->tree.ptr->bad242:!v->tree.ptr->empty241);
    v->marked|=before || (prefix245 && v->origin245);
    if(lo<count){
      Change241 e=edits241[lo];
      v->marked|=e.a<(e.a==e.b?v->ic:v->limit);
    }
    if(!w)++moves233;
    if(v->marked && w==v->width)++prior233;
    if(audit_root.ptr){
      Subtree a=audit_root;
      ++oracle233;
      for(unsigned i=1;i<n;++i){
        unsigned j=r->stack.contents[i].child_index;
        assert(j<ts_subtree_child_count(a));
        a=ts_subtree_children(a)[j];
        assert(++paths233<15000000);
      }
      assert(ts_subtree_symbol(a)==ts_subtree_symbol(v->tree));
      assert(ts_subtree_has_changes(a)==v->marked);
      assert(ts_subtree_total_bytes(a)==v->width);
      if(!v->marked && !a.data.is_inline)assert(a.ptr==v->tree.ptr);
    }
  }
  printf("W%u,%u,%u,%u,%d,%u,%d ",v->byte_offset,n,v->child_index,v->width,v->marked,ts_subtree_symbol(v->tree),
    ts_subtree_missing(v->tree)||ts_subtree_is_error(v->tree));
}
static inline bool changed233(ReusableNode *r){
  ++queries233;
  return array_back(&r->stack)->marked;
}
static inline ReusableNode reusable_node_new''')
assert h.count('}));')==3
h=h.replace('}));','}));annotate233(self);')
rn.write_text(h.replace('ts_subtree_total_bytes(last_entry.tree)','last_entry.width'))
pf=core/'src/parser.c'
pc=pf.read_text()
assert pc.count("ts_subtree_has_changes(result)")==1
pc=pc.replace("  while ((result = reusable_node_tree(&self->reusable_node)).ptr) {",'''  bool stable237=false;
  while ((result = reusable_node_tree(&self->reusable_node)).ptr) {''')
pc=pc.replace("    if (reason) {",'''    if (reason) {
      StackEntry *v237=array_back(&self->reusable_node.stack);
      if(skip237 && stable237 && v237->covered){
        assert(v237->marked && v237->width==0);
        ++jump237;
        printf("K%u ",self->reusable_node.stack.size);
        reusable_node_advance(&self->reusable_node);
        continue;
      }''')
pc=pc.replace("        ts_parser__breakdown_top_of_stack(self, version);",'''        bool done237=ts_parser__breakdown_top_of_stack(self,version);
        if(done237){++succ237;printf("S%u ",ts_stack_state(self->stack,version));}
        else {++fail237;stable237=true;}
        assert(!done237 || !stable237);''')
assert pc.count("++jump237")==1 and pc.count("++succ237")==1
pf.write_text(pc.replace('byte_offset + ts_subtree_total_bytes(result)','byte_offset + array_back(&self->reusable_node.stack)->width').replace('ts_subtree_has_changes(result)','changed233(&self->reusable_node)').replace('LOG("reuse_node symbol:%s", TREE_NAME(result));','printf("U%u ",byte_offset);++answers233;'))
driver=r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <tree_sitter/api.h>
#include "lexer.h"
const TSLanguage *tree_sitter_go(void);
#include "language.h"
unsigned flags,accepts,decisions,slots;
unsigned eq,cmp,watch_eq,watch_cmp;
unsigned force,pending,probes,hits,origin;
unsigned visits;
#include <stdlib.h>
typedef struct {
  unsigned char key[8];
  uint16_t q;
  uint8_t n,start,end,lf,ok,symbol;
} Entry;
_Static_assert(sizeof(Entry)==16,"packed cache");
static Entry tab[256];
static unsigned active,shadow,single,doc;
static unsigned calls2,eligible,bypass,tests,cmpbytes,fill,copybytes,evict;
static unsigned reused,hitbytes,positions,lines,adv,extra,failed;
static Length jump_pos(Length p,unsigned k,unsigned mask){
  unsigned v=mask&((1u<<k)-1);
  unsigned col=v?k-(32u-__builtin_clz(v)):p.extent.column+k;
  return (Length){p.bytes+k,{p.extent.row+__builtin_popcount(v),col}};
}
static bool ready(const Lexer *l){
  return l->included_range_count==1 && !l->current_included_range_index &&
    !l->included_ranges[0].start_byte && l->included_ranges[0].end_byte==UINT32_MAX &&
    l->chunk && l->current_position.bytes>=l->chunk_start &&
    l->current_position.bytes-l->chunk_start<l->chunk_size &&
    l->lookahead_size==1 && l->data.lookahead>0 && l->data.lookahead<128 &&
    !l->logger.log && !l->did_get_column;
}
typedef struct {
  unsigned q,next;
  Length delta,start,end;
  TSSymbol symbol;
  bool mark;
} Span;
static unsigned char live[128];
static unsigned changes,mask_reads;
static void set_live(unsigned i,bool exists){
  unsigned h=__builtin_clz(i)-__builtin_clz(128u);
  unsigned at=(i<<h)-128;
  if(exists)live[at]|=1u<<h;
  else live[at]&=~(1u<<h);
  ++changes;
}
typedef struct {uint16_t rows,last;} Point;
static Point point[2048];
static unsigned bad,reg,patches,update,lookup;
static bool invalid(char c){return !c || (unsigned char)c>=128;}
static void pull(unsigned i){
  Point a=point[2*i],b=point[2*i+1];
  point[i]=(Point){a.rows+b.rows,b.last?b.last:a.last};
}
static void seed(const char *s,unsigned n){
  bad=0;
  reg+=n;
  for(unsigned i=0;i<1024;i++){
    if(i<n)bad+=invalid(s[i]);
    point[1024+i]=(i<n && s[i]==10)?(Point){1,i+1}:(Point){0};
  }
  for(unsigned i=1023;i;i--)pull(i);
}
static void write_byte(char *s,unsigned i,char c){
  ++patches;
  bad-=invalid(s[i]);bad+=invalid(c);
  if((s[i]==10)!=(c==10)){
    unsigned j=1024+i;
    point[j]=c==10?(Point){1,i+1}:(Point){0};
    for(j/=2;j;j/=2){pull(j);++update;}
  }
  s[i]=c;
}
static TSPoint location(unsigned i){
  if(i==1024){++lookup;return (TSPoint){point[1].rows,i-point[1].last};}
  unsigned rows=0,last=0;
  for(unsigned j=1024+i;j>1;j/=2){
    ++lookup;
    if(j&1){
      rows+=point[j-1].rows;
      if(!last)last=point[j-1].last;
    }
  }
  return (TSPoint){rows,i-last};
}
static Span tree[256];
static unsigned has_block,check_block,blocks_on,reads,writes,reused_bytes,applied,joined,dropped,checks,first;
static Lexer expected;
static bool predicted;
static unsigned nextq,oldq;
static Length at;
static Length sub(Length a, Length p){
  return (Length){a.bytes-p.bytes,{a.extent.row-p.extent.row,
    a.extent.row==p.extent.row?a.extent.column-p.extent.column:a.extent.column}};
}
static Length plus(Length p,Length a){
  return (Length){a.bytes+p.bytes,{a.extent.row+p.extent.row,
    a.extent.row==0?a.extent.column+p.extent.column:a.extent.column}};
}
static void install(unsigned i,Span v){
  ++writes;
  tree[i]=v;set_live(i,true);
  while((i/=2)){
    ++checks;
    Span *p=&tree[i],*a=&tree[i*2],*b=a+1;
    if(!a->delta.bytes || !b->delta.bytes || a->next!=b->q){
      if(!p->delta.bytes)break;
      p->delta.bytes=0;set_live(i,false);
      continue;
    }
    ++joined;set_live(i,true);
    *p=*a;p->next=b->next;
    p->delta=plus(a->delta,b->delta);
    if(b->start.bytes)p->start=plus(a->delta,b->start);
    if(b->mark){
      p->mark=true;
      p->end=plus(a->delta,b->end);
      p->symbol=b->symbol;
    }
  }
}
static void invalidate(unsigned i,unsigned j){
  if(!blocks_on)return;
  for(unsigned k=i/8;k<=(j-1)/8;k++){
    ++dropped;
    for(unsigned z=128+k;z && tree[z].delta.bytes;z/=2){
      tree[z].delta.bytes=0;set_live(z,false);++checks;
    }
  }
}
static void apply_span(Span b,Lexer *l,bool *result){
  Length p=l->current_position;
  if(b.start.bytes)l->token_start_position=plus(p,b.start);
  if(b.mark){
    *result=true;l->token_end_position=plus(p,b.end);l->data.result_symbol=b.symbol;
  }
  l->current_position=plus(p,b.delta);
  if(b.delta.extent.row){
    l->column_data.value=l->current_position.extent.column;
    l->column_data.valid=true;
  }else if(l->column_data.valid)l->column_data.value+=b.delta.bytes;
  l->data.lookahead=(unsigned char)l->chunk[l->current_position.bytes-l->chunk_start];
}
unsigned stream_step(TSLexer *lex,TSStateId *state,unsigned base,bool *result){
  Lexer *l=(Lexer *)lex;
  if(!active || !blocks_on)return 8;
  if(check_block){
    assert(predicted==*result && nextq==base+*state && !memcmp(&expected,l,sizeof expected));
    check_block=0;
  }
  if(has_block){
    assert(l->current_position.bytes==at.bytes+8 && ready(l));
    Span b={.q=oldq,.next=base+*state,.delta=sub(l->current_position,at)};
    if(l->token_start_position.bytes>at.bytes)b.start=sub(l->token_start_position,at);
    if(!length_is_undefined(l->token_end_position) && l->token_end_position.bytes>=at.bytes){
      b.mark=true;b.end=sub(l->token_end_position,at);b.symbol=l->data.result_symbol;
      assert(b.end.bytes<8 && *result);
    }
    install(128+at.bytes/8,b);has_block=0;
  }
  while(ready(l)){
    unsigned p=l->current_position.bytes;
    unsigned n=l->chunk_size-(p-l->chunk_start);
    if(n<=8 || l->token_start_position.bytes>p ||
       (!length_is_undefined(l->token_end_position) && l->token_end_position.bytes>=p))return 8;
    assert(p%8==0 && p<1024);
    unsigned node=128+p/8;
    ++mask_reads;
    unsigned allowed=live[p/8];
    unsigned lim=31u-__builtin_clz((n-1)/8);
    allowed&=(1u<<(lim+1))-1;
    if(!allowed){
      has_block=1;at=l->current_position;oldq=base+*state;return 8;
    }
    Span b=tree[node>>(31u-__builtin_clz(allowed))];++reads;
    assert(b.delta.bytes && b.delta.bytes<n);
    if(b.q!=base+*state){
      has_block=1;at=l->current_position;oldq=base+*state;return 8;
    }
    ++applied;reused_bytes+=b.delta.bytes;
    if(shadow){
      check_block=1;predicted=*result;nextq=b.next;
      memcpy(&expected,l,sizeof expected);
      apply_span(b,&expected,&predicted);return b.delta.bytes;
    }
    apply_span(b,l,result);
    *state=b.next-base;
  }
  return 8;
}
bool jump(TSLexer *lex, TSStateId state, unsigned q, bool (*run)(TSLexer *, TSStateId)){
  Lexer *l=(Lexer *)lex;
  Length pos=l->current_position;
  ++calls2;
  if(!active || !ready(l) || !length_is_undefined(l->token_end_position) ||
     l->data.result_symbol || memcmp(&l->token_start_position,&pos,sizeof pos)){
    ++bypass;return run(lex,state);
  }
  ++eligible;
  unsigned j=pos.bytes-l->chunk_start;
  const unsigned char *s=(const unsigned char *)l->chunk+j;
  unsigned n=l->chunk_size-j;
  assert(s[0]==l->data.lookahead);
  unsigned index=single?0:((q*137u+s[0]*41u+(n>1?s[1]:0))&255u);
  Entry *a=&tab[index];
  if(a->n && a->q==q && n>=a->n){
    ++tests;cmpbytes+=a->n;
    if(!memcmp(a->key,s,a->n)){
      ++reused;hitbytes+=a->n;positions+=a->ok+2;
      adv+=(a->n-1);lines+=a->lf!=0;failed+=!a->ok;
      Lexer check;
      Lexer *p=l;
      if(shadow){memcpy(&check,l,sizeof check);p=&check;}
      p->current_position=jump_pos(pos,a->n-1,a->lf);
      p->token_start_position=jump_pos(pos,a->start,a->lf);
      if(a->ok)p->token_end_position=jump_pos(pos,a->end,a->lf);
      p->data.result_symbol=a->symbol;
      p->data.lookahead=s[a->n-1];
      if(a->lf){
        p->column_data.value=p->current_position.extent.column;p->column_data.valid=true;
      }else if(p->column_data.valid)p->column_data.value+=(a->n-1);
      if(shadow){
        unsigned v=visits;
        unsigned save=blocks_on;blocks_on=0;
        bool ok=run(lex,state);blocks_on=save;
        extra+=visits-v;
        assert(ok==a->ok);
        assert(!memcmp(&check,l,sizeof check));
      }
      return a->ok;
    }
  }
  bool ok=run(lex,state);
  unsigned delta=l->current_position.bytes-pos.bytes;
  if(delta<n && delta<sizeof a->key && ready(l)){
    assert(ok!=length_is_undefined(l->token_end_position));
    evict+=a->n!=0;
    assert(q<294 && l->data.result_symbol<256);
    a->q=q;a->n=delta+1;
    memcpy(a->key,s,a->n);copybytes+=a->n;++fill;
    a->symbol=l->data.result_symbol;a->ok=ok;
    a->lf=0;
    for(unsigned k=0;k<delta;k++)if(s[k]==10)a->lf|=1u<<k;
    unsigned start=l->token_start_position.bytes-pos.bytes;
    unsigned end=ok?l->token_end_position.bytes-pos.bytes:0;
    assert(start<=delta && end<=delta);
    a->start=start;a->end=end;
  }
  return ok;
}
#include "tree.h"
unsigned edit_calls,child_tests,edit_marks;
static unsigned walked,batched,marked,uniform,zeros,audited,clones,changed,top;
Subtree audit_root;
typedef struct {unsigned a,b,size,after,key;} Change241;
Change241 edits241[1025];
unsigned prefix245,pairs245,zero245,insert245,probes241,sums241,clones241,cert241;
typedef struct {bool first,last,empty,bad;} Guard242;
static Guard242 audit241(Subtree t){
  assert(++cert241<15000000);
  unsigned n=ts_subtree_child_count(t);
  bool z=!ts_subtree_total_bytes(t);
  if(!n)return (Guard242){z,z,z,z&&!ts_subtree_missing(t)&&!ts_subtree_is_error(t)};
  Guard242 g={.bad=z && n==1};
  for(unsigned i=0;i<n;i++){
    Guard242 a=audit241(ts_subtree_children(t)[i]);
    g.empty|=a.empty;
    g.bad|=a.bad || (g.last && a.first);
    if(!i)g.first=a.first;
    g.last=a.last;
  }
  assert(!z || g.bad);
  assert(t.ptr->empty241==g.empty && t.ptr->first242==g.first && t.ptr->last242==g.last && t.ptr->bad242==g.bad);
  return g;
}
unsigned lazy_enabled,diff[1025],count,lazy_cursor,lazy_last,moves233,queries233,answers233,oracle233,paths233,push233,depth233,entry_bytes,prior233,skip237,jump237,succ237,fail237;
static unsigned index_at,previous;
static void batch(Subtree *q, unsigned left,unsigned right,unsigned cap,bool special,SubtreePool *pool){
  assert(right<=1024 && left<=right && cap>=right && left>=previous);
  previous=left;
  while(index_at && diff[index_at-1]<left){--index_at;++top;}
  unsigned end=right+ts_subtree_lookahead_bytes(*q);
  if(end<cap)cap=end;
  special=special && left==right && end>right;
  if(!special && (!index_at || diff[index_at-1]>=cap))return;
  assert(!ts_subtree_depends_on_column(*q));
  clones+=!q->data.is_inline && q->ptr->ref_count>1;
  MutableSubtree m=ts_subtree_make_mut(pool,*q);
  if(m.data.is_inline)m.data.has_changes=true;
  else m.ptr->has_changes=true;
  *q=ts_subtree_from_mut(m);
  ++marked;
  unsigned l=left;
  for(unsigned j=0;j<ts_subtree_child_count(*q);j++){
    assert(++walked<15000000);
    Subtree *c=&ts_subtree_children(*q)[j];
    unsigned r=l+ts_subtree_total_size(*c).bytes;
    assert(r<=right);
    while(index_at && diff[index_at-1]<l){--index_at;++top;}
    bool prior=l==r && l>left && index_at<count && diff[index_at]==l-1;
    if(prior)++zeros;
    batch(c,l,r,cap,special || prior,pool);
    l=r;
  }
}
static void same_tree(Subtree a,Subtree b,unsigned pos){
  ++audited;
  assert(!ts_subtree_depends_on_column(a) && !ts_subtree_depends_on_column(b));
  assert(ts_subtree_symbol(a)==ts_subtree_symbol(b));
  assert(ts_subtree_parse_state(a)==ts_subtree_parse_state(b));
  assert(ts_subtree_lookahead_bytes(a)==ts_subtree_lookahead_bytes(b));
  if(ts_subtree_has_changes(a)!=ts_subtree_has_changes(b)){
    fprintf(stderr,"different marks doc=%u position=%u width=%u lookahead=%u native=%d\n",
       doc,pos,ts_subtree_total_size(a).bytes,ts_subtree_lookahead_bytes(a),ts_subtree_has_changes(a));
    abort();
  }
  Length x=ts_subtree_padding(a),y=ts_subtree_padding(b);
  assert(!memcmp(&x,&y,sizeof x));
  x=ts_subtree_size(a);y=ts_subtree_size(b);
  assert(!memcmp(&x,&y,sizeof x));
  assert(ts_subtree_child_count(a)==ts_subtree_child_count(b));
  for(unsigned j=0;j<ts_subtree_child_count(a);j++){
    Subtree c=ts_subtree_children(a)[j];
    same_tree(c,ts_subtree_children(b)[j],pos);
    pos+=ts_subtree_total_size(c).bytes;
  }
}
static void apply_set(TSTree *old,unsigned n){
  assert(ts_subtree_total_size(old->root).bytes==n);
  assert(old->included_range_count==1 && old->included_ranges[0].start_byte==0 &&
         old->included_ranges[0].end_byte==UINT32_MAX);
  ++batched;
  index_at=count;previous=0;
  SubtreePool pool=ts_subtree_pool_new(0);
  batch(&old->root,0,n,n,false,&pool);
  ts_subtree_pool_delete(&pool);
}
static void finish(void){
  fprintf(stderr,"%u %u %u %u %u %u %u %u %u %u %u %u\n",edit_calls,child_tests,edit_marks,walked,batched,marked,uniform,zeros,audited,clones,changed,top);
  fprintf(stderr,"%u %u %u %u %u %u %u %u %u\n",moves233,queries233,answers233,oracle233,paths233,push233,depth233,entry_bytes,prior233);
  fprintf(stderr,"%u %u %u\n",jump237,succ237,fail237);
  fprintf(stderr,"%u %u %u %u %zu\n",probes241,sums241,clones241,cert241,sizeof(SubtreeHeapData));
  fprintf(stderr,"%u %u %u\n",insert245,zero245,pairs245);
  fprintf(stderr,"%zu %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
     sizeof tab,calls2,eligible,bypass,tests,cmpbytes,fill,copybytes,evict,
     reused,hitbytes,positions,lines,adv,extra,failed,doc);
  fprintf(stderr,"%zu %u %u %u %u %u %u %u %u\n",sizeof tree,reads,writes,applied,reused_bytes,joined,dropped,checks,first);
  fprintf(stderr,"%zu %u %u %u %u %u %u %u\n",sizeof live+sizeof point,reg,patches,update,lookup,changes,mask_reads,bad);
}
unsigned first_boundary;
static bool track;
static unsigned state;
void start_call(const void *p,unsigned s){
  const Lexer *l=p;
  assert(!check_block);has_block=0;state=s;first_boundary=8-l->current_position.bytes%8;
  if(track)printf("%u,%u,",s,l->current_position.bytes);
}
void stop_call(const void *p,int ok){
  const Lexer *l=p;
  assert(!check_block);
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
static void nodes(TSNode n){
    TSPoint a=ts_node_start_point(n),b=ts_node_end_point(n);
    unsigned m=ts_node_child_count(n);
    printf("N%u,%u,%u,%u,%u,%u,%u,%u,%d,%d ",ts_node_symbol(n),
      ts_node_start_byte(n),ts_node_end_byte(n),a.row,a.column,b.row,b.column,m,
      ts_node_is_missing(n),ts_node_is_error(n));
    for(unsigned i=0;i<m;i++)nodes(ts_node_child(n,i));
}
"""+projection+r"""
int main(int argc, char **argv){
  const TSLanguage *lang=tree_sitter_go();
  if(argc>1 && argv[1][0]=='e'){
    for(unsigned j=0;j<lang->token_count;j++){
      for(unsigned i=0;i<lang->state_count;i++){
        TableEntry t;
        ts_language_table_entry(lang,i,j,&t);
        printf("%u %u %u %u",j,i,t.is_reusable,t.action_count);
        for(unsigned k=0;k<t.action_count;k++){
          TSParseAction a=t.actions[k];
          printf(" %u",a.type);
          if(a.type==TSParseActionTypeShift)printf("-%u-%u-%u",a.shift.state,a.shift.extra,a.shift.repetition);
          if(a.type==TSParseActionTypeReduce)printf("-%u-%u-%d-%u",a.reduce.symbol,a.reduce.child_count,a.reduce.dynamic_precedence,a.reduce.production_id);
        }
        putchar('\n');
      }
    }
    return 0;
  }
  force=argc>1 && argv[1][0]=='f';
  if(argc>1 && !force){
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
    if(k==1){ assert(fread(s,1,n,stdin)==n);seed(s,n); }
    blocks_on=getenv("BLOCK")!=NULL;
    ++doc;
    active=getenv("JUMP")!=NULL;
    shadow=getenv("SHADOW")!=NULL;
    single=getenv("ONE")!=NULL;

    TSParser *p=ts_parser_new();
    assert(ts_parser_set_language(p,tree_sitter_go()));
    TSTree *old=NULL;
    track=true;pending=probes=hits=origin=0;eq=cmp=watch_eq=watch_cmp=0;visits=flags=accepts=slots=decisions=0;
    static unsigned prev_n=0;
    lazy_enabled=getenv("LAZY")!=NULL;
    skip237=lazy_enabled && getenv("SKIP");
    if(skip237 && getenv("SOFT"))skip237=2;
    TSTree *mirror=NULL;
    audit_root=NULL_SUBTREE;
    assert(!active && !blocks_on);
    count=prefix245=0;
    TSTree view;
    TSRange range;
    if(k==1){
      if(base)ts_tree_delete(base);
    }else{
      assert(k==2 && base && ts_subtree_total_bytes(base->root)==prev_n);
      assert(scanf("%u",&count)==1 && count<=prev_n+1 && getchar()=='\n');
      changed+=count;
      unsigned x=0,y=0;
      for(unsigned j=0;j<count;j++){
        Change241 *t=&edits241[j];
        assert(scanf("%u %u %u",&t->a,&t->b,&t->size)==3 && getchar()=='\n');
        assert(x<=t->a && t->a<=t->b && t->b<=prev_n && t->size<=n);
        assert(!j || edits241[j-1].a<t->a);
        t->key=t->a;
        if(t->a==t->b){
          assert(t->size);++insert245;
          if(t->a)--t->key;
          else{prefix245=t->size;++zero245;}
        }
        if(j && t->key==edits241[j-1].key && (j>1 || !prefix245))++pairs245;
        t->after=y+(t->a-x)+t->size;
        x=t->b;y=t->after;assert(y<=n);
      }
      assert(y+prev_n-x==n);
      assert(fread(a,1,n,stdin)==n);
      x=y=0;
      old=lazy_enabled?base:ts_tree_copy(base);
      if(lazy_enabled && getenv("AUDIT"))mirror=ts_tree_copy(base);
      for(unsigned j=0;j<count;j++){
        Change241 t=edits241[j];
        assert(!memcmp(s+x,a+y,t.a-x));
        x=t.b;y=t.after;
      }
      assert(!memcmp(s+x,a+y,prev_n-x));
      if(!lazy_enabled || mirror){
        for(unsigned j=count;j-->0;){
          Change241 t=edits241[j];
          TSPoint start=pt(s,t.a), stop=start;
          for(unsigned z=t.after-t.size;z<t.after;z++){
            if(a[z]==10){++stop.row;stop.column=0;}else ++stop.column;
          }
          TSInputEdit e={t.a,t.b,t.a+t.size,start,pt(s,t.b),stop};
          ts_tree_edit(mirror?mirror:old,&e);
        }
      }
      memcpy(s,a,n);
      if(mirror)audit_root=mirror->root;
      assert(base->included_range_count==1 && base->included_ranges[0].start_byte==0 && base->included_ranges[0].end_byte==UINT32_MAX);
      if(prefix245 && lazy_enabled){
        view=*base;
        range=base->included_ranges[0];
        range.start_byte=prefix245;
        range.start_point=pt(s,prefix245);
        view.included_ranges=&range;
        old=&view;
      }
      if(mirror)assert(!memcmp(old->included_ranges,mirror->included_ranges,sizeof(TSRange)));
    }
    prev_n=n;
    TSTree *t=ts_parser_parse_string(p,old,s,n);
    if(mirror)ts_tree_delete(mirror);
    assert(t);if(getenv("AUDIT"))audit241(t->root);if(pending)flags|=4096;
    printf("\t%u\t%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\t",visits,flags,accepts,decisions,slots,eq,cmp,watch_eq,watch_cmp,probes,hits,origin);
    nodes(ts_tree_root_node(t));putchar(9);projection(t);
    if(k==2){ ts_tree_delete(base); } base=t;
    if(!lazy_enabled && old)ts_tree_delete(old);
    ts_parser_delete(p);
  }
  if(base)ts_tree_delete(base);
  assert(feof(stdin));finish();
}
"""
(out/'driver.c').write_text(driver)
subprocess.run(['cc','-O0','-std=gnu11','-I',go/'src','-I',core/'include','-I',core/'src',core/'src/lib.c',out/'go.c',out/'driver.c','-o',out/'probe'],check=True)

