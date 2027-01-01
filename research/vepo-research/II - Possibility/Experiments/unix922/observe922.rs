//! Read inert Rust buffers. Emit kind, byte range, arity or path length, and identifiers.
//! D is a declaration, A a free function, C a call, S a named struct,
//! E an initializer, U an update, and I/R/G a plain, renamed or glob import.
use std::io::{self, Read};
use syn::visit::{self, Visit};
use syn::{Expr, ExprCall, ExprStruct, Fields, Item, Member, UseTree};
fn leaves(t: &UseTree, p: &mut Vec<String>) {
    match t {
        UseTree::Path(node) => {
            p.push(node.ident.to_string());
            leaves(&node.tree, p);
            p.pop();
        }
        UseTree::Group(group) => {
            for entry in &group.items {
                leaves(entry, p)
            }
        }
        UseTree::Name(n) => {
            let b = n.ident.span().byte_range();
            p.push(n.ident.to_string());
            println!("I {} {} {} {}", b.start, b.end, p.len(), p.join("::"));
            p.pop();
        }
        UseTree::Glob(g) => {
            let b = g.star_token.span.byte_range();
            p.push("*".to_string());
            println!("G {} {} {} {}", b.start, b.end, p.len(), p.join("::"));
            p.pop();
        }
        UseTree::Rename(r) => {
            let b = r.ident.span().byte_range();
            p.push(r.ident.to_string());
            p.push(r.rename.to_string());
            println!("R {} {} {} {}", b.start, b.end, p.len() - 1, p.join("::"));
            p.pop();
            p.pop();
        }
    }
}

struct Expressions;
impl<'s> Visit<'s> for Expressions {
    fn visit_expr_call(&mut self, node: &'s ExprCall) {
        if let Expr::Path(p) = node.func.as_ref() {
            if p.qself.is_none() && p.path.leading_colon.is_none() {
                let v = &p.path.segments;
                let a = v.first().unwrap().ident.span().byte_range();
                let b = v.last().unwrap().ident.span().byte_range();
                let name = v
                    .iter()
                    .map(|x| x.ident.to_string())
                    .collect::<Vec<_>>()
                    .join("::");
                println!("C {} {} {} {}", a.start, b.end, node.args.len(), name);
            }
        }
        visit::visit_expr_call(self, node)
    }
    fn visit_expr_struct(&mut self, node: &'s ExprStruct) {
        if node.qself.is_none() && node.path.leading_colon.is_none() {
            let path = &node.path.segments;
            let lo = path.first().unwrap().ident.span().byte_range().start;
            let hi = path.last().unwrap().ident.span().byte_range().end;
            let mut names = path.iter().map(|x| x.ident.to_string()).collect::<Vec<_>>();
            let k = names.len();
            for field in &node.fields {
                match &field.member {
                    Member::Named(id) => names.push(id.to_string()),
                    _ => {
                        visit::visit_expr_struct(self, node);
                        return;
                    }
                }
            }
            let kind = if node.rest.is_some() { "U" } else { "E" };
            println!("{} {} {} {} {}", kind, lo, hi, k, names.join("::"));
        }
        visit::visit_expr_struct(self, node)
    }
}

