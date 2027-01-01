use std::io::{self,Read};
use syn::{Expr,ExprCall,Item,PathArguments};
use syn::visit::{self,Visit};

struct Other;
impl<'s> Visit<'s> for Other {
    fn visit_expr_call(&mut self,node:&'s ExprCall) {
        if let Expr::Path(p)=node.func.as_ref() {
            if p.qself.is_none() && p.path.leading_colon.is_none() {
                let v=&p.path.segments;
                let a=v.first().unwrap().ident.span().byte_range();
                let b=v.last().unwrap().ident.span().byte_range();
                let kind=if v.iter().any(|x| !matches!(x.arguments,PathArguments::None)){"G"}else{"C"};
                let name=v.iter().map(|x|x.ident.to_string()).collect::<Vec<_>>().join("::");
                println!("{} {} {} {} {}",kind,a.start,b.end,node.args.len(),name);
            }
        }
        visit::visit_expr_call(self,node)
    }
}
fn main() {
    let mut reader=io::stdin().lock();
    let mut n=[0u8;4];
    let mut total=0usize;
    loop {
        reader.read_exact(&mut n).unwrap();
        let len=u32::from_le_bytes(n) as usize;
        if len==0 {break}
        total+=len;
        assert!(len<1<<21 && total<=40000000);
        let mut data=vec![0u8;len];
        reader.read_exact(&mut data).unwrap();
        let text=std::str::from_utf8(&data).unwrap();
        match syn::parse_file(text) {
            Err(err)=>println!("file 1 {} {:?}",err.span().byte_range().start,err.to_string()),
            Ok(file)=>{
                println!("file 0");
                for item in &file.items {
                    if let Item::Fn(f)=item {
                        let span=f.sig.ident.span().byte_range();
                        if f.sig.variadic.is_none() && f.sig.receiver().is_none() {
                            println!("D {} {} {} {}",span.start,span.end,f.sig.inputs.len(),f.sig.ident);
                        }
                    }
                }
                Other.visit_file(&file);
            }
        }
    }
}
