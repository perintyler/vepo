// Substitute binder types for the isolated unmodified radix.rs.
extern crate self as vepo_core;
extern crate self as vepo_direct;
use std::{
    cell::Cell,
    collections::{HashMap, HashSet},
};
type ProjectError = &'static str;
fn refuse(s: &'static str) -> ProjectError {
    s
}
pub mod store {
    pub mod drafts {
        pub struct Document<'a> {
            pub data: Vec<u8>,
            pub executable: bool,
            pub path: &'a str,
        }
        impl Document<'_> {
            pub fn flat_bytes(&self) -> Option<&[u8]> {
                Some(&self.data)
            }
            pub fn size(&self) -> usize {
                self.data.len()
            }
        }
    }
}
pub mod source {
    pub enum Leaf {
        File(Vec<u8>, bool),
        Absent,
    }
}
use source::Leaf;
use store::drafts::Document;
struct FrozenText(Vec<u8>);
impl FrozenText {
    fn chunk_at(&self, i: usize) -> &[u8] {
        &self.0[i..]
    }
}
thread_local! {
 static PROBES:Cell<usize>=const{Cell::new(0)};
 static FINISHED:Cell<usize>=const{Cell::new(0)};
 static FAULT:Cell<bool>=const{Cell::new(false)};
}
mod tests {
    pub mod object_replay {
        pub fn comparison(_: usize) {}
        pub fn probe(_: bool) {
            crate::PROBES.set(crate::PROBES.get() + 1);
        }
    }
}
fn document<'a>(
    path: &'a str,
    _: Option<()>,
    read: impl FnOnce() -> Result<Leaf, ProjectError>,
) -> Result<Document<'a>, ProjectError> {
    let Leaf::File(data, executable) = read()? else {
        return Err("absent");
    };
    if data.contains(&0) {
        return Err("nul");
    }
    if std::str::from_utf8(&data).is_err() {
        return Err("utf8");
    }
    Ok(Document {
        data,
        executable,
        path,
    })
}
fn freeze_document(doc: Document<'_>) -> Result<FrozenText, ProjectError> {
    if FAULT.get() && FINISHED.get() == 1 {
        return Err("finalize");
    }
    FINISHED.set(FINISHED.get() + 1);
    Ok(FrozenText(doc.data))
}
mod radix;
const VALUES: [&[u8]; 9] = [
    b"aa00", b"aa01", b"ab00", b"bb00", b"ba00", b"", b"x\0\xff", b"\xff", b"missing",
];
fn apply(pool: &mut radix::Witnesses, seq: &[usize], fault: bool) -> Result<usize, ProjectError> {
    FINISHED.set(0);
    FAULT.set(fault);
    let mut txn = pool.begin();
    let mut slots = Vec::new();
    for (i, &v) in seq.iter().enumerate() {
        PROBES.set(0);
        let leaf = if v == 8 {
            Leaf::Absent
        } else {
            Leaf::File(VALUES[v].to_vec(), i % 2 == 0)
        };
        let found = txn.project("x.rs", leaf);
        assert!(PROBES.get() <= VALUES[v].len());
        slots.push(found?);
    }
    txn.commit()?;
    for (i, (slot, mode)) in slots.into_iter().enumerate() {
        assert_eq!(pool.text(slot).chunk_at(0), VALUES[seq[i]]);
        assert_eq!(mode, i % 2 == 0);
    }
    Ok(FINISHED.get())
}
fn main() {
    let mut outcomes = HashMap::new();
    for raw in 0..9usize.pow(4) {
        let seq = [raw % 9, raw / 9 % 9, raw / 81 % 9, raw / 729];
        let distinct: HashSet<_> = seq.iter().copied().filter(|v| *v > 1 && *v < 6).collect();
        for fault in [false, true] {
            let mut pool = radix::Witnesses::default();
            assert_eq!(apply(&mut pool, &[0, 1], false), Ok(2));
            let nodes = pool.nodes();
            let error = seq.iter().find_map(|v| match v {
                6 => Some("nul"),
                7 => Some("utf8"),
                8 => Some("absent"),
                _ => None,
            });
            let expected = if let Some(e) = error {
                Err(e)
            } else if fault && distinct.len() >= 2 {
                Err("finalize")
            } else {
                Ok(distinct.len())
            };
            let result = apply(&mut pool, &seq, fault);
            assert_eq!(result, expected, "{seq:?}");
            *outcomes
                .entry(result.err().unwrap_or("success"))
                .or_insert(0usize) += 1;
            if result.is_err() {
                assert_eq!(nodes, pool.nodes());
                assert_eq!(FINISHED.get(), usize::from(result == Err("finalize")));
            }
            assert_eq!(apply(&mut pool, &[0, 1], false), Ok(0));
            assert_eq!(
                apply(&mut pool, &[2, 3, 4, 5], false),
                Ok(4 - result.unwrap_or(0))
            );
            assert!(pool.nodes() <= 2 * 6 - 2);
            assert_eq!(apply(&mut pool, &[5, 4, 3, 2, 1, 0], false), Ok(0));
        }
    }
    let mut summary: Vec<_> = outcomes.into_iter().collect();
    summary.sort();
    println!("{summary:?}");
}
