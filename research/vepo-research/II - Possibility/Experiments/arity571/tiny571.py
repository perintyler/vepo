from helper571 import *
A=b'fn f(){} fn g(){let f=||{}; f();}\n'
B=b'fn f(_: &str){} fn g(){f("x");}'
C=b'fn f(_: u8){} fn g(){f("x");}'
D=b'fn g(){s.f(1); foo!(); f(/*x*/1,2,); self::h();}'
E=b'#[cfg(unix)] fn f(){} #[cfg(windows)] fn f(z:i32){}'
F=b'fn g(){f(#[cfg(windows)] 1,2);}'
a,b,c,d,e,f=read_inventory([A,B,C,D,E,F],Work())
print(a,b,c,d,e,f)
assert b==c and ('C',('f',),0) in a
assert d==[('D',('g',),0),('C',('f',),2),('C',('self','h'),0)]
assert e==[('D',('f',),0),('D',('f',),1)]
assert ('C',('f',),2) not in f
