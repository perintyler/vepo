use std::io::{self,Read};
use syn::{Item,UseTree};
fn leaves(t:&UseTree,p:&mut Vec<String>) {
    match t {
        UseTree::Path(node)=>{
            p.push(node.ident.to_string());
            leaves(&node.tree,p);
            p.pop();
        }
        UseTree::Group(group)=>for entry in &group.items {leaves(entry,p)},
        UseTree::Name(n)=>{
            let b=n.ident.span().byte_range();
            p.push(n.ident.to_string());
            println!("I {} {} {} {}",b.start,b.end,p.len(),p.join("::"));
            p.pop();
        }
        UseTree::Glob(g)=>{
            let b=g.star_token.span.byte_range();
            p.push("*".to_string());
            println!("G {} {} {} {}",b.start,b.end,p.len(),p.join("::"));
            p.pop();
        }
        UseTree::Rename(r)=>{
            let b=r.ident.span().byte_range();
            p.push(r.ident.to_string());
            p.push(r.rename.to_string());
            println!("R {} {} {} {}",b.start,b.end,p.len()-1,p.join("::"));
            p.pop();
            p.pop();
        }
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
                    let id=match item {
                        Item::Use(u)=>{
                            if u.leading_colon.is_none(){leaves(&u.tree,&mut Vec::new());}
                            continue
                        }
                        Item::Struct(s)=>&s.ident, Item::Enum(s)=>&s.ident,
                        Item::Trait(s)=>&s.ident, Item::Union(s)=>&s.ident,
                        Item::Mod(s)=>&s.ident, Item::Type(s)=>&s.ident,
                        Item::Const(s)=>&s.ident, Item::Static(s)=>&s.ident,
                        Item::Fn(f)=>&f.sig.ident,
                        _=>continue,
                    };
                    let b=id.span().byte_range();
                    println!("D {} {} 1 {}",b.start,b.end,id);
                }
            }
        }
    }
}
