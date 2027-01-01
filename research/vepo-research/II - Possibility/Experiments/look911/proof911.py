from rust_observations import ARCHIVES,Path,sha256
from tarfile import open as archive
import json
def get(name):
    x,=(Path.home()/'.cargo/registry/cache').glob('*/'+name+'.crate')
    assert sha256(x.read_bytes()).hexdigest()==ARCHIVES[name]
    with archive(x) as t:
        return {k.name.split('/src/',1)[1]:t.extractfile(k).read() for k in t if k.isfile() and '/src/' in k.name and k.name.endswith('.rs')}
src=get('syn-3.0.10')
for f,words in {
    'file.rs':['attrs: input.call(Attribute::parse_inner)?','while !input.is_empty()', 'items.push(input.parse()?);'],
    'attr.rs':['while input.peek(Token![#]) && input.peek2(Token![!])'],
    'buffer.rs':['Entry::End(-(entries.len() as isize), 0)','match unsafe { &*self.ptr.add(1) }','ptr::eq(self.ptr, self.scope)','unsafe { &*self.ptr }'],
    'parse.rs':['state.check_unexpected()?;', 'fn inner_unexpected('],
    'item.rs':['impl Parse for Item {','parse_rest_of_item(begin, attrs, input)']}.items():
    for word in words:assert word.encode() in src[f]
for f in sorted(src):
    if f not in ['buffer.rs','file.rs','parse.rs','item.rs','lib.rs','attr.rs','error.rs','meta.rs']:continue
    print(f,sha256(src[f]).hexdigest())
for marker in [b'.prev_span(',b'.byte_range(',b'.source_text(',b'.ptr.add(']:
    print(marker,sorted((f,src[f].count(marker)) for f in src if marker in src[f]))
