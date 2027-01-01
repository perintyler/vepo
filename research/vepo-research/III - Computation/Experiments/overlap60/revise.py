from pathlib import Path
import sys,hashlib
here=Path(__file__).resolve().parent
for row in (here/'seed.sha').read_text().splitlines():
    sha,path=row.split()
    assert hashlib.sha256((Path(sys.argv[2])/path).read_bytes()).hexdigest()==sha
script=(here/'locate.py').read_text()
exec(script.split("edit('src/length.h'")[0])
edit('src/subtree.h','  bool depends_on_column: 1;', '  bool stale_size: 1;\n  bool depends_on_column: 1;')
edit('src/subtree.h','    return self.ptr->size;', '''    if(self.ptr->stale_size)rejects|=262144;
    return self.ptr->size;''')
edit('src/subtree.c','void ts_subtree_compress(','''unsigned stale,discarded,peakstale;
int compressing,may_defer,collision;
void ts_subtree_compress(''')
edit('src/subtree.c','    ts_subtree_summarize_children(grandchild, language);','    compressing=1;\n    ts_subtree_summarize_children(grandchild, language);')
edit('src/subtree.c','    ts_subtree_summarize_children(tree, language);','    ts_subtree_summarize_children(tree, language);\n    compressing=0;')
edit('src/point.h','  if(a.active & b.active)rejects|=4;','''  extern int may_defer,collision;
  if(a.active & b.active){
      if(may_defer)collision=1; else rejects|=4;
  }''')
edit('src/subtree.c','  self.ptr->named_child_count = 0;', '''  if(self.ptr->stale_size){
    if(!compressing || !self.ptr->child_count || !stale) rejects|=524288;
    --stale; ++discarded;
    self.ptr->stale_size=false;
  }
  self.ptr->named_child_count = 0;''')
edit('src/subtree.c','    Subtree child = children[i];\n\n    if (\n      self.ptr->size.extent.row', '''    Subtree child = children[i];
    if(ts_subtree_depends_on_column(child))rejects|=524288;

    if (
      self.ptr->size.extent.row''')
edit('src/subtree.c','      self.ptr->size = length_add(self.ptr->size, ts_subtree_total_size(child));','''      Length rhs=ts_subtree_total_size(child);
      collision=0;
      may_defer=compressing;
      self.ptr->size=length_add(self.ptr->size,rhs);
      may_defer=0;
      if(collision && !self.ptr->stale_size){
        self.ptr->stale_size=true;
        if(++stale>peakstale)peakstale=stale;
      }''')
edit('src/subtree.c','    self.ptr->error_cost = plus_score(self.ptr->error_cost,plus_score(','''    if(self.ptr->stale_size)rejects|=262144;
    self.ptr->error_cost = plus_score(self.ptr->error_cost,plus_score(''')
edit('experiment.c','        TSParser *p=ts_parser_new();','''        extern unsigned stale,discarded,peakstale;
        stale=discarded=peakstale=0;
        TSParser *p=ts_parser_new();''')
edit('experiment.c','        uint64_t result=projection(tree,label);','''        if(stale)rejects|=524288;
        fprintf(stderr,"live %u %u %u ",discarded,peakstale,stale);
        uint64_t result=projection(tree,label);''')
exec("go,="+script.split("go,=")[1])

