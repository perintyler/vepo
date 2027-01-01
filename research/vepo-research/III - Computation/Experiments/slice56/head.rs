#![allow(dead_code)]
use std::cell::RefCell;
use std::collections::HashMap;
pub type SyntaxIssue = String;
type ParseResult = Result<Option<String>, &'static str>;
pub type Outcome = ();
#[derive(Default, Debug)]
pub struct ChoiceWork {
    trace: TraceWork,
}
#[derive(Debug)]
pub struct EditMenu {
    start: usize,
    end: usize,
    words: Vec<String>,
}
mod go_classes {
    pub fn pinned() -> bool {
        true
    }
}
fn accepts(mask: u128, b: u8) -> bool {
    mask >> b & 1 == 1
}
struct Document<'a> {
    data: &'a [u8],
}
struct File {
    data: Vec<u8>,
}
fn plan(_: &Document, _: &[u8], _: &[EditMenu], _: &mut ChoiceWork) -> Result<(), String> {
    Ok(())
}
fn replacements<'a>(m: &'a [EditMenu], v: &'a [usize]) -> (&'a [EditMenu], &'a [usize]) {
    (m, v)
}
impl Document<'_> {
    fn replace(&self, &(m, v): &(&[EditMenu], &[usize])) -> Result<File, String> {
        let mut data = self.data.to_vec();
        for (i, &j) in m.iter().zip(v) {
            data[i.start..i.end].copy_from_slice(i.words[j].as_bytes());
        }
        Ok(File { data })
    }
}
#[derive(Default)]
struct Oracle {
    values: HashMap<Vec<u8>, (Vec<String>, Option<String>)>,
    calls: usize,
    fail: Option<usize>,
    bad: bool,
}
thread_local! {static ORACLE:RefCell<Oracle>=RefCell::default();}
fn logged_go_syntax(source: &[u8], mut log: impl FnMut(bool, &str)) -> ParseResult {
    ORACLE.with_borrow_mut(|o| {
        assert!(o.calls < 20000);
        o.calls += 1;
        if o.fail == Some(o.calls) {
            return Err("injected");
        }
        let (starts, result) = o.values.get(source).expect("unexpected source");
        if o.bad {
            log(true, "lex_internal state:165, row:0, column:0");
        }
        for start in starts {
            log(true, start)
        }
        Ok(result.clone())
    })
}