fn attrs(item:&Item) -> &[syn::Attribute] {
    match item {
        Item::Const(v)=>&v.attrs,
        Item::Enum(v)=>&v.attrs,
        Item::ExternCrate(v)=>&v.attrs,
        Item::Fn(v)=>&v.attrs,
        Item::ForeignMod(v)=>&v.attrs,
        Item::Impl(v)=>&v.attrs,
        Item::Macro(v)=>&v.attrs,
        Item::Mod(v)=>&v.attrs,
        Item::Static(v)=>&v.attrs,
        Item::Struct(v)=>&v.attrs,
        Item::Trait(v)=>&v.attrs,
        Item::TraitAlias(v)=>&v.attrs,
        Item::Type(v)=>&v.attrs,
        Item::Union(v)=>&v.attrs,
        Item::Use(v)=>&v.attrs,
        _=>panic!("unsupported top-level item"),
    }
}
fn visible(item:&Item, stats:&mut [usize;5], mode:&str)->bool {
    let mut mask=3u8;
    for attr in attrs(item){
        if attr.path().is_ident("cfg_attr") {stats[3]+=1;}
        if attr.path().is_ident("cfg"){
            let syn::Meta::List(m)=&attr.meta else{panic!("cfg syntax")};
            let text=m.tokens.to_string();
            match text.as_str(){
                "unix"=>{stats[0]+=1;mask&=1;}
                "not (unix)"=>{stats[1]+=1;mask&=2;}
                _=>stats[2]+=1,
            }
        }
    }
    stats[4]+=1;
    match mode{
        "--unix"=>mask&1!=0,
        "--nonunix"=>mask&2!=0,
        _=>true,
    }
}
fn main() {
    let mode=std::env::args().nth(1).unwrap_or_default();
    let summaries = std::env::args().nth(1).as_deref() == Some("--summary");
    let mut reader = io::stdin().lock();
    let mut n = [0u8; 4];
    let mut total = 0usize;
    loop {
        reader.read_exact(&mut n).unwrap();
        let len = u32::from_le_bytes(n) as usize;
        if len == 0 {
            break;
        }
        total += len;
        assert!(len < 1 << 21 && total <= 40000000);
        let mut data = vec![0u8; len];
        reader.read_exact(&mut data).unwrap();
        let text = std::str::from_utf8(&data).unwrap();
        if summaries {
            let code = match syn::parse_file(text) {
                Err(_) => -1,
                Ok(file) if file.shebang.is_some() => -2,
                Ok(file) => {
                    i32::from(!file.attrs.is_empty()) + 2 * i32::from(!file.items.is_empty())
                }
            };
            println!("{code}");
            continue;
        }
        match syn::parse_file(text) {
            Err(err) => println!(
                "file 1 {} {:?}",
                err.span().byte_range().start,
                err.to_string()
            ),
            Ok(mut file) => {
                let mut stats=[0usize;5];
                file.items.retain(|i| visible(i,&mut stats,&mode));
                eprintln!("{} {} {} {} {}",stats[0],stats[1],stats[2],stats[3],stats[4]);
                println!("file 0");
                for item in &file.items {
                    if let Item::Fn(f) = item {
                        let span = f.sig.ident.span().byte_range();
                        if f.sig.variadic.is_none() && f.sig.receiver().is_none() {
                            println!(
                                "A {} {} {} {}",
                                span.start,
                                span.end,
                                f.sig.inputs.len(),
                                f.sig.ident
                            );
                        }
                    }
                    if let Item::Struct(s) = item {
                        if let Fields::Named(fields) = &s.fields {
                            let span = s.ident.span().byte_range();
                            let mut names = vec![s.ident.to_string()];
                            names.extend(
                                fields
                                    .named
                                    .iter()
                                    .map(|x| x.ident.as_ref().unwrap().to_string()),
                            );
                            println!("S {} {} 1 {}", span.start, span.end, names.join("::"));
                        }
                    }
                    let id = match item {
                        Item::Use(u) => {
                            if u.leading_colon.is_none() {
                                leaves(&u.tree, &mut Vec::new());
                            }
                            continue;
                        }
                        Item::Struct(s) => &s.ident,
                        Item::Enum(s) => &s.ident,
                        Item::Trait(s) => &s.ident,
                        Item::Union(s) => &s.ident,
                        Item::Mod(s) => &s.ident,
                        Item::Type(s) => &s.ident,
                        Item::Const(s) => &s.ident,
                        Item::Static(s) => &s.ident,
                        Item::Fn(f) => &f.sig.ident,
                        _ => continue,
                    };
                    let b = id.span().byte_range();
                    println!("D {} {} 1 {}", b.start, b.end, id);
                }
                Expressions.visit_file(&file);
            }
        }
    }
}

