// Standalone driver for the unmodified saved radix.rs. This models the
// binder's admission boundary and excludes the surrounding Vepo store.
use std::collections::{HashMap, HashSet};
use std::sync::Arc;
struct FrozenText(Vec<u8>);
impl FrozenText {
    fn chunk_at(&self, start: usize) -> &[u8] {
        &self.0[start..]
    }
}
struct Parse {
    text: FrozenText,
}
struct File {
    parse: Arc<Parse>,
}
mod radix;
mod tests {
    pub mod object_replay {
        use std::cell::Cell;
        thread_local! {pub static PROBES:Cell<usize>=const{Cell::new(0)};}
        pub fn comparison(_: usize) {}
        pub fn probe() {
            PROBES.set(PROBES.get() + 1);
        }
    }
}

fn main() {
    use tests::object_replay::PROBES;
    let mut index = radix::Witnesses::default();
    let mut valid = HashSet::new();
    let mut live = Vec::new();
    let mut count = 0;
    let mut probes = 0;
    for (word, commit, want) in [
        ("aa00", true, 0),
        ("aa01", true, 4),
        ("ab00", false, 2),
        ("aa00", true, 4),
        ("aa01", true, 4),
        ("ab00", false, 2),
        ("aa02", true, 4),
        ("ab00", true, 2),
        ("ab00", true, 4),
    ] {
        let before = index.nodes();
        let q = word.as_bytes();
        PROBES.set(0);
        let insertion = match index.search(0, q) {
            Ok(found) => {
                assert!(valid.contains(word));
                assert_eq!(found.chunk_at(0), q);
                None
            }
            Err(edit) => {
                assert!(!valid.contains(word));
                Some(edit)
            }
        };
        assert_eq!(PROBES.get(), want);
        probes += want;
        assert_eq!(index.nodes(), before);
        if commit {
            let file = File {
                parse: Arc::new(Parse {
                    text: FrozenText(q.to_vec()),
                }),
            };
            if let Some(plan) = insertion {
                valid.insert(word);
                index.admit(vec![plan], std::slice::from_ref(&file));
            }
            live.push(file);
        } else {
            drop(insertion);
        }
        assert!(index.nodes() < 2 * valid.len());
        for prior in &valid {
            let got = index.search(0, prior.as_bytes()).ok().unwrap();
            assert_eq!(got.chunk_at(0), prior.as_bytes());
        }
        count += 1;
    }
    println!(
        "rollback requests={count} probes={probes} leaves={} nodes={}",
        valid.len(),
        index.nodes()
    );
    let mut index = radix::Witnesses::default();
    let mut valid = HashSet::new();
    let mut count = 0;
    let mut probes = 0;
    // Three sweeps through all 11-bit strings. Every third first-sweep
    // event fails after staging. Later sweeps must distinguish those misses.
    for sweep in 0..3 {
        for i in 0..2048 {
            let q = format!("{:011b}", (i * 1093 + 997 * sweep) % 2048).into_bytes();
            PROBES.set(0);
            match index.search(0, &q) {
                Ok(text) => {
                    assert!(valid.contains(&q));
                    assert_eq!(text.chunk_at(0), &q);
                    assert_eq!(PROBES.get(), q.len());
                }
                Err(plan) => {
                    assert!(!valid.contains(&q));
                    if sweep > 0 || i % 3 != 0 {
                        valid.insert(q.clone());
                        let f = File {
                            parse: Arc::new(Parse {
                                text: FrozenText(q.clone()),
                            }),
                        };
                        index.admit(vec![plan], std::slice::from_ref(&f));
                        live.push(f);
                    }
                }
            }
            assert!(PROBES.get() <= q.len());
            assert!(index.nodes() <= 2 * valid.len());
            count += 1;
            probes += PROBES.get();
        }
    }
    assert_eq!(valid.len(), 2048);
    assert_eq!(index.nodes(), 4095);
    println!(
        "binary requests={count} probes={probes} leaves={} nodes={}",
        valid.len(),
        index.nodes()
    );
}
