"""Run the generated Go DFA for one character, recording the full transition."""
from pathlib import Path
import collections, hashlib, os, re, subprocess, tempfile
src,=list((Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4/src'))
parser=src/'parser.c'
header=src/'tree_sitter/parser.h'
assert hashlib.sha256(parser.read_bytes()).hexdigest()=='3e412fb341a5ccb20455b34a8e3c1068cc064bd044146255fd47442458f5d575'
assert hashlib.sha256(header.read_bytes()).hexdigest()=='a1f6ef161fbaf48a0e10fca90ef5290a062462b307b3898aa562993853b9f80a'
code=parser.read_text()
assert '#define EXTERNAL_TOKEN_COUNT 0' in code
a=code.index('static bool ts_lex(')
b=code.index('static bool ts_lex_keywords(')
c=code.index('static const TSLexMode')
states=[]
for s in [code[a:b],code[b:c]]:
    cases=list(map(int,re.findall(r'^    case (\d+):',s,re.M)))
    assert cases==list(range(len(cases)))
    states.append(len(cases))
    # All accepted symbols are constant per source state.
    assert len(re.findall(r'ACCEPT_TOKEN\(\w+\);',s))==s.count('ACCEPT_TOKEN(')
print('state counts',states)
prefix=r"""
#include <stdio.h>
static int step,skipped,marks,end;
static bool finish(const TSLexer *l) { return end; }
static void mark(TSLexer *l) { ++marks; }
// Retain ADVANCE, ADVANCE_MAP, SKIP, ACCEPT_TOKEN, END_STATE.
// Return just before advance would consume the current input character.
#undef START_LEXER
#define START_LEXER() bool result=false, skip=false, eof=false; \
int32_t lookahead; goto start; next_state: step=state; skipped=skip; \
return result; start: skip=false; lookahead=lexer->lookahead
"""
main=r"""
int main(void) {
  int counts[]={COUNTS};
  for(int ch=0;ch<128;ch++) {
    for(int k=0;k<2;k++) for(end=0;end<2;end++) for(int i=0;i<counts[k];i++) {
      TSLexer l={.lookahead=ch,.result_symbol=65535,.mark_end=mark,.eof=finish};
      step=-1; skipped=marks=0;
      int ret=k?ts_lex_keywords(&l,i):ts_lex(&l,i);
      printf("%d,%d,%d,%d,%d;",step,skipped,marks,l.result_symbol,ret);
    }
    puts("");
  }
}
"""
with tempfile.TemporaryDirectory() as folder:
    out=Path(folder)/'step'
    subprocess.run(['cc','-std=c11','-I',src,'-x','c','-','-o',out],input=code[:a]+prefix+code[a:c]+main.replace('COUNTS',','.join(map(str,states))),text=True,check=True)
    tape=subprocess.check_output([out])
rows=tape.splitlines()
assert len(rows)==128 and all(r.count(b';')==2*sum(states) for r in rows)
print('steps',len(rows)*sum(states)*2,'table',hashlib.sha256(tape).hexdigest())
classes=collections.defaultdict(list)
for ch in range(128): classes[rows[ch]].append(ch)
print('all ASCII classes',len(classes))
for cls in classes.values():
    if len(cls)>1:print(bytes(cls))
