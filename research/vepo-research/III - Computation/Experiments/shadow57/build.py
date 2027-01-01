import shutil,subprocess,sys,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
tmp=Path(sys.argv[1])
reg=Path.home()/'.cargo/registry/src'
core,=reg.glob('*/tree-sitter-0.25.10')
go,=reg.glob('*/tree-sitter-go-0.23.4')
for source,parts in ((core,['src','include']),(go,['src'])):
    digest=hashlib.sha256()
    for p in sorted((f for part in parts for f in (source/part).rglob('*') if f.is_file()),key=str):
        digest.update(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(source)}\n'.encode())
    print(source.name,digest.hexdigest(),flush=True)
    assert digest.hexdigest() in (here.parent/'serial54/build.log').read_text()
for d in ['src','include']:
    shutil.copytree(core/d,tmp/d)
def sub(path,old,new,count=1):
    f=tmp/path
    s=f.read_text()
    assert s.count(old)==count,(path,old,s.count(old))
    f.write_text(s.replace(old,new))
sub('include/tree_sitter/api.h','} TSPoint;','  uint64_t active;\n} TSPoint;')
sub('include/tree_sitter/api.h','} TSNode;','  uint64_t active;\n} TSNode;')
sub('src/node.c','    subtree,\n    tree,\n','    subtree,\n    tree,\n    position.extent.active,\n')
sub('src/node.c','{self.context[1], self.context[2]}','{self.context[1], self.context[2],self.active}')
sub('src/point.h','#define POINT_ZERO','''extern uint64_t original;
extern unsigned rejects, sums, differences, charges;
extern void shadow_byte(const void *);
extern void shadow_start(const void *);
extern void shadow_raw(const void *);
extern void shadow_move(void *,bool);
static inline TSPoint exact(TSPoint p){
    if(p.active && p.row <= (unsigned)__builtin_popcountll(p.active & original)) rejects|=2;
    return p;
}
static inline unsigned cost_row(TSPoint p,unsigned why){
    ++charges;
    if(p.active)rejects|=why;
    return p.row;
}
#define POINT_ZERO''')
sub('src/point.h','''  if (b.row > 0)
    return point__new(a.row + b.row, b.column);
  else
    return point__new(a.row, a.column + b.column);''','''  ++sums;
  if(a.active & b.active)rejects|=4;
  exact(a); exact(b);
  return exact((TSPoint){a.row+b.row,b.row?b.column:a.column+b.column,a.active|b.active});''')
sub('src/point.h','''  if (a.row > b.row)
    return point__new(a.row - b.row, a.column);
  else
    return point__new(0, (a.column >= b.column) ? a.column - b.column : 0);''','''  ++differences;
  if((b.active & ~a.active)||a.row<b.row)rejects|=8;
  return exact((TSPoint){a.row>b.row?a.row-b.row:0,
    a.row>b.row?a.column:(a.column>=b.column?a.column-b.column:0), a.active & ~b.active});''')
sub('src/subtree.c','  bool is_inline = (','  if (padding.extent.active) rejects|=16;\n  exact(size.extent);\n  bool is_inline = (')
sub('src/subtree.c','ERROR_COST_PER_SKIPPED_LINE * self.ptr->size.extent.row','ERROR_COST_PER_SKIPPED_LINE * cost_row(self.ptr->size.extent,32)')
sub('src/parser.c','ts_subtree_total_size(lookahead).extent.row * ERROR_COST_PER_SKIPPED_LINE','cost_row(ts_subtree_total_size(lookahead).extent,64) * ERROR_COST_PER_SKIPPED_LINE')
sub('src/parser.c','(position.extent.row - entry.position.extent.row) * ERROR_COST_PER_SKIPPED_LINE','(cost_row((TSPoint){position.extent.row,0,position.extent.active^entry.position.extent.active},128) - entry.position.extent.row) * ERROR_COST_PER_SKIPPED_LINE')
sub('src/parser.c','first_error_character = self->lexer.data.lookahead;','shadow_raw(&self->lexer);\n      first_error_character = self->lexer.data.lookahead;')
for fn in ['void ts_lexer_start(Lexer *self)', 'void ts_lexer_reset(Lexer *self, Length position)','void ts_lexer_finish(Lexer *self, uint32_t *lookahead_end_byte)']:
    sub('src/lexer.c',fn+' {',fn+' {\n  shadow_start(self);')
sub('src/lexer.c','void ts_lexer_reset(Lexer *self, Length position) {','void ts_lexer_reset(Lexer *self, Length position) {\n  extern void shadow_abs(const void *);shadow_abs(&position);')
sig='static void ts_lexer__mark_end(TSLexer *_self) {'
sub('src/lexer.c',sig,sig+'\n  shadow_start(_self);')
sig='static void ts_lexer__do_advance(Lexer *self, bool skip) {'
sub('src/lexer.c',sig,sig+'\n  shadow_move(self,skip);')
go_src=(go/'src/parser.c').read_text()
start=go_src.index('static bool ts_lex(')
split=go_src.index('static bool ts_lex_keywords(')
pat='  eof = lexer->eof(lexer);'
assert go_src.count(pat)==2
def log(s,offset):
    return s.replace(pat,pat+f'\n  observe_step(lexer, state+{offset},lookahead);')
(tmp/'go.c').write_text(go_src[:start]+'extern void observe_step(const void*,int,int);\n'+log(go_src[start:split],0)+log(go_src[split:],165))
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',here/'probe.c','-o',tmp/'probe'],check=True)

