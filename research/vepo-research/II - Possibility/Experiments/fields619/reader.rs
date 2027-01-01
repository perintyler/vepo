use std::io::{self,Read};
use syn::{ExprStruct,Item,Fields,Member};
use syn::visit::{self,Visit};

struct Other;
impl<'s> Visit<'s> for Other {
    fn visit_expr_struct(&mut self,node:&'s ExprStruct) {
        if node.qself.is_none() && node.path.leading_colon.is_none() {
            let path=&node.path.segments;
            let lo=path.first().unwrap().ident.span().byte_range().start;
            let hi=path.last().unwrap().ident.span().byte_range().end;
            let mut names=path.iter().map(|x|x.ident.to_string()).collect::<Vec<_>>();
            let k=names.len();
            for field in &node.fields {
                match &field.member {
                    Member::Named(id)=>names.push(id.to_string()),
                    _=>{visit::visit_expr_struct(self,node); return;}
                }
            }
            let kind=if node.rest.is_some(){"U"}else{"E"};
            println!("{} {} {} {} {}",kind,lo,hi,k,names.join("::"));
        }
        visit::visit_expr_struct(self,node)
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
                    if let Item::Struct(s)=item {
                        if let Fields::Named(fields)=&s.fields {
                            let span=s.ident.span().byte_range();
                            let mut names=vec![s.ident.to_string()];
                            names.extend(fields.named.iter().map(|x|x.ident.as_ref().unwrap().to_string()));
                            println!("S {} {} 1 {}",span.start,span.end,names.join("::"));
                        }
                    }
                }
                Other.visit_file(&file);
            }
        }
    }
}
