use proc_macro2::{Span, TokenTree, TokenStream, Delimiter};
use std::io::{self, Read};

fn same(a:Span, b:Span, shift:usize)->bool {
    let x=a.byte_range();
    let y=b.byte_range();
    x.start+shift==y.start && x.end+shift==y.end
}

fn visit(a:TokenTree,b:TokenTree,d:usize,n:&mut usize)->bool {
    *n+=1;
    assert!(*n<=20_000_000);
    if !same(a.span(),b.span(),d){return false;}
    match (a,b) {
        (TokenTree::Ident(x),TokenTree::Ident(y))=>x.to_string()==y.to_string(),
        (TokenTree::Literal(x),TokenTree::Literal(y))=>x.to_string()==y.to_string(),
        (TokenTree::Punct(x),TokenTree::Punct(y))=>x.spacing()==y.spacing() && x.as_char()==y.as_char(),
        (TokenTree::Group(x),TokenTree::Group(y))=>{
            if x.delimiter()==Delimiter::None || x.delimiter()!=y.delimiter() ||
               !same(x.span_open(),y.span_open(),d) || !same(x.span_close(),y.span_close(),d) {return false;}
            let mut j=y.stream().into_iter();
            for t in x.stream(){
                let Some(u)=j.next() else {return false;};
                if !visit(t,u,d,n){return false;}
            }
            j.next().is_none()
        }
        _=>false
    }
}
fn equal(parts:&[String],n:&mut usize)->bool {
    let buf=parts.concat();
    assert!(buf.len()<2_097_152);
    let Ok(tokens)=buf.parse::<TokenStream>() else {return false;};
    let mut actual=tokens.into_iter();
    let mut offset=0;
    for part in parts {
        let stream=part.parse::<TokenStream>().unwrap();
        for t in stream{
            let Some(u)=actual.next() else {return false;};
            if !visit(t,u,offset,n){return false;}
        }
        offset+=part.len();
    }
    actual.next().is_none()
}
fn number(input:&mut dyn Read)->usize {
    let mut n=[0u8;4];
    input.read_exact(&mut n).unwrap();
    u32::from_le_bytes(n) as usize
}
fn main(){
    let mut total=0;
    let mut input=io::stdin().lock();
    loop{
        let k=number(&mut input);
        if k==0{return;}
        let mut parts=Vec::new();
        for _ in 0..k{
            let len=number(&mut input);
            total+=len;
            assert!(total<=40_000_000);
            let mut b=vec![0u8;len];
            input.read_exact(&mut b).unwrap();
            parts.push(String::from_utf8(b).unwrap());
        }
        let mut n=0;
        println!("{} {}",equal(&parts,&mut n) as u8,n);
    }
}
