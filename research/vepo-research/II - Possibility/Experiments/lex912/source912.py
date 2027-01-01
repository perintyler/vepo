from proof911 import get,sha256
src=get("proc-macro2-1.0.107")
for f in ['parse.rs','fallback.rs','lib.rs']:
    print(f,sha256(src[f]).hexdigest())
s=src['parse.rs']
for t in ('skip_whitespace','block_comment','leaf_token','ident','literal_nocapture','delimiter_of_raw_string','literal_suffix','character','punct','doc_comment','take_until_newline_or_eof'):
    print(t,s[:s.index(('fn '+t+'(').encode() if t!='doc_comment' else b'fn doc_comment<')].count(b'\n')+1)
