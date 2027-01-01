from imports548 import *
assert expand(b'pub(crate) use crate::m::{self as A,X as Y,n::{Z, W,}};')==[('crate','m'),('crate','m','X'),('crate','m','n','Z'),('crate','m','n','W')]
for b in [b'use p::*;',b'use ::a::b;',b'use a /*x*/ ::foo;',b'use foo::{x y};']:
    try:expand(b)
    except ValueError:pass
    else:assert False
D={('vepo_a',):'lib',('vepo_b',):'other',('vepo_a','x'):'x'}
for buf,pair in [(b'use super::A;',('lib','A')),(b'use self::A;',('x','A')),(b'use vepo_b::Thing as T;',('other','Thing')),(b'use crate::x::r#type;',('x','type')),(b'use other::Z;',None)]:
    assert endpoint(expand(buf)[0],('vepo_a','x'),D)==pair
print('ok')
