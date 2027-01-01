# Numbered excerpts

Candidate `6ca7603302d148896e26f72b40522095d4de8498433a23609d9029c1767e407c`. Sections prefixed with base come from `git show` at `7734cbc3a323010a68550c624e07a0f270a4056c`.

## composition

`crates/vepo-project/src/live/compose.rs`

~~~~
    1 //! Admission pins and verifies the source before any child can see it.
    2 use anyhow::{ensure, Result};
    3 use std::{collections::BTreeSet, path::Path};
    4 use vepo_core::{store::ReadPins, Delta, OpKind, VepoStore};
    5 use vepo_direct::{
    6     source::{base_kind, Kind, Leaf},
    7     VirtualView,
    8 };
    9 
   10 pub(super) fn prepare<'a>(
   11     root: &Path,
   12     store: &'a VepoStore,
   13     inputs: &[String],
   14 ) -> Result<(String, ReadPins<'a>)> {
   15     let labels: Vec<_> = inputs.iter().map(String::as_str).collect();
   16     let (sources, pins) = store.retain_inputs(&labels)?;
   17     ensure!(!sources.is_empty(), "missing live input");
   18     let oid = &sources[0].base.git_oid;
   19     ensure!(
   20         vepo_direct::resolve_commit_tree_oid(root, oid).is_some(),
   21         "live requires a pinned Git commit"
   22     );
   23     for (source, requested) in sources.iter().zip(inputs) {
   24         ensure!(
   25             source.id.as_str() == requested,
   26             "live input resolved to a different Delta"
   27         );
   28         ensure!(source.conflicts.is_empty(), "unresolved input conflicts");
   29         ensure!(&source.base.git_oid == oid, "mixed Git bases");
   30     }
   31     if sources.len() == 1 {
   32         return Ok((sources[0].id.0.clone(), pins));
   33     }
   34     independent(store, &sources)?;
   35     let mut paths = BTreeSet::new();
   36     for source in &sources {
   37         for op in &source.ops {
   38             ensure!(
   39                 !matches!(
   40                     op.op,
   41                     OpKind::PutSymlink { .. } | OpKind::DeleteFile | OpKind::RenameFile { .. }
   42                 ),
   43                 "live composition requires plain files"
   44             );
   45         }
   46         for path in VirtualView::for_delta(root, source, store.cas()).touched_paths() {
   47             ensure!(paths.insert(path.clone()), "overlapping live paths");
   48             // In particular, never descend into a Git link or submodule.
   49             for (i, _) in path.match_indices('/') {
   50                 ensure!(
   51                     matches!(
   52                         base_kind(root, Some(oid), &path[..i])?,
   53                         Kind::Absent | Kind::Directory
   54                     ),
   55                     "invalid live path prefix"
   56                 );
   57             }
   58             ensure!(
   59                 matches!(
   60                     base_kind(root, Some(oid), &path)?,
   61                     Kind::Absent | Kind::File(_)
   62                 ),
   63                 "expected plain Git file or addition"
   64             );
   65         }
   66     }
   67     // compose_retained validates the combined namespace (including file/dir
   68     // collisions). It resolves labels anew, so check exact ordered IDs again.
   69     let (actual, merged, retained) = vepo_direct::compose_retained(root, store, &labels, "live")?;
   70     ensure!(actual == inputs, "live inputs changed during composition");
   71     ensure!(
   72         merged.conflicts.is_empty() && &merged.base.git_oid == oid,
   73         "invalid live composition"
   74     );
   75     let view = VirtualView::for_delta(root, &merged, store.cas());
   76     ensure!(
   77         view.touched_paths().into_iter().eq(paths),
   78         "live composition changed paths"
   79     );
   80     // A clean algebra result need not preserve ordered structural edits.
   81     for source in &sources {
   82         let author = VirtualView::for_delta(root, source, store.cas());
   83         for path in author.touched_paths() {
   84             let expected = author.leaf(&path)?;
   85             ensure!(
   86                 matches!(expected, Leaf::File(..)) && view.leaf(&path)? == expected,
   87                 "live composition changed bytes or mode at {path}"
   88             );
   89         }
   90     }
   91     Ok((merged.id.0, retained))
   92 }
   93 
   94 // Checking just one LCA misses shared edits hidden by a later revert or join.
   95 fn independent(store: &VepoStore, sources: &[Delta]) -> Result<()> {
   96     let mut edited = BTreeSet::new();
   97     for source in sources {
   98         let mut seen = BTreeSet::new();
   99         let mut todo = vec![source.id.clone()];
  100         while let Some(id) = todo.pop() {
  101             if !seen.insert(id.clone()) {
  102                 continue;
  103             }
  104             let node = store.get_delta(&id)?;
  105             if !node.ops.is_empty() || !node.conflicts.is_empty() {
  106                 ensure!(edited.insert(id), "shared edited live ancestry");
  107             }
  108             todo.extend(node.parents);
  109         }
  110     }
  111     Ok(())
  112 }
~~~~

~~~~
  173     #[test]
  174     fn virtual_source_composition_pins_exact_tree_through_gc() {
  175         let dir = tempfile::tempdir().unwrap();
  176         let root = dir.path();
  177         let (store, base) = fixture(root);
  178         let ids = [
  179             add(&store, &base, "src/x", vec![]),
  180             add(&store, &base, "b", vec![]),
  181         ];
  182         assert_eq!(prepare(root, &store, &ids[..1]).unwrap().0, ids[0]);
  183         let (id, pins) = prepare(root, &store, &ids).unwrap();
  184         let collector = VepoStore::open(root).unwrap();
  185         collector.gc_prune_unreferenced(false).unwrap();
  186         let merged = store.get_delta(&HashId(id.clone())).unwrap();
  187         let view = VirtualView::for_delta(root, &merged, store.cas());
  188         for name in ["src/x", "b"] {
  189             assert_eq!(
  190                 view.leaf(name).unwrap(),
  191                 Leaf::File(name.as_bytes().to_vec(), true)
  192             );
  193         }
  194         for id in &ids {
  195             assert!(store.get_delta(&HashId(id.clone())).is_ok());
  196         }
  197         drop(pins);
  198         collector.gc_prune_unreferenced(false).unwrap();
  199         assert!(store.get_delta(&HashId(id)).is_err());
  200     }
  201 
  202     #[test]
  203     fn virtual_source_refuses_ambiguous_inputs() {
  204         let dir = tempfile::tempdir().unwrap();
  205         let root = dir.path();
  206         let (store, base) = fixture(root);
  207         let a = add(&store, &base, "src", vec![]);
  208         let refuse = |other: String| assert!(prepare(root, &store, &[a.clone(), other]).is_err());
  209         refuse(add(&store, &base, "src/x", vec![]));
  210         refuse(add(&store, &base, "src", vec![]));
  211         #[cfg(unix)]
  212         {
  213             refuse(add(&store, &base, "alias", vec![]));
  214             refuse(add(&store, &base, "alias/x", vec![]));
  215         }
  216         let mut other = base.clone();
  217         other.git_oid = "0".repeat(40);
  218         refuse(add(&store, &other, "different", vec![]));
  219         let sibling = |path| add(&store, &base, path, vec![HashId(a.clone())]);
  220         assert!(prepare(root, &store, &[sibling("x"), sibling("y")]).is_err());
  221         store.set_ref(&a, &HashId(sibling("shadow"))).unwrap();
  222         assert!(prepare(root, &store, &[a]).is_err());
  223     }
  224 
  225     fn rejected_python(body: &[u8]) -> Result<Leaf, vepo_direct::DirectError> {
  226         let dir = tempfile::tempdir().unwrap();
  227         let root = dir.path();
  228         let (store, base) = fixture(root);
  229 
  230         let ops = vepo_lift::lift_file("a.py", Some(b"# seed\n"), Some(body), false, store.cas())
  231             .unwrap();
  232         let a = store
  233             .create_delta(
  234                 None,
  235                 vec![],
  236                 base.clone(),
  237                 ops,
  238                 Provenance::new("test", "order"),
  239             )
  240             .unwrap();
  241         let b = add(&store, &base, "b.txt", vec![]);
  242         let expected = Leaf::File(body.to_vec(), false);
  243         assert_eq!(
  244             VirtualView::for_delta(root, &a, store.cas())
  245                 .leaf("a.py")
  246                 .unwrap(),
  247             expected
  248         );
  249         let (_, merged, _pins) =
  250             vepo_direct::compose_retained(root, &store, &[a.id.as_str(), &b], "test").unwrap();
  251         assert!(merged.conflicts.is_empty());
  252         let projected = VirtualView::for_delta(root, &merged, store.cas()).leaf("a.py");
  253         assert!(prepare(root, &store, &[a.id.0, b]).is_err());
  254         projected
  255     }
  256 
  257     // Regression witnesses for 7734cbc. Both compositions are conflict-free.
  258     // When the algebra is fixed, require exact projection and admission.
  259     #[test]
  260     fn virtual_source_rejects_clean_but_reordered_python() {
  261         let body = b"def aa():\n    return 1\n\n\ndef z():\n    return 7\n\n\ndef b(x=z()):\n    return x\n";
  262         assert_ne!(
  263             rejected_python(body).unwrap(),
  264             Leaf::File(body.to_vec(), false)
  265         );
  266     }
  267 
  268     #[test]
  269     fn virtual_source_rejects_unprojectable_python_anchor() {
  270         let body = b"def z():\n    return 7\n\n\ndef a(x=z()):\n    return x\n";
  271         assert!(matches!(
  272             rejected_python(body),
  273             Err(vepo_direct::DirectError::Lift(vepo_lift::LiftError::ProjectionFailed(path))) if path == "a.py"
  274         ));
  275     }
  276 }
~~~~

## protocol

`crates/vepo-project/src/live/protocol.rs`

~~~~
    1 //! The streaming and finite APIs use the same complete snapshot.
    2 use crate::diagnostic::Diagnostic;
    3 use anyhow::{ensure, Result};
    4 use serde::{Deserialize, Deserializer, Serialize};
    5 use std::collections::HashSet;
    6 
    7 pub const MAX_LINE_BYTES: usize = 65_536;
    8 
    9 #[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
   10 #[serde(deny_unknown_fields)]
   11 pub struct Snapshot {
   12     pub generation: u64,
   13     pub checks: Vec<Check>,
   14 }
   15 
   16 /// Equality includes every execution option, including the order of inputs.
   17 #[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
   18 #[serde(deny_unknown_fields)]
   19 pub struct Check {
   20     pub key: String,
   21     pub inputs: Vec<String>,
   22     pub argv: Vec<String>,
   23     #[serde(
   24         default,
   25         deserialize_with = "installation",
   26         skip_serializing_if = "Option::is_none"
   27     )]
   28     pub installation: Option<String>,
   29     #[serde(default, skip_serializing_if = "Vec::is_empty")]
   30     pub readonly_paths: Vec<String>,
   31 }
   32 
   33 // Only omission selects source-only execution. An explicit null must not
   34 // downgrade a malformed frozen request.
   35 fn installation<'de, D: Deserializer<'de>>(d: D) -> Result<Option<String>, D::Error> {
   36     String::deserialize(d).map(Some)
   37 }
   38 
   39 pub fn validate_jobs(jobs: usize) -> Result<()> {
   40     ensure!((1..=4).contains(&jobs), "live jobs must be between 1 and 4");
   41     Ok(())
   42 }
   43 
   44 fn full_id(id: &str) -> bool {
   45     id.len() == 64
   46         && id
   47             .bytes()
   48             .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
   49 }
   50 
   51 impl Snapshot {
   52     pub fn validate(&self) -> Result<()> {
   53         ensure!(self.generation > 0, "generation must be positive");
   54         ensure!(
   55             (1..=32).contains(&self.checks.len()),
   56             "expected 1 to 32 live checks"
   57         );
   58         let mut keys = HashSet::new();
   59         for check in &self.checks {
   60             ensure!(
   61                 (1..=64).contains(&check.key.len())
   62                     && check
   63                         .key
   64                         .bytes()
   65                         .all(|b| b.is_ascii_alphanumeric() || b"._-".contains(&b)),
   66                 "invalid live check key"
   67             );
   68             ensure!(keys.insert(&check.key), "duplicate live check key");
   69             let mut inputs = HashSet::new();
   70             ensure!(
   71                 (1..=16).contains(&check.inputs.len())
   72                     && check
   73                         .inputs
   74                         .iter()
   75                         .all(|id| full_id(id) && inputs.insert(id)),
   76                 "expected 1 to 16 distinct full Delta IDs"
   77             );
   78             if let Some(id) = &check.installation {
   79                 ensure!(full_id(id), "expected full installation ID");
   80             }
   81             ensure!(
   82                 (1..=128).contains(&check.argv.len())
   83                     && !check.argv[0].trim().is_empty()
   84                     && check.argv.iter().all(|arg| !arg.contains('\0')),
   85                 "invalid live argv"
   86             );
   87             ensure!(check.readonly_paths.len() <= 128, "too many readonly paths");
   88             for path in &check.readonly_paths {
   89                 ensure!(
   90                     vepo_core::validate_rel_path(path)? == *path,
   91                     "expected canonical readonly path"
   92                 );
   93             }
   94         }
   95         // The finite API has no line framing. Bound its decoded request too.
   96         ensure!(
   97             serde_json::to_vec(self)?.len() <= MAX_LINE_BYTES,
   98             "live snapshot too large"
   99         );
  100         Ok(())
  101     }
  102 }
  103 
  104 /// Decode one frame without the terminating LF. Queue admission validates
  105 /// the resulting snapshot for both streaming and finite callers.
  106 pub fn parse_snapshot(line: &[u8]) -> Result<Snapshot> {
  107     ensure!(line.len() <= MAX_LINE_BYTES, "live snapshot too large");
  108     // Decode directly to reject duplicate fields. Derived struct parsers also
  109     // accept positional arrays, so require JSON objects explicitly.
  110     let snapshot: Snapshot = serde_json::from_slice(line)?;
  111     let raw: serde_json::Value = serde_json::from_slice(line)?;
  112     ensure!(
  113         raw["checks"]
  114             .as_array()
  115             .is_some_and(|v| v.iter().all(serde_json::Value::is_object)),
  116         "expected JSON objects for snapshot and checks"
  117     );
  118     Ok(snapshot)
  119 }
  120 
  121 #[derive(Serialize)]
  122 #[serde(tag = "event", rename_all = "snake_case")]
  123 pub enum Event {
  124     Accepted {
  125         generation: u64,
  126     },
  127     Started {
  128         generation: u64,
  129         key: String,
  130         inputs: Vec<String>,
  131         integrated: String,
  132     },
  133     Superseded {
  134         generation: u64,
  135         key: String,
  136         inputs: Vec<String>,
  137     },
  138     Finished {
  139         generation: u64,
  140         started_generation: u64,
  141         key: String,
  142         inputs: Vec<String>,
  143         integrated: String,
  144         diagnostic: Option<Diagnostic>,
  145         error: Option<String>,
  146         stale: bool,
  147     },
  148     Failed {
  149         generation: u64,
  150         started_generation: u64,
  151         key: String,
  152         inputs: Vec<String>,
  153         integrated: String,
  154         diagnostic: Option<Diagnostic>,
  155         error: Option<String>,
  156         stale: bool,
  157     },
  158     Cancelled {
  159         generation: u64,
  160         started_generation: u64,
  161         key: String,
  162         inputs: Vec<String>,
  163         integrated: String,
  164         diagnostic: Option<Diagnostic>,
  165         error: Option<String>,
  166         stale: bool,
  167     },
  168     Summary {
  169         generation: u64,
  170         success: bool,
  171     },
  172 }
~~~~

## queue

`crates/vepo-project/src/live/queue.rs`

~~~~
    1 //! Pure scheduler. The session serializes admission and completion and bounds
    2 //! concurrent starts. We retain one snapshot plus the jobs still occupying lanes.
    3 use std::collections::VecDeque;
    4 
    5 use super::{Check, Snapshot};
    6 use anyhow::{ensure, Result};
    7 
    8 #[derive(Clone, Debug)]
    9 pub(super) struct Job {
   10     pub id: u64,
   11     pub generation: u64,
   12     pub check: Check,
   13     pub stale: bool,
   14 }
   15 
   16 #[derive(Clone, Default)]
   17 pub(super) struct Queue {
   18     generation: u64,
   19     last_id: u64,
   20     pending: VecDeque<Job>,
   21     running: Vec<Job>,
   22     failed: bool,
   23 }
   24 
   25 impl Queue {
   26     pub fn generation(&self) -> u64 {
   27         self.generation
   28     }
   29 
   30     pub fn active(&self) -> usize {
   31         self.running.len()
   32     }
   33 
   34     /// A candidate queue can be prepared privately before replacing the live
   35     /// queue. Unchanged running jobs already have pins owned by their workers.
   36     pub fn pending(&self) -> impl Iterator<Item = &Check> {
   37         self.pending.iter().map(|job| &job.check)
   38     }
   39 
   40     pub fn success(&self) -> bool {
   41         self.generation != 0 && !self.failed && self.pending.is_empty() && self.running.is_empty()
   42     }
   43 
   44     /// Return just the newly superseded jobs. Stale work still occupies its
   45     /// lane until completion, and can never follow a subsequent reversion.
   46     pub fn admit(&mut self, snapshot: Snapshot) -> Result<Vec<Job>> {
   47         snapshot.validate()?;
   48         let Snapshot { generation, checks } = snapshot;
   49         ensure!(
   50             generation > self.generation,
   51             "generation must strictly increase"
   52         );
   53         ensure!(
   54             self.last_id.checked_add(checks.len() as u64).is_some(),
   55             "live job IDs exhausted"
   56         );
   57 
   58         self.generation = generation;
   59         self.failed = false;
   60         let mut superseded = Vec::new();
   61         for job in &mut self.running {
   62             if !job.stale && !checks.contains(&job.check) {
   63                 job.stale = true;
   64                 superseded.push(job.clone());
   65             }
   66         }
   67         let mut previous = std::mem::take(&mut self.pending);
   68         for check in checks {
   69             if self.running.iter().any(|j| !j.stale && j.check == check) {
   70                 continue;
   71             }
   72             let id = if let Some(index) = previous.iter().position(|j| j.check == check) {
   73                 previous.remove(index).unwrap().id
   74             } else {
   75                 self.last_id += 1;
   76                 self.last_id
   77             };
   78             self.pending.push_back(Job {
   79                 id,
   80                 generation,
   81                 check,
   82                 stale: false,
   83             });
   84         }
   85         superseded.extend(previous.into_iter().map(|mut job| {
   86             job.stale = true;
   87             job
   88         }));
   89         Ok(superseded)
   90     }
   91 
   92     pub fn start(&mut self) -> Option<Job> {
   93         let job = self.pending.pop_front()?;
   94         self.running.push(job.clone());
   95         Some(job)
   96     }
   97 
   98     /// Only an uninterrupted chain of identical snapshots for this check
   99     /// follows the latest generation. Stale events keep their start generation.
  100     pub fn complete(&mut self, id: u64, success: bool) -> Option<Job> {
  101         let index = self.running.iter().position(|j| j.id == id)?;
  102         let mut job = self.running.remove(index);
  103         if !job.stale {
  104             job.generation = self.generation;
  105             self.failed |= !success;
  106         }
  107         Some(job)
  108     }
  109 }
~~~~

~~~~
  129     #[test]
  130     fn virtual_source_overlap_and_reverse_completion() {
  131         let mut q = Queue::default();
  132         assert!(!q.success());
  133         let c = check("unrelated", "c");
  134         q.admit(snapshot(
  135             1,
  136             vec![check("unit", "a"), c.clone(), check("both", "ab")],
  137         ))
  138         .unwrap();
  139         let unit = q.start().unwrap();
  140         let other = q.start().unwrap();
  141         let mut candidate = q.clone();
  142         let dropped = candidate
  143             .admit(snapshot(
  144                 2,
  145                 vec![check("both", "db"), c, check("unit", "d")],
  146             ))
  147             .unwrap();
  148         assert!(candidate
  149             .pending()
  150             .cloned()
  151             .eq([check("both", "db"), check("unit", "d")]));
  152         assert!(q.pending().cloned().eq([check("both", "ab")]));
  153         assert_eq!(q.generation(), 1);
  154         q = candidate;
  155         assert_eq!(dropped.len(), 2);
  156         assert!(dropped.iter().all(|j| j.stale && j.generation == 1));
  157         assert_eq!(q.active(), 2);
  158         let followed = q.complete(other.id, true).unwrap();
  159         assert!(!followed.stale);
  160         assert_eq!(followed.generation, 2);
  161         let both = q.start().unwrap();
  162         assert_eq!(both.check, check("both", "db"));
  163         q.complete(both.id, true).unwrap();
  164         let current = q.start().unwrap();
  165         assert_eq!(current.check, check("unit", "d"));
  166         assert!(q.start().is_none());
  167         q.complete(current.id, true).unwrap();
  168         assert!(!q.success());
  169         let obsolete = q.complete(unit.id, false).unwrap();
  170         assert!(obsolete.stale);
  171         assert_eq!(obsolete.generation, 1);
  172         assert!(q.success());
  173     }
  174 
  175     #[test]
  176     fn virtual_source_no_reversion_or_completed_credit() {
  177         let mut q = Queue::default();
  178         let a = check("task", "a");
  179         q.admit(snapshot(1, vec![a.clone()])).unwrap();
  180         let old = q.start().unwrap();
  181         q.admit(snapshot(2, vec![check("task", "b")])).unwrap();
  182         let dropped = q.admit(snapshot(3, vec![a.clone()])).unwrap();
  183         assert_eq!(dropped.len(), 1);
  184         assert_eq!(dropped[0].check, check("task", "b"));
  185         let fresh = q.start().unwrap();
  186         assert_ne!(old.id, fresh.id);
  187         assert!(q.complete(old.id, true).unwrap().stale);
  188         assert!(q.complete(old.id, true).is_none());
  189         assert!(!q.success());
  190         q.complete(fresh.id, false).unwrap();
  191         assert!(!q.success());
  192         q.admit(snapshot(4, vec![a.clone()])).unwrap();
  193         let retry = q.start().unwrap();
  194         q.complete(retry.id, true).unwrap();
  195         assert!(q.success());
  196         q.admit(snapshot(5, vec![a])).unwrap();
  197         assert!(!q.success());
  198         assert!(q.start().is_some());
  199     }
  200 
~~~~

## session

`crates/vepo-project/src/live/mod.rs`

~~~~
   24 pub fn finite(
   25     root: &Path,
   26     store: &VepoStore,
   27     jobs: usize,
   28     cancellation: Option<&AtomicBool>,
   29     snapshot: Snapshot,
   30     emit: impl FnMut(&Event) -> Result<()>,
   31 ) -> Result<bool> {
   32     run(root, store, jobs, cancellation, Feed::Once(snapshot), emit)
   33 }
   34 
   35 pub fn stream(
   36     root: &Path,
   37     store: &VepoStore,
   38     jobs: usize,
   39     cancellation: Option<&AtomicBool>,
   40     emit: impl FnMut(&Event) -> Result<()>,
   41 ) -> Result<bool> {
   42     run(
   43         root,
   44         store,
   45         jobs,
   46         cancellation,
   47         Feed::Stdin(Vec::new()),
   48         emit,
   49     )
   50 }
   51 
   52 enum Feed {
   53     Once(Snapshot),
   54     Stdin(Vec<u8>),
   55     Closed,
   56 }
   57 
   58 const TICK: Duration = Duration::from_millis(25);
   59 
   60 impl Feed {
   61     // Never block waiting for a complete line. The controller must be able
   62     // to observe cancellation and completions even halfway through a frame.
   63     fn next(&mut self, wait: bool) -> Result<Option<Snapshot>> {
   64         match self {
   65             Self::Once(_) => {
   66                 let Self::Once(snapshot) = std::mem::replace(self, Self::Closed) else {
   67                     unreachable!()
   68                 };
   69                 Ok(Some(snapshot))
   70             }
   71             Self::Closed => {
   72                 if wait {
   73                     thread::sleep(TICK);
   74                 }
   75                 Ok(None)
   76             }
   77             Self::Stdin(buffer) => {
   78                 if !buffer.contains(&b'\n') {
   79                     ensure!(buffer.len() <= MAX_LINE_BYTES, "live request too large");
   80                     match poll_stdin(buffer, wait)? {
   81                         None => return Ok(None),
   82                         Some(0) => {
   83                             let result = if buffer.is_empty() {
   84                                 None
   85                             } else {
   86                                 Some(parse_snapshot(buffer)?)
   87                             };
   88                             *self = Self::Closed;
   89                             return Ok(result);
   90                         }
   91                         Some(_) => {}
   92                     }
   93                 }
   94                 if let Some(i) = buffer.iter().position(|&b| b == b'\n') {
   95                     let result = Some(parse_snapshot(&buffer[..i])?);
   96                     buffer.drain(..=i);
   97                     Ok(result)
   98                 } else {
   99                     Ok(None)
  100                 }
  101             }
  102         }
  103     }
  104 }
  105 
  106 /// Poll a foreground JSON transport for stdin readiness (including EOF).
  107 /// Returns BrokenPipe if stdout has disconnected. Retry after false. Limit
  108 /// each wait so closure is detected even on Darwin, where monitoring stdout
  109 /// for hangup also requests writable notifications and must be done separately.
  110 #[cfg(unix)]
  111 pub fn poll_stdio(timeout_ms: i32) -> std::io::Result<bool> {
  112     check_output()?;
  113     let mut fd = libc::pollfd {
  114         fd: libc::STDIN_FILENO,
  115         events: libc::POLLIN,
  116         revents: 0,
  117     };
  118     // SAFETY: poll receives exactly one valid descriptor slot.
  119     let ready = unsafe { libc::poll(&mut fd, 1, timeout_ms.clamp(0, 100)) };
  120     if ready < 0 {
  121         let err = std::io::Error::last_os_error();
  122         if err.kind() != std::io::ErrorKind::Interrupted {
  123             return Err(err);
  124         }
  125     }
  126     Ok(ready > 0)
  127 }
  128 
  129 #[cfg(unix)]
  130 fn poll_stdin(buffer: &mut Vec<u8>, wait: bool) -> Result<Option<usize>> {
  131     use std::io;
  132     if !poll_stdio(if wait { TICK.as_millis() as i32 } else { 0 })? {
  133         return Ok(None);
  134     }
  135     let mut chunk = [0u8; 8192];
  136     // SAFETY: read receives a writable buffer of the given length.
  137     // CLI owns stdin exclusively.
  138     let n = unsafe { libc::read(libc::STDIN_FILENO, chunk.as_mut_ptr().cast(), chunk.len()) };
  139     if n < 0 {
  140         let err = io::Error::last_os_error();
  141         if matches!(
  142             err.kind(),
  143             io::ErrorKind::Interrupted | io::ErrorKind::WouldBlock
  144         ) {
  145             return Ok(None);
  146         }
  147         return Err(err.into());
  148     }
  149     buffer.extend_from_slice(&chunk[..n as usize]);
  150     Ok(Some(n as usize))
  151 }
  152 
  153 #[cfg(not(unix))]
  154 fn poll_stdin(_: &mut Vec<u8>, _: bool) -> Result<Option<usize>> {
  155     anyhow::bail!("live streaming requires Unix")
  156 }
  157 
  158 // Broken pipes must also abort idle sessions and long-running checks,
  159 // even when the controller has no events ready to write.
  160 #[cfg(unix)]
  161 fn check_output() -> std::io::Result<()> {
  162     let mut fd = libc::pollfd {
  163         fd: libc::STDOUT_FILENO,
  164         // Darwin only reports a disconnected pipe when monitoring writes.
  165         events: libc::POLLOUT,
  166         revents: 0,
  167     };
  168     // SAFETY: poll receives exactly one valid descriptor slot.
  169     if unsafe { libc::poll(&mut fd, 1, 0) } < 0 {
  170         let err = std::io::Error::last_os_error();
  171         if err.kind() != std::io::ErrorKind::Interrupted {
  172             return Err(err);
  173         }
  174     }
  175     if fd.revents & (libc::POLLERR | libc::POLLHUP | libc::POLLNVAL) != 0 {
  176         return Err(std::io::Error::new(
  177             std::io::ErrorKind::BrokenPipe,
  178             "live output closed",
  179         ));
  180     }
  181     Ok(())
  182 }
  183 
  184 struct Active<'a> {
  185     id: u64,
  186     started_generation: u64,
  187     integrated: String,
  188     _pins: ReadPins<'a>,
  189     handle: JoinHandle<Result<Diagnostic>>,
  190 }
  191 
  192 impl Active<'_> {
  193     fn finish(self, queue: &mut Queue, cancelled: bool) -> Result<Event> {
  194         let result = self
  195             .handle
  196             .join()
  197             .map_err(|_| anyhow!("live worker panicked"))?;
  198         let success = !cancelled
  199             && result.as_ref().is_ok_and(|d| {
  200                 d.exec.exit_code == 0 && d.receipt.retired && d.delta_id == self.integrated
  201             });
  202         let job = queue
  203             .complete(self.id, success)
  204             .ok_or_else(|| anyhow!("unknown live job"))?;
  205         let (diagnostic, error) = match result {
  206             Ok(d) => (Some(d), None),
  207             Err(e) => (None, Some(format!("{e:#}"))),
  208         };
  209         macro_rules! terminal {
  210             ($kind:ident) => {
  211                 Event::$kind {
  212                     generation: job.generation,
  213                     started_generation: self.started_generation,
  214                     key: job.check.key,
  215                     inputs: job.check.inputs,
  216                     integrated: self.integrated,
  217                     diagnostic,
  218                     error,
  219                     stale: job.stale,
  220                 }
  221             };
  222         }
  223         Ok(if cancelled {
  224             terminal!(Cancelled)
  225         } else if success {
  226             terminal!(Finished)
  227         } else {
  228             terminal!(Failed)
  229         })
  230     }
  231 }
  232 
  233 fn launch<'a>(
  234     root: &Path,
  235     job: Job,
  236     (integrated, pins): (String, ReadPins<'a>),
  237     stop: Arc<AtomicBool>,
  238     config: Arc<VepoConfig>,
  239 ) -> Result<Active<'a>> {
  240     let root = root.to_owned();
  241     let target = integrated.clone();
  242     let check = job.check;
  243     let handle = thread::Builder::new().spawn(move || {
  244         let store = VepoStore::open(&root)?;
  245         diagnostic::run_configured(
  246             &root,
  247             &store,
  248             diagnostic::Request {
  249                 cancellation: Some(&stop),
  250                 target: &target,
  251                 draft_token: None,
  252                 installation: check.installation.as_deref(),
  253                 command: &check.argv,
  254                 capture: false,
  255                 readonly: check.readonly_paths,
  256             },
  257             &config,
  258         )
  259     })?;
  260     Ok(Active {
  261         id: job.id,
  262         started_generation: job.generation,
  263         integrated,
  264         _pins: pins,
  265         handle,
  266     })
  267 }
  268 
  269 fn run(
  270     root: &Path,
  271     store: &VepoStore,
  272     jobs: usize,
  273     cancellation: Option<&AtomicBool>,
  274     mut feed: Feed,
  275     mut emit: impl FnMut(&Event) -> Result<()>,
  276 ) -> Result<bool> {
  277     validate_jobs(jobs)?;
  278     // Pin the host execution policy, including configured readonly paths,
  279     // across every generation of this stream.
  280     let config = Arc::new(VepoConfig::load(root));
  281     #[cfg(unix)]
  282     let streaming = matches!(feed, Feed::Stdin(_));
  283     let check_cancelled = || {
  284         #[cfg(unix)]
  285         if streaming {
  286             check_output()?;
  287         }
  288         ensure!(
  289             !cancellation.is_some_and(|flag| flag.load(Ordering::Acquire)),
  290             "live session cancelled"
  291         );
  292         Ok::<_, anyhow::Error>(())
  293     };
  294     let stop = Arc::new(AtomicBool::new(false));
  295     let mut queue = Queue::default();
  296     let mut pending = HashMap::new();
  297     let mut active: Vec<Active<'_>> = Vec::new();
  298     let mut wait = false;
  299     let outcome = (|| -> Result<bool> {
  300         loop {
  301             check_cancelled()?;
  302             if let Some(snapshot) = feed.next(wait)? {
  303                 // Stage the transition privately. Publish only once every
  304                 // pending check has been resolved and pinned. Following jobs
  305                 // retain their original pins and exact integrated ID.
  306                 let mut next = queue.clone();
  307                 let superseded = next.admit(snapshot)?;
  308                 let mut prepared = HashMap::new();
  309                 for check in next.pending() {
  310                     check_cancelled()?;
  311                     prepared.insert(
  312                         check.key.clone(),
  313                         compose::prepare(root, store, &check.inputs)?,
  314                     );
  315                 }
  316                 check_cancelled()?;
  317                 queue = next;
  318                 pending = prepared;
  319                 emit(&Event::Accepted {
  320                     generation: queue.generation(),
  321                 })?;
  322                 for job in superseded {
  323                     emit(&Event::Superseded {
  324                         generation: job.generation,
  325                         key: job.check.key,
  326                         inputs: job.check.inputs,
  327                     })?;
  328                 }
  329             }
  330             wait = true;
  331             while let Some(index) = active.iter().position(|a| a.handle.is_finished()) {
  332                 check_cancelled()?;
  333                 emit(&active.swap_remove(index).finish(&mut queue, false)?)?;
  334                 wait = false;
  335             }
  336             while queue.active() < jobs {
  337                 check_cancelled()?;
  338                 let Some(job) = queue.start() else { break };
  339                 let prepared = pending
  340                     .remove(&job.check.key)
  341                     .ok_or_else(|| anyhow!("missing live selection"))?;
  342                 let started = Event::Started {
  343                     generation: job.generation,
  344                     key: job.check.key.clone(),
  345                     inputs: job.check.inputs.clone(),
  346                     integrated: prepared.0.clone(),
  347                 };
  348                 active.push(launch(
  349                     root,
  350                     job,
  351                     prepared,
  352                     Arc::clone(&stop),
  353                     Arc::clone(&config),
  354                 )?);
  355                 emit(&started)?;
  356                 wait = false;
  357             }
  358             if matches!(feed, Feed::Closed) && active.is_empty() {
  359                 check_cancelled()?;
  360                 return Ok(queue.success());
  361             }
  362         }
  363     })();
  364 
  365     // On malformed input, output failure or interruption, signal every lane
  366     // before joining any. Keep all pins until the respective worker retires.
  367     stop.store(true, Ordering::Release);
  368     for worker in active {
  369         if let Ok(event) = worker.finish(&mut queue, true) {
  370             let _ = emit(&event);
  371         }
  372     }
  373     emit(&Event::Summary {
  374         generation: queue.generation(),
  375         success: matches!(outcome, Ok(true)),
  376     })?;
  377     outcome
  378 }
~~~~

## direct

`crates/vepo-direct/src/lib.rs`

~~~~
  303 /// Resolve the 40-hex Git root tree OID of `commit_oid` in-process via `gix`.
  304 /// Returns `None` if the repo or commit cannot be resolved.
  305 pub fn resolve_commit_tree_oid(repo_root: &Path, commit_oid: &str) -> Option<String> {
  306     let repo = open_cached_gix_repo(repo_root)?;
  307     let id = gix::ObjectId::from_hex(commit_oid.as_bytes()).ok()?;
  308     let tree_id = repo
  309         .find_object(id)
  310         .ok()?
  311         .try_into_commit()
  312         .ok()?
  313         .tree_id()
  314         .ok()?
  315         .detach();
  316     Some(tree_id.to_hex().to_string())
  317 }
~~~~

~~~~
 3104 /// Keep both the selected revisions and any newly merged bytes alive while
 3105 /// a diagnostic command runs. The caller owns the guard until recording its result.
 3106 pub fn compose_retained<'a>(
 3107     repo_root: &Path,
 3108     store: &'a VepoStore,
 3109     refs: &[&str],
 3110     actor: &str,
 3111 ) -> Result<(Vec<String>, Delta, vepo_core::store::ReadPins<'a>), DirectError> {
 3112     let (inputs, pins) = store.retain_inputs(refs)?;
 3113     let _publication = store.acquire_pub_lock()?;
 3114     let composed = compose_pinned(repo_root, store, &inputs, refs, None, actor)?;
 3115     pins.keep(&composed)?;
 3116     Ok((inputs.into_iter().map(|d| d.id.0).collect(), composed, pins))
 3117 }
 3118 
 3119 /// Use the same immutable inputs for algebra, projection checks and merge repair.
 3120 pub fn compose_pinned(
 3121     repo_root: &Path,
 3122     store: &VepoStore,
 3123     input_deltas: &[Delta],
 3124     labels: &[&str],
 3125     as_ref: Option<&str>,
 3126     actor: &str,
 3127 ) -> Result<Delta, DirectError> {
 3128     // Repair can stage new blobs. Protect them from GC through validation
 3129     // and the store's final publication, including the output ref update.
 3130     let _guard = store.acquire_pub_lock()?;
 3131     store.compose_checked(input_deltas, as_ref, actor, labels, |composed| {
 3132         let delta = repair_composition(repo_root, store, input_deltas, composed)?;
 3133         namespace::validate(repo_root, &delta)?;
 3134         Ok(delta)
 3135     })
 3136 }
~~~~

~~~~
 3172     let view = VirtualView::for_delta(repo_root, &composed, store.cas());
 3173     let mut projection_failures: BTreeMap<String, String> = BTreeMap::new();
 3174     for (path, count) in &touch_count {
 3175         // Disjoint body replacements on the same base each passed the byte-exact lift check
 3176         // against that base and cannot overlap, so re-projecting them proves nothing new.
 3177         if *count >= 2
 3178             && !conflicted_paths.contains(path)
 3179             && !only_disjoint_decl_bodies(input_deltas, &composed.base.git_oid, path)
 3180         {
 3181             if let Err(e) = view.read_file(path) {
 3182                 projection_failures.insert(path.clone(), e.to_string());
 3183             }
 3184         }
 3185     }
 3186 
 3187     // Line-merge floor: for a file every input changed and the algebra composed without a
 3188     // conflict, a clean line-level 3-way merge is what Git would produce. Prefer it whenever the
 3189     // structural projection differs, so composing is never worse than `git merge` where Git is
 3190     // clean (structural ops still decide every file where the line merge conflicts).
 3191     let mut prefer_line_merge: BTreeMap<String, String> = BTreeMap::new();
 3192     if input_deltas.len() == 2 {
 3193         for (path, count) in &touch_count {
 3194             if *count < 2
 3195                 || conflicted_paths.contains(path)
 3196                 || projection_failures.contains_key(path)
 3197                 || moved_or_deleted.contains(path.as_str())
~~~~

## store

`crates/vepo-core/src/store.rs`

~~~~
  104 /// A coordinator owns the roots until all its workers have joined. The file
  105 /// lock is independent of gc.lock so a child can itself run GC. After a crash
  106 /// the kernel releases the lock and the next collection reaps the roots.
  107 #[must_use]
  108 pub struct ReadPins<'a> {
  109     store: &'a VepoStore,
  110     group: String,
  111     _owner: fs::File,
  112 }
  113 
  114 impl ReadPins<'_> {
  115     /// Keep a derived candidate available for the rest of this operation.
  116     pub fn put_candidate(&self, delta: &Delta) -> Result<(), StoreError> {
  117         let _publication = self.store.acquire_pub_lock()?;
  118         self.store.put_delta(delta)?;
  119         self.keep(delta)
  120     }
  121 
  122     /// Call under the publication lock, before exposing a new candidate to workers.
  123     pub fn keep(&self, delta: &Delta) -> Result<(), StoreError> {
  124         self.store.pin_gc_root(
  125             &format!("{}:{}", self.group, delta.id.as_str()),
  126             delta.id.as_str(),
  127             &self.group,
  128         )
  129     }
  130 }
  131 
  132 impl Drop for ReadPins<'_> {
  133     fn drop(&mut self) {
  134         // On failure leave both registration and marker for the next collection.
  135         if self
  136             .store
  137             .conn
  138             .execute(
  139                 "DELETE FROM pinned_gc_roots WHERE reason = ?1 AND pin_id = reason || ':' || delta_id",
  140                 [&self.group],
  141             )
  142             .is_ok()
  143         {
  144             let _ = fs::remove_file(self.store.root.join(&self.group));
  145         }
  146     }
  147 }
~~~~

~~~~
 1027     /// Resolve a ref name, full DeltaId, or unique DeltaId prefix (escaping LIKE wildcards).
 1028     pub fn resolve(&self, name_or_id: &str) -> Result<Delta, StoreError> {
 1029         if name_or_id.is_empty() {
 1030             return Err(StoreError::NotFound("<empty>".to_string()));
 1031         }
 1032         // 1. Exact ref name (single JOIN query)
 1033         if let Some(delta) = self.resolve_ref_delta(name_or_id)? {
 1034             return Ok(delta);
 1035         }
 1036 
 1037         // 2. Exact DeltaId or unique escaped hex prefix
 1038         let escaped = name_or_id
 1039             .replace('\\', "\\\\")
 1040             .replace('%', "\\%")
 1041             .replace('_', "\\_");
 1042         let pattern = format!("{escaped}%");
 1043         let mut stmt = self
 1044             .conn
 1045             .prepare("SELECT id FROM deltas WHERE id LIKE ?1 ESCAPE '\\' LIMIT 2")?;
 1046         let mut ids: Vec<String> = stmt
 1047             .query_map(params![pattern], |row| row.get(0))?
 1048             .collect::<Result<Vec<_>, _>>()?;
 1049         if ids.len() == 1 {
 1050             return self.get_delta(&HashId(ids.remove(0)));
 1051         }
 1052 
 1053         Err(StoreError::NotFound(name_or_id.to_string()))
 1054     }
~~~~

~~~~
 1339     pub fn retain_input(&self, name: &str) -> Result<(Delta, ReadPins<'_>), StoreError> {
 1340         let (mut inputs, pins) = self.retain_inputs(&[name])?;
 1341         Ok((inputs.pop().expect("one input"), pins))
 1342     }
 1343 
 1344     /// Resolve and retain in one publication window. Only the operation's own
 1345     /// lock survives into command execution.
 1346     pub fn retain_inputs(&self, names: &[&str]) -> Result<(Vec<Delta>, ReadPins<'_>), StoreError> {
 1347         let _publication = self.acquire_pub_lock()?;
 1348         let inputs = self.pin_inputs(names)?;
 1349         let group = format!("gc-read-{}", crate::events::new_op_id());
 1350         let owner = fs::File::create_new(self.root.join(&group))?;
 1351         owner.lock()?;
 1352         let pins = ReadPins {
 1353             store: self,
 1354             group,
 1355             _owner: owner,
 1356         };
 1357         for d in &inputs {
 1358             pins.keep(d)?;
 1359         }
 1360         Ok((inputs, pins))
 1361     }
 1362 
 1363     /// Atomically classify the completed diagnostic against its original
 1364     /// selection. History only, never a verification or a GC root. Store no
 1365     /// command, output bytes, or draft capability in the bounded journal.
 1366     pub fn record_diagnostic(
 1367         &self,
 1368         target: &str,
 1369         expected: &DeltaId,
 1370         draft_token: Option<&str>,
 1371         metadata: &impl Serialize,
 1372     ) -> Result<bool, StoreError> {
 1373         let data = serde_json::to_string(metadata)?;
 1374         let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
 1375         let current = if let Some(token) = draft_token {
 1376             tx.query_row(
 1377                 "SELECT EXISTS(SELECT 1 FROM draft_heads WHERE name=?1 AND token=?2 AND base=?3)",
 1378                 params![target, token, expected.as_str()],
 1379                 |row| row.get::<_, bool>(0),
 1380             )?
 1381         } else {
 1382             match self.resolve(target) {
 1383                 Ok(delta) => delta.id == *expected,
 1384                 Err(StoreError::NotFound(_)) => false,
 1385                 Err(e) => return Err(e),
 1386             }
 1387         };
 1388         tx.execute_batch(
 1389             "CREATE TABLE IF NOT EXISTS virtual_diagnostics(
 1390             id INTEGER PRIMARY KEY, recorded_at TEXT DEFAULT CURRENT_TIMESTAMP,
 1391             delta_id TEXT NOT NULL, current_at_exit INTEGER NOT NULL, metadata TEXT NOT NULL
 1392         )",
 1393         )?;
 1394         tx.execute(
 1395             "INSERT INTO virtual_diagnostics(delta_id,current_at_exit,metadata) VALUES(?1,?2,?3)",
 1396             params![expected.as_str(), current, data],
 1397         )?;
 1398         tx.execute(
 1399             "DELETE FROM virtual_diagnostics WHERE id <= last_insert_rowid()-256",
 1400             [],
 1401         )?;
 1402         tx.commit()?;
 1403         Ok(current)
 1404     }
 1405 
 1406     /// Resolve each distinct spelling once, keeping order and multiplicity.
 1407     /// This alone does not protect against GC. See [Self::retain_inputs].
 1408     pub fn pin_inputs(&self, names: &[&str]) -> Result<Vec<Delta>, StoreError> {
 1409         let mut inputs: Vec<Delta> = Vec::with_capacity(names.len());
 1410         let mut seen = std::collections::HashMap::<&str, usize>::new();
 1411         for name in names {
 1412             let input = match seen.get(name) {
 1413                 Some(&index) => inputs[index].clone(),
 1414                 None => {
 1415                     seen.insert(name, inputs.len());
 1416                     self.resolve(name)?
 1417                 }
 1418             };
 1419             inputs.push(input);
 1420         }
 1421         Ok(inputs)
 1422     }
~~~~

~~~~
 1438     pub fn compose_checked<E: From<StoreError>>(
 1439         &self,
 1440         resolved: &[Delta],
 1441         output_ref: Option<&str>,
 1442         author: &str,
 1443         labels: &[&str],
 1444         check: impl FnOnce(Delta) -> Result<Delta, E>,
 1445     ) -> Result<Delta, E> {
 1446         let delta = check(self.plan_composition(resolved, author, labels)?)?;
 1447         if resolved.iter().any(|d| d.id == delta.id) {
 1448             if let Some(name) = output_ref {
 1449                 self.set_ref(name, &delta.id)?;
 1450             }
 1451         } else if let Some(name) = output_ref {
 1452             self.put_delta_and_set_ref(&delta, name)?;
 1453         } else {
 1454             self.put_delta(&delta)?;
 1455         }
 1456         Ok(delta)
 1457     }
 1458 
 1459     fn plan_composition(
 1460         &self,
 1461         resolved: &[Delta],
 1462         author: &str,
 1463         labels: &[&str],
 1464     ) -> Result<Delta, StoreError> {
 1465         if resolved.is_empty() {
 1466             return Err(StoreError::NotFound("no deltas to compose".into()));
 1467         }
 1468         let expected_base = &resolved[0].base.git_oid;
 1469         for other in &resolved[1..] {
 1470             if &other.base.git_oid != expected_base {
 1471                 return Err(StoreError::BaseMismatch {
 1472                     left: expected_base.clone(),
 1473                     right: other.base.git_oid.clone(),
 1474                 });
 1475             }
 1476         }
 1477         // Fast-forward stacked ancestry: drop any input that is already an ancestor of another input.
 1478         let mut minimal: Vec<Delta> = Vec::with_capacity(resolved.len());
 1479         for (i, d) in resolved.iter().enumerate() {
 1480             let mut subsumed = false;
 1481             for (j, other) in resolved.iter().enumerate() {
 1482                 if i == j {
 1483                     continue;
 1484                 }
 1485                 if d.id == other.id {
 1486                     if j < i {
 1487                         subsumed = true;
 1488                         break;
 1489                     }
 1490                 } else if self.is_ancestor(&d.id, &other.id)? {
 1491                     subsumed = true;
 1492                     break;
 1493                 }
 1494             }
 1495             if !subsumed {
 1496                 minimal.push(d.clone());
 1497             }
 1498         }
 1499         if minimal.len() == 1 {
 1500             return Ok(minimal.remove(0));
 1501         }
 1502         let minimal_ids: Vec<DeltaId> = minimal.iter().map(|d| d.id.clone()).collect();
 1503         let lca = match self.find_lca_id(&minimal_ids)? {
 1504             Some(lca_id) => Some(self.get_delta(&lca_id)?),
 1505             None => None,
 1506         };
 1507         let delta_refs: Vec<&Delta> = minimal.iter().collect();
 1508         let composed = compose_deltas_with_lca(&delta_refs, lca.as_ref());
 1509         let parents: Vec<DeltaId> = resolved.iter().map(|d| d.id.clone()).collect();
 1510         let base = resolved[0].base.clone();
 1511         let msg = format!("compose({})", labels.join(" + "));
 1512         Ok(Delta::new(
 1513             parents,
 1514             base,
 1515             composed.ops,
 1516             composed.conflicts,
 1517             Provenance::new(author, msg),
 1518         ))
 1519     }
~~~~

~~~~
 1799                 let mut parent_stmt = self
 1800                     .conn
 1801                     .prepare("SELECT parent_id FROM delta_parents WHERE delta_id = ?1")?;
 1802                 let mut ops_stmt = self
 1803                     .conn
 1804                     .prepare("SELECT ops_json FROM deltas WHERE id = ?1")?;
 1805 
 1806                 while let Some(cur) = queue.pop_front() {
 1807                     let parents: Vec<String> = parent_stmt
 1808                         .query_map(params![cur.as_str()], |r| r.get(0))?
 1809                         .collect::<Result<Vec<_>, _>>()?;
 1810                     for p in parents {
 1811                         if reachable.insert(p.clone()) {
 1812                             queue.push_back(p);
 1813                         }
 1814                     }
 1815                     if let Some(ops_json) = ops_stmt
 1816                         .query_row(params![cur.as_str()], |r| get_json_col(r, 0))
~~~~

## config

`crates/vepo-core/src/config.rs`

~~~~
  322     pub fn load(repo_root: &Path) -> Self {
  323         let mut cfg = Self::default();
  324         let p = repo_root.join("vepo.toml");
  325         if let Ok(raw) = fs::read_to_string(&p) {
  326             match toml::from_str::<VepoConfig>(&raw) {
  327                 Ok(parsed) => cfg = parsed,
  328                 Err(e) => {
  329                     eprintln!(
  330                         "[vepo] WARNING: failed to parse {}: {e} (falling back to defaults)",
  331                         p.display()
  332                     );
  333                 }
  334             }
  335         }
  336         // User-global overrides: ~/.config/vepo/config.toml
  337         if let Some(home) = std::env::var_os("HOME") {
  338             let user_cfg = Path::new(&home).join(".config/vepo/config.toml");
  339             Self::apply_local_override(&mut cfg, &user_cfg);
  340         }
  341         // Repo-local overrides: <repo>/.vepo/config.toml
  342         let local_cfg = repo_root.join(".vepo/config.toml");
  343         Self::apply_local_override(&mut cfg, &local_cfg);
  344 
  345         // Env overrides
  346         if let Ok(base) = std::env::var("VEPO_BASE") {
  347             let trimmed = base.trim();
  348             if !trimmed.is_empty() {
  349                 cfg.default_base = Some(trimmed.to_string());
  350             }
  351         }
  352         cfg
  353     }
~~~~

## verification

`crates/vepo-cli/src/verify_engine.rs`

~~~~
  390 /// Execute `--mode counterfactual` verification on a pinned candidate Delta (§3.5 & §6.3).
  391 #[allow(clippy::too_many_arguments)]
  392 pub fn run_counterfactual_verify(
  393     repo_root: &Path,
  394     store: &VepoStore,
  395     pins: &vepo_core::store::ReadPins<'_>,
  396     cfg: &VepoConfig,
  397     candidate: &Delta,
  398     pinned_delta_ids: Vec<String>,
  399     policy_name: Option<String>,
  400     policy_digest: String,
  401     command: &[String],
  402     test_paths: &[String],
  403     test_ops_filter: &[String],
  404     explicit_test_ids: &[String],
  405     ablate_ops: &[String],
  406     ablate_all: bool,
  407     allow_opaque_exit_code: bool,
  408     advisories: Advisories,
  409 ) -> Result<CounterfactualMatrix> {
  410     let mut test_ops = Vec::new();
~~~~

~~~~
  457     if test_ops.is_empty() || impl_ops.is_empty() {
  458         let reason = if test_ops.is_empty() {
  459             InconclusiveReason::NoTestOps
  460         } else {
  461             InconclusiveReason::NoImplOps
  462         };
  463         return Ok(CounterfactualMatrix {
  464             schema_version: SCHEMA_VERSION,
  465             verdict_id,
  466             mode: "counterfactual".to_string(),
  467             pinned_base_oid: candidate.base.git_oid.clone(),
~~~~

~~~~
  490         vec![],
  491         candidate.base.clone(),
  492         test_ops.clone(),
  493         vec![],
  494         Provenance::new("vepo-verify", "counterfactual base_plus_test"),
  495     );
  496     pins.put_candidate(&base_plus_test)?;
  497 
~~~~

~~~~
  745             let mut impls: Vec<(Option<String>, Delta)> =
  746                 vec![(Some("base".to_string()), base_delta.clone())];
  747             impls.extend(candidates.iter().cloned());
  748             for (ir, idelta) in impls {
  749                 let composed = vepo_core::compose_deltas(&[&idelta, &test_only]);
  750                 if !composed.is_clean() {
  751                     matrix.push(CompareCell {
  752                         test_source_delta_id: td.id.0.clone(),
  753                         test_source_ref: tr.clone(),
  754                         impl_delta_id: idelta.id.0.clone(),
  755                         impl_ref: ir,
  756                         outcome: "conflict".to_string(),
  757                         exit_code: 3,
  758                         log_id: String::new(),
  759                     });
  760                     continue;
  761                 }
  762                 let combined = Delta::new(
  763                     vec![],
  764                     td.base.clone(),
  765                     composed.ops,
  766                     vec![],
  767                     Provenance::new("vepo-compare", "cross_test"),
  768                 );
  769                 pins.put_candidate(&combined)?;
~~~~

## prior-queue

`crates/vepo-cli/src/main.rs`

~~~~
 5232 
 5233             let refs: Vec<&str> = deltas.iter().map(String::as_str).collect();
 5234             let (pinned_ids,composed,pins) = vepo_direct::compose_retained(&repo_root,&store,&refs,"vepo-verify")?;
 5235             if composed.has_conflicts() {
 5236                 eprintln!(
 5237                     "[vepo verify] {} structural conflict(s) detected before execution:",
 5238                     composed.conflicts.len()
 5239                 );
 5240                 for c in &composed.conflicts {
 5241                     eprintln!(
 5242                         "  CONFLICT [{}] {} :: {} — {}",
 5243                         c.id.short(),
 5244                         c.path,
~~~~

~~~~
 5796         Cmd::Queue {
 5797             deltas,
 5798             verify,
 5799             land,
 5800             delete: _,
 5801             auto_rebase,
 5802             regen_lockfiles,
 5803             message: _,
 5804             json,
 5805             strict,
 5806             command,
 5807         } => {
 5808             // Refuse before running commands, auto-rebasing or deleting any refs.
 5809             if land {
 5810                 return refuse_verified_land();
 5811             }
~~~~

~~~~
 5861             let store = VepoStore::open(&repo_root)?;
 5862             let cfg = VepoConfig::load(&repo_root);
 5863             let lockfiles = cfg.effective_lockfiles();
 5864             let pinned_head = current_head(&repo_root)?;
 5865 
 5866             let mut pinned_ids: BTreeMap<String, vepo_core::HashId> = BTreeMap::new();
 5867             let mut eligible_deltas: Vec<String> = Vec::new();
 5868             let mut accepted: Vec<String> = Vec::new();
 5869             let mut solo_failed: Vec<String> = Vec::new();
 5870             let mut solo_failures: BTreeMap<String, serde_json::Value> = BTreeMap::new();
 5871             let mut incompatible: Vec<serde_json::Value> = Vec::new();
 5872 
 5873             if verify_cmd.is_some() {
 5874                 require_private_backend(&cfg.backend)?;
 5875             }
 5876             let mut seen = std::collections::BTreeSet::new();
 5877             if let Some(name) = deltas.iter().find(|name| !seen.insert(*name)) {
 5878                 bail!("duplicate queue input: {name}");
 5879             }
 5880             let names: Vec<_> = deltas.iter().map(String::as_str).collect();
 5881             let (inputs,pins) = store.retain_inputs(&names)?;
 5882             for (name, d) in deltas.iter().zip(inputs) {
 5883                 if d.base.git_oid != pinned_head {
 5884                     // Same rule as `vepo rebase`: only a base strictly behind HEAD is
 5885                     // re-anchored; any other relation would drop commits the Delta is built on.
~~~~

~~~~
 5989                 let verify_cache: std::sync::Mutex<
 5990                     std::collections::HashMap<Vec<String>, VerifyOutcome>,
 5991                 > = std::sync::Mutex::new(std::collections::HashMap::new());
 5992                 let pinned_id_strs = |names: &[String]| -> Vec<&str> {
 5993                     names.iter().map(|n| pinned_ids[n].0.as_str()).collect()
 5994                 };
 5995                 let compose_for_queue = |s: &VepoStore, ids: &[&str]| -> Result<vepo_core::Delta> {
 5996                     let _publication = s.acquire_pub_lock()?;
 5997                     let inputs = ids.iter().map(|id| s.get_delta(&vepo_core::HashId((*id).to_owned())))
 5998                         .collect::<Result<Vec<_>, _>>()?;
 5999                     let composed = vepo_direct::compose_pinned(&repo_root, s, &inputs, ids, None, "vepo-queue")?;
 6000                     pins.keep(&composed)?;
 6001                     if regen_lockfiles && composed.has_conflicts() {
 6002                         let all_lockfiles = composed
 6003                             .conflicts
 6004                             .iter()
 6005                             .all(|c| lockfiles.contains_key(&c.path));
 6006                         if all_lockfiles {
 6007                             let clean = vepo_core::Delta::new(
 6008                                 vec![composed.id.clone()],
 6009                                 composed.base.clone(),
 6010                                 composed.ops.clone(),
 6011                                 vec![],
 6012                                 Provenance::new(
 6013                                     "vepo-queue",
 6014                                     "auto-drop lockfile conflicts for verification",
 6015                                 ),
 6016                             );
 6017                             pins.put_candidate(&clean)?;
 6018                             return Ok(clean);
 6019                         }
 6020                     }
 6021                     Ok(composed)
 6022                 };
~~~~

## cli

`crates/vepo-cli/src/main.rs`

~~~~
  585     /// Run approved virtual snapshots from stdin, emitting JSON Lines until EOF and retirement.
  586     Live {
  587         /// Maximum concurrent diagnostics.
  588         #[arg(long, default_value_t = 2, value_parser = clap::value_parser!(u8).range(1..=4))]
  589         jobs: u8,
  590     },
  591     /// Execute a command inside an isolated ephemeral Virtual Checkout with Split-Plane Write-Back
  592     #[command(group(clap::ArgGroup::new("diagnostic")
  593         .args(["virtual_run", "installation"])
  594         .multiple(true)
  595         .conflicts_with_all(["vm","remote_host","remote_repo","sudo","net_isolate","no_sandbox","env_file","on_mount","on_teardown","keep_artifacts","writable_deps","pty","manifest"])))]
  596     Run {
  597         target: String,
  598         /// Require a private Linux FUSE diagnostic with --no-capture. Source only unless --installation is set.
  599         #[arg(long = "virtual")]
  600         virtual_run: bool,
  601         /// Require this frozen pnpm installation, isolated Linux FUSE and no capture.
  602         #[arg(long)]
  603         installation: Option<String>,
  604         /// Select the named draft at this exact token for a virtual diagnostic.
  605         #[arg(long, requires = "diagnostic")]
  606         draft_token: Option<String>,
  607         /// Backend: auto | mac-skeleton | linux-overlay | mac-vm | remote | plugin:<cmd>
  608         #[arg(long, default_value = "auto")]
~~~~

~~~~
 1489     }
 1490     let t0 = std::time::Instant::now();
 1491     let cli = Cli::parse();
 1492     // Diagnostic commands can include private draft tokens and arbitrary argv.
 1493     let diagnostic = matches!(
 1494         cli.cmd,
 1495         Cmd::Run {
 1496             virtual_run: true,
 1497             ..
 1498         } | Cmd::Run {
 1499             installation: Some(_),
 1500             ..
 1501         } | Cmd::Live { .. }
 1502     );
 1503     let trace_args: Option<Vec<String>> = if !diagnostic && vepo_core::trace::is_enabled() {
 1504         Some(
 1505             std::env::args_os()
 1506                 .skip(1)
 1507                 .map(|a| a.to_string_lossy().into_owned())
 1508                 .collect(),
 1509         )
 1510     } else {
 1511         None
 1512     };
~~~~

~~~~
 4050         Cmd::Live { jobs } => return live::stream(&repo_root, jobs),
 4051         Cmd::Run {
 4052             target,
 4053             virtual_run,
 4054             installation,
 4055             draft_token,
 4056             backend,
 4057             vm,
 4058             remote_host,
 4059             remote_repo,
 4060             sudo,
 4061             net_isolate,
 4062             no_sandbox,
 4063             readonly,
 4064             env_file,
 4065             on_mount,
 4066             on_teardown,
 4067             no_capture,
 4068             keep_artifacts,
 4069             writable_deps,
 4070             pty,
 4071             manifest,
 4072             command,
 4073         } => {
 4074             if virtual_run || installation.is_some() {
 4075                 if backend != "auto" {
 4076                     bail!("virtual execution does not accept a different backend");
 4077                 }
 4078                 let store = VepoStore::open(&repo_root)?;
 4079                 let request = vepo_project::diagnostic::Request {
 4080                     cancellation: Some(live::cancellation()?),
 4081                     target: &target,
 4082                     draft_token: draft_token.as_deref(),
 4083                     installation: installation.as_deref(),
 4084                     command: &command,
 4085                     capture: !no_capture,
 4086                     readonly,
 4087                 };
 4088                 let result = vepo_project::diagnostic::run(&repo_root, &store, request)?;
 4089                 return live::report(result);
 4090             }
 4091             let code = run_in_slot(
 4092                 &repo_root,
 4093                 op_id,
 4094                 &VepoConfig::load(&repo_root),
 4095                 RunArgs {
 4096                     target,
 4097                     backend,
~~~~

~~~~
 6357         Cmd::Mcp => {
 6358             // Let the transport cancel and drain active diagnostics on write errors.
 6359             #[cfg(unix)]
 6360             if unsafe { libc::signal(libc::SIGPIPE, libc::SIG_IGN) } == libc::SIG_ERR {
 6361                 return Err(std::io::Error::last_os_error().into());
 6362             }
 6363             let effective_repo = find_repo_root_from_slot_path(&repo_root).unwrap_or(repo_root);
 6364             vepo_mcp::serve_stdio(&effective_repo)?;
 6365         }
~~~~

## cli-adapter

`crates/vepo-cli/src/live.rs`

~~~~
    1 use anyhow::Result;
    2 use std::io::{self, Write};
    3 use std::path::Path;
    4 use std::sync::atomic::{AtomicBool, Ordering};
    5 use vepo_core::events::Outcome;
    6 use vepo_project::diagnostic;
    7 
    8 static CANCELLED: AtomicBool = AtomicBool::new(false);
    9 
   10 #[cfg(unix)]
   11 extern "C" fn interrupt(_: libc::c_int) {
   12     CANCELLED.store(true, Ordering::Release);
   13 }
   14 
   15 // One foreground command per process. Keep cancellation cooperative through
   16 // retirement, including when the consumer closes its output pipe.
   17 pub(super) fn cancellation() -> Result<&'static AtomicBool> {
   18     #[cfg(unix)]
   19     for sig in [libc::SIGINT, libc::SIGTERM, libc::SIGHUP, libc::SIGPIPE] {
   20         unsafe {
   21             let mut action: libc::sigaction = std::mem::zeroed();
   22             action.sa_sigaction = interrupt as *const () as libc::sighandler_t;
   23             libc::sigemptyset(&mut action.sa_mask);
   24             if libc::sigaction(sig, &action, std::ptr::null_mut()) != 0 {
   25                 return Err(io::Error::last_os_error().into());
   26             }
   27         }
   28     }
   29     Ok(&CANCELLED)
   30 }
   31 
   32 #[cfg(not(unix))]
   33 pub(super) fn stream(_: &Path, _: u8) -> Result<()> {
   34     anyhow::bail!("live streaming requires Unix")
   35 }
   36 
   37 #[cfg(unix)]
   38 pub(super) fn stream(root: &Path, jobs: u8) -> Result<()> {
   39     let cancel = cancellation()?;
   40     let store = vepo_core::VepoStore::open(root)?;
   41     use std::os::fd::AsFd;
   42     let mut out = std::fs::File::from(io::stdout().as_fd().try_clone_to_owned()?);
   43     let mut broken = false;
   44     let ok = vepo_project::live::stream(root, &store, jobs.into(), Some(cancel), |event| {
   45         // Never append more JSON to a partially written frame.
   46         anyhow::ensure!(!broken, "live output unavailable");
   47         let mut line = serde_json::to_vec(event)?;
   48         line.push(b'\n');
   49         let result = write_event(&mut out, &line);
   50         broken = result.is_err();
   51         result
   52     })?;
   53     finish(if ok { 0 } else { 1 })
   54 }
   55 
   56 // Only write pipe-sized chunks after polling so a full pipe cannot
   57 // indefinitely delay retirement on interruption. File writes are unbuffered.
   58 #[cfg(unix)]
   59 fn write_event(out: &mut std::fs::File, mut line: &[u8]) -> Result<()> {
   60     use std::os::fd::AsRawFd;
   61     let mut fd = libc::pollfd {
   62         fd: out.as_raw_fd(),
   63         events: libc::POLLOUT,
   64         revents: 0,
   65     };
   66     while !line.is_empty() {
   67         // SAFETY: one valid poll descriptor, held open by out.
   68         match unsafe { libc::poll(&mut fd, 1, 50) } {
   69             -1 => {
   70                 let e = io::Error::last_os_error();
   71                 if e.kind() != io::ErrorKind::Interrupted {
   72                     return Err(e.into());
   73                 }
   74             }
   75             0 => anyhow::ensure!(!CANCELLED.load(Ordering::Acquire), "live output cancelled"),
   76             _ => match out.write(&line[..line.len().min(libc::PIPE_BUF)]) {
   77                 Ok(0) => anyhow::bail!("live output closed"),
   78                 Ok(n) => line = &line[n..],
   79                 Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
   80                 Err(e) => return Err(e.into()),
   81             },
   82         }
   83     }
   84     Ok(())
   85 }
   86 
   87 pub(super) fn report(result: diagnostic::Diagnostic) -> Result<()> {
   88     let mut out = io::stdout().lock();
   89     out.write_all(result.exec.stdout.as_bytes())?;
   90     out.flush()?;
   91     let mut err = io::stderr().lock();
   92     err.write_all(result.exec.stderr.as_bytes())?;
   93     let installation = result
   94         .installation
   95         .map(|id| format!(" installation={id}"))
   96         .unwrap_or_default();
   97     writeln!(
   98         err,
   99         "[vepo] virtual diagnostic delta={}{} exit={} attempt={} retired={} base={}",
  100         result.delta_id,
  101         installation,
  102         result.exec.exit_code,
  103         result.receipt.attempt,
  104         result.receipt.retired,
  105         result.base
  106     )?;
  107     finish(result.exec.exit_code)
  108 }
  109 
  110 fn finish(code: i32) -> Result<()> {
  111     if code != 0 {
  112         return Err(super::CliExit::new(code, Outcome::CommandFailed).into());
  113     }
  114     anyhow::ensure!(
  115         !CANCELLED.load(Ordering::Acquire),
  116         "virtual diagnostic cancelled"
  117     );
  118     Ok(())
  119 }
  120 
  121 #[test]
  122 fn virtual_source_is_opt_in_and_leaves_child_flags_alone() {
  123     // The full debug Clap parser exceeds the default test thread stack.
  124     std::thread::Builder::new()
  125         .stack_size(8 * 1024 * 1024)
  126         .spawn(check_run_flags)
  127         .unwrap()
  128         .join()
  129         .unwrap();
  130 }
  131 
  132 #[cfg(test)]
  133 fn check_run_flags() {
  134     use super::{Cli, Cmd};
  135     use clap::Parser;
  136     let ordinary = Cli::try_parse_from([
  137         "vepo",
  138         "run",
  139         "saved",
  140         "--writable-deps",
  141         "--",
  142         "tool",
  143         "--virtual",
  144     ])
  145     .unwrap();
  146     assert!(matches!(ordinary.cmd, Cmd::Run {
  147         virtual_run: false, installation: None, no_capture: false, command, ..
  148     } if command == ["tool", "--virtual"]));
  149     for flags in [
  150         &["--virtual"][..],
  151         &["--installation", "id"],
  152         &["--virtual", "--installation", "id"],
  153     ] {
  154         let mut args = vec![
  155             "vepo",
  156             "run",
  157             "draft",
  158             "--draft-token",
  159             "token",
  160             "--no-capture",
  161         ];
  162         args.extend_from_slice(flags);
  163         args.extend(["--", "tool"]);
  164         assert!(Cli::try_parse_from(&args).is_ok(), "{args:?}");
  165         args.insert(3, "--writable-deps");
  166         assert!(Cli::try_parse_from(&args).is_err(), "{args:?}");
  167     }
  168 }
~~~~

## mcp

`crates/vepo-mcp/src/lib.rs`

~~~~
   21 #[derive(Debug, Deserialize)]
   22 struct JsonRpcReq {
   23     #[allow(dead_code)]
   24     jsonrpc: Option<String>,
   25     id: Option<Value>,
   26     method: String,
   27     #[serde(default, deserialize_with = "live::unique_params")]
   28     params: Value,
   29 }
   30 
   31 #[derive(Debug, Serialize)]
   32 struct JsonRpcResp {
   33     jsonrpc: &'static str,
   34     id: Value,
   35     #[serde(skip_serializing_if = "Option::is_none")]
   36     result: Option<Value>,
   37     #[serde(skip_serializing_if = "Option::is_none")]
   38     error: Option<Value>,
   39 }
   40 
   41 // A response can fail on any worker while the main thread is reading stdin
   42 // or draining on EOF. Invalidate the connection and signal all active calls.
   43 #[derive(Default)]
   44 struct Connection {
   45     closed: bool,
   46     calls: Vec<(Value, Arc<AtomicBool>)>,
   47 }
   48 
   49 impl Connection {
   50     fn register(&mut self, id: Value) -> Option<Arc<AtomicBool>> {
   51         if self.closed {
   52             return None;
   53         }
   54         self.calls.retain(|(_, flag)| Arc::strong_count(flag) > 1);
   55         let flag = Arc::new(AtomicBool::new(false));
   56         self.calls.push((id, flag.clone()));
   57         Some(flag)
   58     }
   59 
   60     fn close(&mut self) {
   61         self.closed = true;
   62         for (_, flag) in self.calls.drain(..) {
   63             flag.store(true, Ordering::Release);
   64         }
   65     }
   66 }
   67 
   68 fn respond(connection: &std::sync::Mutex<Connection>, response: &JsonRpcResp) -> io::Result<()> {
   69     let mut out = io::stdout().lock();
   70     let result = writeln!(out, "{}", serde_json::to_string(response)?).and_then(|()| out.flush());
   71     if result.is_err() {
   72         connection.lock().unwrap().close();
   73     }
   74     result
   75 }
   76 
   77 // Poll before each raw read, below the buffering layer. A partial frame
   78 // must not hide a disconnected output pipe from an active session.
   79 #[cfg(unix)]
   80 struct PolledInput<'a> {
   81     file: std::fs::File,
   82     connection: &'a std::sync::Mutex<Connection>,
   83 }
   84 
   85 #[cfg(unix)]
   86 impl io::Read for PolledInput<'_> {
   87     fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
   88         loop {
   89             if self.connection.lock().unwrap().closed {
   90                 return Err(io::ErrorKind::BrokenPipe.into());
   91             }
   92             if vepo_project::live::poll_stdio(100)? {
   93                 return io::Read::read(&mut self.file, buf);
   94             }
   95         }
   96     }
   97 }
   98 
   99 const MAX_FRAME: u64 = 16 * 1024 * 1024;
  100 
  101 fn read_frame(input: &mut impl BufRead) -> io::Result<Option<String>> {
  102     let mut line = String::new();
  103     let length = io::Read::take(input, MAX_FRAME + 1).read_line(&mut line)?;
  104     if length as u64 > MAX_FRAME {
  105         return Err(io::Error::new(
  106             io::ErrorKind::InvalidData,
  107             "MCP frame exceeds 16 MiB",
  108         ));
  109     }
  110     Ok((length > 0).then_some(line))
  111 }
  112 
  113 pub fn serve_stdio(repo_root: &Path) -> io::Result<()> {
  114     vepo_project::slot_guidance::observe_process(
  115         vepo_project::slot_guidance::BypassSurface::Mcp,
  116         Some(repo_root),
  117         None,
  118     );
  119     let connection = Arc::new(std::sync::Mutex::new(Connection::default()));
  120     #[cfg(unix)]
  121     let mut input = {
  122         use std::os::fd::AsFd;
  123         let file = io::stdin().as_fd().try_clone_to_owned()?.into();
  124         io::BufReader::new(PolledInput {
  125             file,
  126             connection: &connection,
  127         })
  128     };
  129     #[cfg(not(unix))]
  130     let mut input = io::stdin().lock();
  131     let mut store = VepoStore::open(repo_root).ok();
  132     let cas = CasStore::open_readonly(repo_root.join(".vepo").join("objects"));
  133     let mut cached_view: Option<CachedView<'_>> = None;
  134     let mut in_flight: Vec<std::thread::JoinHandle<()>> = Vec::new();
  135     let mut error = None;
  136     loop {
  137         let line = match read_frame(&mut input) {
  138             Ok(Some(line)) => line,
  139             Ok(None) => break,
  140             Err(e) => {
  141                 error = Some(e);
  142                 break;
  143             }
  144         };
  145         if connection.lock().unwrap().closed {
  146             break;
  147         }
  148         if line.trim().is_empty() {
  149             continue;
  150         }
  151         let req: JsonRpcReq = match serde_json::from_str(&line) {
  152             Ok(r) => r,
  153             Err(e) => {
  154                 let err = JsonRpcResp {
  155                     jsonrpc: "2.0",
  156                     id: Value::Null,
  157                     result: None,
  158                     error: Some(json!({ "code": -32700, "message": format!("Parse error: {e}") })),
  159                 };
  160                 if let Err(e) = respond(&connection, &err) {
  161                     error = Some(e);
  162                     break;
  163                 }
  164                 continue;
  165             }
  166         };
  167 
  168         // Notifications (no id) require no response
  169         let Some(id) = req.id else {
  170             if req.method == "notifications/cancelled" {
  171                 for (request_id, flag) in &connection.lock().unwrap().calls {
  172                     if req.params.get("requestId") == Some(request_id) {
  173                         flag.store(true, Ordering::Release);
  174                     }
  175                 }
  176             }
  177             continue;
  178         };
  179 
  180         // Spec §5.1 #1: long-running execution tools MUST NOT block read/status/log tools
  181         // on the same MCP connection. Dispatch them on a worker thread.
  182         let is_long_running = req.method == "tools/call"
  183             && matches!(
  184                 req.params["name"].as_str(),
  185                 Some("vepo_run" | "vepo_verify" | "vepo_check" | "vepo_live")
  186             );
  187         if is_long_running {
  188             in_flight.retain(|h| !h.is_finished());
  189             let Some(flag) = connection.lock().unwrap().register(id.clone()) else {
  190                 break;
  191             };
  192             let repo_bg = repo_root.to_path_buf();
  193             let out_bg = connection.clone();
  194             let method = req.method;
  195             let params = req.params;
  196             let handle = std::thread::Builder::new().spawn(move || {
  197                 let mut bg_store = VepoStore::open(&repo_bg).ok();
  198                 let bg_cas = CasStore::open_readonly(repo_bg.join(".vepo").join("objects"));
  199                 let mut bg_view: Option<CachedView<'_>> = None;
  200                 let resp = handle_rpc_request(
  201                     &repo_bg,
  202                     &mut bg_store,
  203                     &bg_cas,
  204                     &mut bg_view,
  205                     RpcCall {
  206                         id,
  207                         method: &method,
  208                         params: &params,
  209                         cancellation: Some(&flag),
  210                     },
  211                 );
  212                 let _ = respond(&out_bg, &resp);
  213             });
  214             match handle {
  215                 Ok(h) => in_flight.push(h),
  216                 Err(e) => {
  217                     error = Some(e);
  218                     break;
  219                 }
  220             }
  221             continue;
  222         }
  223 
  224         let resp = handle_rpc_request(
  225             repo_root,
  226             &mut store,
  227             &cas,
  228             &mut cached_view,
  229             RpcCall {
  230                 id,
  231                 method: &req.method,
  232                 params: &req.params,
  233                 cancellation: None,
  234             },
  235         );
  236 
  237         if let Err(e) = respond(&connection, &resp) {
  238             error = Some(e);
  239             break;
  240         }
  241     }
  242 
  243     #[cfg(unix)]
  244     while error.is_none() && in_flight.iter().any(|h| !h.is_finished()) {
  245         if let Err(e) = vepo_project::live::poll_stdio(0) {
  246             error = Some(e);
  247             break;
  248         }
  249         std::thread::sleep(std::time::Duration::from_millis(25));
  250     }
  251     if error.is_some() {
  252         connection.lock().unwrap().close();
  253     }
  254     // Drain on stdin EOF. On I/O failure workers first observe cancellation.
  255     for pending in in_flight {
  256         let _ = pending.join();
  257     }
  258     if let Some(e) = error {
  259         return Err(e);
  260     }
  261     if connection.lock().unwrap().closed {
  262         return Err(io::ErrorKind::BrokenPipe.into());
  263     }
  264     Ok(())
  265 }
~~~~

~~~~
 1443             repo_root,
 1444             store.as_ref().ok_or("missing Vepo store")?,
 1445             args,
 1446             cancellation,
 1447         ),
 1448         "vepo_run" => {
 1449             let virtual_run = args
 1450                 .get("virtual")
 1451                 .map(|v| v.as_bool().ok_or("virtual must be a boolean"))
 1452                 .transpose()?
 1453                 .unwrap_or(false);
 1454             let installation = args
 1455                 .get("installation")
 1456                 .map(|id| id.as_str().ok_or("invalid installation ID"))
 1457                 .transpose()?;
 1458             let diagnostic = virtual_run || installation.is_some();
 1459             let dref = if diagnostic {
 1460                 for field in args.as_object().ok_or("missing arguments")?.keys() {
 1461                     match field.as_str() {
 1462                         "virtual" | "installation" | "delta" | "draft_token" | "command"
 1463                         | "capture" | "readonly_paths" => {}
 1464                         _ => return Err(format!("unknown virtual run option: {field}")),
 1465                     }
 1466                 }
 1467                 if let Some(value) = args.get("delta") {
 1468                     value
 1469                         .as_str()
 1470                         .filter(|s| !s.trim().is_empty())
 1471                         .ok_or("invalid delta")?
 1472                         .to_owned()
 1473                 } else {
 1474                     resolve_writable_delta(repo_root, args)?
 1475                 }
 1476             } else {
 1477                 if args.get("draft_token").is_some() {
 1478                     return Err("draft_token requires installation or virtual true".into());
 1479                 }
 1480                 resolve_writable_delta(repo_root, args)?
 1481             };
 1482             let store = if diagnostic {
 1483                 store.as_ref().ok_or("missing Vepo store")?
 1484             } else {
 1485                 ensure_writable_store(repo_root, store)?
 1486             };
 1487             let cmd_arr = args["command"].as_array().ok_or("missing `command`")?;
 1488             let cmd: Vec<String> = cmd_arr
 1489                 .iter()
 1490                 .map(|v| {
 1491                     v.as_str()
 1492                         .map(str::to_string)
 1493                         .ok_or("invalid command argument")
 1494                 })
 1495                 .collect::<Result<_, _>>()?;
 1496             if cmd.is_empty() {
 1497                 return Err("`command` cannot be empty".into());
 1498             }
 1499             let capture = args
 1500                 .get("capture")
 1501                 .map(|v| v.as_bool().ok_or("capture must be a boolean"))
 1502                 .transpose()?
 1503                 .unwrap_or(true);
 1504             let readonly_paths: Vec<String> = args
 1505                 .get("readonly_paths")
 1506                 .map(|v| serde_json::from_value(v.clone()))
 1507                 .transpose()
 1508                 .map_err(|e| format!("invalid readonly_paths: {e}"))?
 1509                 .unwrap_or_default();
 1510             if diagnostic {
 1511                 let request = vepo_project::diagnostic::Request {
 1512                     cancellation,
 1513                     target: &dref,
 1514                     draft_token: args
 1515                         .get("draft_token")
 1516                         .map(|s| s.as_str().ok_or("invalid draft token"))
 1517                         .transpose()?,
 1518                     installation,
 1519                     command: &cmd,
 1520                     capture,
 1521                     readonly: readonly_paths,
 1522                 };
 1523                 let result = vepo_project::diagnostic::run(repo_root, store, request)
 1524                     .map_err(|e| format!("{e:#}"))?;
 1525                 return serde_json::to_value(result).map_err(|e| e.to_string());
 1526             }
~~~~

~~~~
 2048 fn resolve_writable_delta(repo_root: &Path, args: &Value) -> Result<String, String> {
 2049     let delta = resolve_explicit_or_env_or_slot_delta(repo_root, args).ok_or_else(|| {
 2050         "TARGET_REQUIRED: missing `delta` (pass `delta`, run inside a bound workspace, or set `VEPO_DELTA`)".to_string()
 2051     })?;
 2052     if delta == "HEAD" {
 2053         return Err(
 2054             "IMMUTABLE_TARGET: cannot target read-only Git `HEAD` for delta operation; specify a named ref"
 2055                 .to_string(),
 2056         );
 2057     }
 2058     if vepo_core::looks_like_delta_id(&delta) {
 2059         return Err(format!(
 2060             "IMMUTABLE_TARGET: `{delta}` is an immutable delta_id; create a ref with `vepo new <ref> --from {delta}`"
 2061         ));
 2062     }
 2063     Ok(delta)
 2064 }
~~~~

~~~~
 2286         "tools/list" => {
 2287             // Preserve the original first page. Consumers follow nextCursor for new tools.
 2288             const PAGE: usize = 30;
 2289             let tools = tool_definitions();
 2290             let offset = match params.get("cursor") {
 2291                 None => 0,
 2292                 Some(cursor) => match cursor.as_str().and_then(|s| s.parse::<usize>().ok()) {
 2293                     Some(n) if n > 0 && n % PAGE == 0 && n < tools.len() => n,
 2294                     _ => {
 2295                         return JsonRpcResp {
 2296                             jsonrpc: "2.0",
 2297                             id,
 2298                             result: None,
 2299                             error: Some(json!({"code":-32602,"message":"invalid tools cursor"})),
 2300                         }
 2301                     }
 2302                 },
 2303             };
 2304             let end = (offset + PAGE).min(tools.len());
 2305             let mut page = json!({"tools":&tools[offset..end]});
 2306             if end < tools.len() {
 2307                 page["nextCursor"] = json!(end.to_string());
 2308             }
 2309             JsonRpcResp {
 2310                 jsonrpc: "2.0",
 2311                 id,
 2312                 result: Some(page),
 2313                 error: None,
 2314             }
 2315         }
 2316         "tools/call" => {
~~~~

~~~~
 2348             let t0 = std::time::Instant::now();
 2349             let tool_kind = vepo_core::events::McpToolKind::from_tool_name(name);
 2350             // Diagnostic arguments and errors may contain private commands or draft tokens.
 2351             let trace = name != "vepo_live"
 2352                 && !(name == "vepo_run"
 2353                     && ["virtual", "installation", "draft_token"]
 2354                         .iter()
 2355                         .any(|field| args.get(*field).is_some()));
 2356             let res = dispatch_tool(
 2357                 repo_root,
 2358                 store,
~~~~

~~~~
 2378                     let text = match val {
 2379                         Value::String(s) => s,
 2380                         other => serde_json::to_string(&other).unwrap_or_default(),
 2381                     };
 2382                     if trace {
 2383                         vepo_core::trace::record_mcp(
 2384                             Some(repo_root),
 2385                             name,
 2386                             args,
 2387                             true,
 2388                             Some(&text),
 2389                             None,
 2390                             duration_us,
 2391                         );
 2392                     }
 2393                     JsonRpcResp {
 2394                         jsonrpc: "2.0",
 2395                         id,
 2396                         result: Some(json!({
 2397                             "content": [{ "type": "text", "text": text }]
 2398                         })),
~~~~

~~~~
 2491     #[test]
 2492     fn virtual_source_mcp_frame_bound() {
 2493         let mut frames = &b"{}\n{}"[..];
 2494         assert_eq!(read_frame(&mut frames).unwrap().unwrap(), "{}\n");
 2495         assert_eq!(read_frame(&mut frames).unwrap().unwrap(), "{}");
 2496         assert!(read_frame(&mut frames).unwrap().is_none());
 2497         assert_eq!(
 2498             read_frame(&mut io::BufReader::new(io::repeat(b' ')))
 2499                 .unwrap_err()
 2500                 .kind(),
 2501             io::ErrorKind::InvalidData
 2502         );
 2503     }
 2504 
 2505     #[test]
 2506     fn virtual_source_mcp_connection_failure() {
 2507         let mut c = Connection::default();
 2508         let first = c.register(json!(1)).unwrap();
 2509         drop(c.register(json!(2)).unwrap());
 2510         let last = c.register(json!(3)).unwrap();
 2511         assert_eq!(c.calls.len(), 2);
 2512         c.close();
 2513         assert!(first.load(Ordering::Acquire));
 2514         assert!(last.load(Ordering::Acquire));
 2515         assert!(c.register(json!(4)).is_none());
 2516     }
 2517 
 2518     #[test]
 2519     fn virtual_source_live_mcp_discovery() {
 2520         let root = Path::new(".");
 2521         let cas = CasStore::open_readonly(root.join(".vepo/objects"));
 2522         let list = |p: Value| {
 2523             handle_rpc_request(root, &mut None, &cas, &mut None, json!(1), "tools/list", &p)
 2524         };
 2525         let first = list(json!({})).result.unwrap();
 2526         assert_eq!(first["tools"].as_array().unwrap().len(), 30);
 2527         assert!(first["tools"]
 2528             .as_array()
 2529             .unwrap()
 2530             .iter()
 2531             .any(|t| t["name"] == "vepo_run"
 2532                 && t["inputSchema"]["properties"]["virtual"]["type"] == "boolean"));
 2533         let second = list(json!({"cursor":first["nextCursor"]})).result.unwrap();
 2534         assert_eq!(second["tools"][0]["name"], "vepo_live");
 2535         assert!(second.get("nextCursor").is_none());
 2536         assert!(list(json!({"cursor":"invalid"})).error.is_some());
~~~~

## mcp-adapter

`crates/vepo-mcp/src/live.rs`

~~~~
   32 fn parse(args: &Value) -> Result<(usize, Snapshot), String> {
   33     let fields = args.as_object().ok_or("expected live arguments")?;
   34     if fields.keys().any(|k| k != "snapshot" && k != "jobs") {
   35         return Err("unknown live option".into());
   36     }
   37     let jobs = match fields.get("jobs") {
   38         Some(v) => v
   39             .as_u64()
   40             .and_then(|n| usize::try_from(n).ok())
   41             .ok_or("invalid jobs")?,
   42         None => 2,
   43     };
   44     validate_jobs(jobs).map_err(|e| e.to_string())?;
   45     let bytes = serde_json::to_vec(fields.get("snapshot").ok_or("missing snapshot")?)
   46         .map_err(|e| e.to_string())?;
   47     let snapshot = parse_snapshot(&bytes).map_err(|e| e.to_string())?;
   48     Ok((jobs, snapshot))
   49 }
   50 
   51 pub(super) fn run(
   52     root: &Path,
   53     store: &VepoStore,
   54     args: &Value,
   55     cancellation: Option<&AtomicBool>,
   56 ) -> Result<Value, String> {
   57     let (jobs, snapshot) = parse(args)?;
   58     let mut events = Vec::new();
   59     let mut remaining = 16 * 1024 * 1024usize;
   60     let passed = finite(root, store, jobs, cancellation, snapshot, |event| {
   61         let bytes = serde_json::to_vec(event)?;
   62         remaining = remaining
   63             .checked_sub(bytes.len() + 1)
   64             .ok_or_else(|| std::io::Error::other("live report too large"))?;
   65         events.push(serde_json::from_slice::<Value>(&bytes)?);
   66         Ok(())
   67     })
   68     .map_err(|e| format!("{e:#}"))?;
   69     Ok(json!({"passed":passed,"events":events}))
   70 }
   71 
   72 // A Value would silently collapse duplicate fields before dispatch, even
   73 // "virtual":true followed by "virtual":false. Reject them during parsing.
   74 pub(super) fn unique_params<'de, D: serde::Deserializer<'de>>(d: D) -> Result<Value, D::Error> {
   75     #[derive(Deserialize)]
   76     struct Unique(#[serde(deserialize_with = "unique_params")] Value);
   77     struct Visitor;
   78     impl<'de> serde::de::Visitor<'de> for Visitor {
   79         type Value = Value;
   80         fn expecting(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
   81             f.write_str("JSON with unique keys")
   82         }
   83         fn visit_unit<E>(self) -> Result<Value, E> {
   84             Ok(Value::Null)
   85         }
   86         fn visit_bool<E>(self, v: bool) -> Result<Value, E> {
   87             Ok(v.into())
   88         }
   89         fn visit_str<E>(self, v: &str) -> Result<Value, E> {
   90             Ok(v.into())
   91         }
   92         fn visit_i64<E>(self, v: i64) -> Result<Value, E> {
   93             Ok(v.into())
   94         }
   95         fn visit_u64<E>(self, v: u64) -> Result<Value, E> {
   96             Ok(v.into())
   97         }
   98         fn visit_f64<E>(self, v: f64) -> Result<Value, E> {
   99             Ok(v.into())
  100         }
  101         fn visit_map<A: serde::de::MapAccess<'de>>(self, mut map: A) -> Result<Value, A::Error> {
  102             let mut fields = serde_json::Map::new();
  103             while let Some(k) = map.next_key::<String>()? {
  104                 if fields.contains_key(&k) {
  105                     return Err(serde::de::Error::custom("duplicate JSON field"));
  106                 }
  107                 fields.insert(k, map.next_value::<Unique>()?.0);
  108             }
  109             Ok(Value::Object(fields))
  110         }
  111         fn visit_seq<A: serde::de::SeqAccess<'de>>(self, mut seq: A) -> Result<Value, A::Error> {
  112             let mut values = Vec::new();
  113             while let Some(Unique(value)) = seq.next_element()? {
  114                 values.push(value);
  115             }
  116             Ok(Value::Array(values))
  117         }
  118     }
  119     d.deserialize_any(Visitor)
  120 }
~~~~

## diagnostic

`crates/vepo-project/src/diagnostic.rs`

~~~~
    1 //! A virtual diagnostic runs either source alone or an exact frozen installation.
    2 //! A successful result describes only a retired attempt on the selected input.
    3 use crate::pnpm;
    4 use anyhow::Result;
    5 use std::path::Path;
    6 use vepo_core::{VepoConfig, VepoStore};
    7 
    8 pub use pnpm::Receipt;
    9 pub type Request<'a> = pnpm::VirtualRequest<'a, Option<&'a str>>;
   10 pub type Diagnostic = pnpm::Diagnostic<Option<String>>;
   11 
   12 pub fn run(root: &Path, store: &VepoStore, request: Request<'_>) -> Result<Diagnostic> {
   13     run_configured(root, store, request, &VepoConfig::load(root))
   14 }
   15 
   16 // Live sessions freeze policy at startup so unchanged work can follow
   17 // a newer snapshot without silently changing its readonly configuration.
   18 pub(crate) fn run_configured(
   19     root: &Path,
   20     store: &VepoStore,
   21     request: Request<'_>,
   22     cfg: &VepoConfig,
   23 ) -> Result<Diagnostic> {
   24     pnpm::run_with(root, store, request, cfg, |id| id.map(str::to_owned))
   25 }
~~~~

## selection

`crates/vepo-project/src/pnpm/mod.rs`

~~~~
   12     use super::*;
   13     pub(super) fn install(_: &Path, _: &Tools, _: &[String]) -> Result<[String; 2]> {
   14         bail!("frozen pnpm execution requires Linux FUSE")
   15     }
   16     pub(super) fn execute(
   17         _: VfsEngine,
   18         tools: Option<&Tools>,
   19         _: &[String],
   20         _: &Path,
   21         _: Option<&AtomicBool>,
   22     ) -> Result<(ExecReport, String, String)> {
   23         if tools.is_none() {
   24             bail!("virtual source execution requires Linux FUSE")
   25         }
   26         bail!("frozen pnpm execution requires Linux FUSE")
   27     }
   28 }
   29 
   30 use crate::{lease_client, vfs_engine::VfsEngine, ExecReport, MountOpts};
~~~~

~~~~
   50 fn select<'a>(
   51     root: &Path,
   52     store: &'a VepoStore,
   53     target: &str,
   54     token: Option<&str>,
   55 ) -> Result<Selected<'a>> {
   56     lease_client::require_no_transition(root, target).map_err(anyhow::Error::msg)?;
   57     let (delta, draft, pins) = if let Some(token) = token {
   58         let (head, files) = store.draft_snapshot(target)?;
   59         ensure!(head.token == token, "stale draft token");
   60         let (base, pins) = store.retain_input(head.base.as_str())?;
   61         ensure!(base.id == head.base, "draft base changed");
   62         (base, files, pins)
   63     } else {
   64         let (d, pins) = store.retain_input(target)?;
   65         // Resolution prefers a mutable ref to an ID. A ref named after
   66         // a composed ID must never redirect an approved live command.
   67         if target.len() == 64 && target.bytes().all(|b| b.is_ascii_hexdigit()) {
   68             ensure!(d.id.as_str() == target, "selected revision ID mismatch");
   69         }
   70         (d, Buffers::new(), pins)
   71     };
   72     ensure!(
   73         !delta.has_conflicts(),
   74         "cannot execute a conflicted revision"
   75     );
   76     ensure!(
   77         crate::mac_skeleton::is_full_git_oid(&delta.base.git_oid),
   78         "saved Git base required"
   79     );
   80     Ok(Selected {
   81         delta,
   82         draft,
   83         _pins: pins,
   84     })
   85 }
   86 
   87 /// Explicit preparation is the only operation allowed to fetch packages.
   88 pub fn prepare(
   89     root: &Path,
   90     target: &str,
   91     token: Option<&str>,
   92     mut filter: Vec<String>,
   93 ) -> Result<String> {
   94     let store = VepoStore::open(root)?;
   95     if token.is_none() {
   96         lease_client::checkpoint_before_read(root, target).map_err(anyhow::Error::msg)?;
   97     }
   98     let selected = select(root, &store, target, token)?;
   99     let view = VirtualView::for_delta(root, &selected.delta, store.cas());
  100     let files = inputs::select(&view, &selected.draft)?;
~~~~

~~~~
  121 #[derive(Serialize)]
  122 pub struct Diagnostic<I = String> {
  123     pub exec: ExecReport,
  124     pub receipt: Receipt,
  125     pub delta_id: String,
  126     pub base: String,
  127     pub installation: I,
  128     pub draft_token: Option<String>,
  129 }
  130 
  131 /// This describes a specific command after successful retirement. Only
  132 /// verify/queue can certify an integrated publication candidate.
  133 #[derive(Serialize)]
  134 pub struct Receipt {
  135     pub attempt: String,
  136     base: String,
  137     installation: Option<String>,
  138     draft_digest: Option<String>,
  139     command_digest: String,
  140     output_digest: String,
  141     exit_code: i32,
  142     pub retired: bool,
  143 }
  144 
  145 /// Identical opt-in semantics on both front ends. Never publish the private
  146 /// upper layer or treat a successful process as verification of a task name.
  147 pub struct VirtualRequest<'a, I> {
  148     pub cancellation: Option<&'a AtomicBool>,
  149     pub target: &'a str,
  150     pub draft_token: Option<&'a str>,
  151     pub installation: I,
  152     pub command: &'a [String],
  153     pub capture: bool,
  154     pub readonly: Vec<String>,
  155 }
  156 
  157 pub type Request<'a> = VirtualRequest<'a, &'a str>;
  158 
  159 fn check_cancelled(flag: Option<&AtomicBool>) -> Result<()> {
  160     ensure!(
  161         !flag.is_some_and(|f| f.load(Ordering::Acquire)),
  162         "virtual diagnostic cancelled"
  163     );
  164     Ok(())
  165 }
  166 
  167 pub fn run(root: &Path, store: &VepoStore, request: Request<'_>) -> Result<Diagnostic> {
  168     run_with(root, store, request, &VepoConfig::load(root), str::to_owned)
  169 }
  170 
  171 // Preserve the original pnpm Rust API, whose installation is mandatory.
  172 pub(crate) fn run_with<'a, I: Copy + Into<Option<&'a str>>, O>(
  173     root: &Path,
  174     store: &VepoStore,
  175     request: VirtualRequest<'a, I>,
  176     cfg: &VepoConfig,
  177     own: impl FnOnce(I) -> O,
  178 ) -> Result<Diagnostic<O>> {
  179     ensure!(!request.capture, "virtual diagnostics require capture off");
  180     check_cancelled(request.cancellation)?;
  181     ensure!(
  182         request.command.first().is_some_and(|arg| !arg.is_empty()),
  183         "missing command"
  184     );
  185     ensure!(
  186         !request.command.iter().any(|arg| arg.contains('\0')),
  187         "invalid command"
  188     );
  189     let installation = request.installation.into();
  190     if let Some(id) = installation {
  191         ensure!(
  192             id.len() == 64 && id.bytes().all(|b| b.is_ascii_hexdigit()),
  193             "invalid installation ID"
  194         );
  195     }
  196     let mut opts = MountOpts::for_run(
  197         cfg,
  198         request.target,
  199         "virtual",
  200         crate::RunIntent::Diagnostic,
  201         request.readonly,
  202     );
  203     if cfg.backend != "auto"
  204         || opts.setup_cmd.is_some()
  205         || !opts.services.is_empty()
  206         || opts.on_mount_hook.is_some()
  207         || opts.on_teardown_hook.is_some()
  208         || opts.writable_deps
  209         || !opts.env_templates.is_empty()
  210         || !opts.sync_files.is_empty()
  211     {
  212         bail!("unsupported configured backend, hooks, setup, services, environment or writable dependencies for virtual diagnostics");
  213     }
  214     for path in &mut opts.readonly_paths {
  215         *path = vepo_core::validate_rel_path(path).context("invalid readonly path")?;
  216     }
  217     // Checkpointing would save another writer's pending edits.
  218     ensure!(
  219         !lease_client::lease_sock_path(root, request.target).try_exists()?,
  220         "virtual diagnostics require a target without an active lease"
  221     );
  222     let selected = select(root, store, request.target, request.draft_token)?;
  223     let view = VirtualView::for_delta(root, &selected.delta, store.cas());
  224     let (tools, image, layer, times) = if let Some(id) = installation {
  225         let files = inputs::select(&view, &selected.draft)?;
  226         let tools = Tools::locate()?;
  227         let installed = installation::load(&store.vepo_dir().join("pnpm"), id, &files, &tools)?;
  228         (
  229             Some(tools),
  230             Some(installed.image),
  231             installed.layer,
  232             installed.input_times,
  233         )
  234     } else {
  235         (None, None, Default::default(), Default::default())
  236     };
  237     let engine = VfsEngine::for_attempt(&view, &opts, selected.draft, layer, times)?;
  238     check_cancelled(request.cancellation)?;
  239     let (exec, attempt, output_digest) = platform::execute(
  240         engine,
  241         tools.as_ref(),
  242         request.command,
  243         &store.vepo_dir().join("pnpm-runs"),
  244         request.cancellation,
  245     )?;
  246     ensure!(
  247         !image.is_some_and(|i| i.failed()),
  248         "package image changed during execution, run prepare-pnpm"
  249     );
  250     let receipt = Receipt {
  251         attempt,
  252         base: selected.delta.base.git_oid.clone(),
  253         installation: installation.map(str::to_owned),
  254         draft_digest: request
  255             .draft_token
  256             .map(|t| blake3::hash(t.as_bytes()).to_string()),
  257         command_digest: blake3::hash(&serde_json::to_vec(request.command)?).to_string(),
  258         output_digest,
  259         exit_code: exec.exit_code,
  260         retired: true,
  261     };
  262     // Last cancellation decision after retirement. Once acceptance starts, a
  263     // late notification cannot retroactively invalidate a completed command.
  264     check_cancelled(request.cancellation)?;
  265     ensure!(
  266         store.record_diagnostic(
  267             request.target,
  268             &selected.delta.id,
  269             request.draft_token,
  270             &receipt
  271         )?,
  272         "stale virtual result: selected revision changed"
  273     );
  274     Ok(Diagnostic {
  275         exec,
  276         receipt,
  277         delta_id: selected.delta.id.to_string(),
  278         base: selected.delta.base.git_oid,
  279         installation: own(request.installation),
  280         draft_token: request.draft_token.map(str::to_owned),
  281     })
  282 }
~~~~

## lease

`crates/vepo-project/src/lease_client.rs`

~~~~
   63 /// Compute the Unix domain socket path for a live lease daemon serving `(repo_root, target)`.
   64 pub fn lease_sock_path(repo_root: &Path, target: &str) -> PathBuf {
   65     let canon = std::fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
   66     let key = format!("{}\0{}", canon.to_string_lossy(), target);
   67     let h = blake3::hash(key.as_bytes()).to_hex().to_string();
   68     PathBuf::from(format!("/tmp/vepo-l-{}.sock", &h[..16]))
   69 }
   70 
   71 /// Shared by the daemon and every client that could otherwise fall through
   72 /// to a new writable checkout when the owning daemon is gone.
   73 pub fn transition_path(repo_root: &Path, target: &str) -> PathBuf {
   74     let hash = blake3::hash(target.as_bytes()).to_hex();
   75     repo_root
   76         .join(".vepo/leases")
   77         .join(format!("{}.transition", &hash[..16]))
   78 }
   79 
   80 pub fn require_no_transition(repo_root: &Path, target: &str) -> Result<(), String> {
   81     let path = transition_path(repo_root, target);
   82     if path.try_exists().map_err(|e| e.to_string())? {
   83         return Err(format!("Slot `{target}` has an unfinished transition. Stop writers and run `vepo slot create {target}` to resume. Keep {} intact.", path.display()));
   84     }
   85     Ok(())
   86 }
~~~~

## linux

`crates/vepo-project/src/pnpm/linux.rs`

~~~~
   13 fn sandbox(work: &Path, tools: Option<&Tools>, install: bool) -> Command {
   14     let mut cmd = Command::new("/usr/bin/bwrap");
   15     cmd.env_clear().args([
   16         "--die-with-parent",
   17         "--unshare-user",
   18         "--unshare-pid",
   19         "--unshare-ipc",
   20         "--ro-bind",
   21         "/usr",
   22         "/usr",
   23         "--symlink",
   24         "usr/lib",
   25         "/lib",
   26         "--symlink",
   27         "usr/lib64",
   28         "/lib64",
   29         "--symlink",
   30         "usr/bin",
   31         "/bin",
   32         "--dev",
   33         "/dev",
   34         "--proc",
   35         "/proc",
   36         "--tmpfs",
   37         "/tmp",
   38         "--ro-bind",
   39         "/etc/hosts",
   40         "/etc/hosts",
   41         "--ro-bind",
   42         "/etc/ssl/openssl.cnf",
   43         "/etc/ssl/openssl.cnf",
   44         "--setenv",
   45         "HOME",
   46         "/tmp/home",
   47         "--dir",
   48         "/tmp/home",
   49         "--setenv",
   50         "TMPDIR",
   51         "/tmp",
   52         "--setenv",
   53         "PATH",
   54         if tools.is_some() {
   55             "/tools:/usr/bin:/bin"
   56         } else {
   57             "/usr/bin:/bin"
   58         },
   59         "--setenv",
   60         "CI",
   61         "true",
   62         "--setenv",
   63         "USER",
   64         "vepo",
   65     ]);
   66     if install {
   67         cmd.args([
   68             "--ro-bind",
   69             "/etc/resolv.conf",
   70             "/etc/resolv.conf",
   71             "--ro-bind",
   72             "/etc/ssl/certs",
   73             "/etc/ssl/certs",
   74         ]);
   75     } else {
   76         cmd.arg("--unshare-net");
   77     }
   78     if let Some(tools) = tools {
   79         // Never let an implicit install replace the requested immutable graph.
   80         if !install {
   81             cmd.args(["--setenv", "pnpm_config_verify_deps_before_run", "error"]);
   82         }
   83         cmd.arg("--ro-bind")
   84             .arg(&tools.node)
   85             .arg("/tools/node")
   86             .arg("--ro-bind")
   87             .arg(&tools.pnpm)
   88             .arg("/tools/pnpm");
   89     }
   90     cmd.arg("--bind")
   91         .arg(work)
   92         .args(["/work", "--chdir", "/work", "--"]);
   93     cmd
   94 }
~~~~

~~~~
   96 pub(super) fn install(work: &Path, tools: &Tools, filter: &[String]) -> Result<[String; 2]> {
   97     let version = |args: &[&str]| -> Result<String> {
   98         let out = sandbox(work, Some(tools), false)
   99             .args(args)
  100             .output()
  101             .context("launching bubblewrap")?;
  102         ensure!(
  103             out.status.success(),
  104             "standalone {} unavailable: {}",
  105             args[0],
  106             String::from_utf8_lossy(&out.stderr)
  107         );
  108         Ok(String::from_utf8(out.stdout)?.trim().to_owned())
  109     };
  110     let node = version(&[
  111         "node",
  112         "-p",
  113         "JSON.stringify([process.version,process.versions.modules,process.platform,process.arch])",
  114     ])?;
  115     let pnpm = version(&["pnpm", "--version"])?;
  116     let manifest: serde_json::Value =
  117         serde_json::from_slice(&fs::read(work.join("package.json"))?)?;
  118     ensure!(
  119         manifest["packageManager"] == format!("pnpm@{pnpm}"),
  120         "packageManager must match the standalone pnpm version"
  121     );
  122     // Let pnpm expand each exact name to its workspace dependencies.
  123     // A nested package.json alone does not prove workspace membership. With
  124     // several selectors pnpm can silently ignore just one unmatched name.
  125     let selected = |network| {
  126         let mut cmd = sandbox(work, Some(tools), network);
  127         cmd.arg("pnpm");
  128         for pkg in filter {
  129             cmd.arg("--filter").arg(format!("{pkg}..."));
  130         }
  131         cmd
  132     };
  133     if !filter.is_empty() {
  134         let out = selected(false)
  135             .args(["list", "--recursive", "--depth", "-1", "--json"])
  136             .output()?;
  137         ensure!(
  138             out.status.success(),
  139             "cannot resolve workspace package filter"
  140         );
  141         let projects: Vec<serde_json::Value> = serde_json::from_slice(&out.stdout)
  142             .context("cannot resolve workspace package filter")?;
  143         for pkg in filter {
  144             ensure!(
  145                 projects.iter().any(|p| p["name"] == *pkg),
  146                 "unknown workspace package in filter: {pkg}"
  147             );
  148         }
  149     }
  150     let out = selected(true)
  151         .args([
  152             "install",
  153             "--frozen-lockfile",
  154             "--ignore-scripts",
  155             "--ignore-pnpmfile",
  156         ])
  157         .output()?;
  158     ensure!(
  159         out.status.success(),
  160         "frozen pnpm install failed: {}{}",
  161         String::from_utf8_lossy(&out.stdout),
  162         String::from_utf8_lossy(&out.stderr)
  163     );
  164     Ok([node, pnpm])
  165 }
  166 
  167 pub(super) fn execute(
  168     engine: VfsEngine,
  169     tools: Option<&Tools>,
  170     command: &[String],
  171     registry: &Path,
  172     cancellation: Option<&super::AtomicBool>,
  173 ) -> Result<(ExecReport, String, String)> {
  174     let attempt = super::attempt::Attempt::begin(registry)?;
  175     let path = attempt.path();
  176     let result = (|| {
  177         let session =
  178             crate::lazy_slot::mount_engine(Arc::new(Mutex::new(engine)), &path, &attempt.name)
  179                 .context("mounting diagnostic FUSE")?;
  180         let start = Instant::now();
  181         let cmd = &mut sandbox(&path, tools, false);
  182         cmd.args(command);
  183         let never_cancel = super::AtomicBool::new(false);
  184         let out = cancellable_output(cmd, cancellation.unwrap_or(&never_cancel))?;
  185         let elapsed = start.elapsed();
  186         drop(session);
  187         let mut digest = blake3::Hasher::new();
  188         for bytes in [&out.stdout, &out.stderr] {
  189             digest
  190                 .update(&(bytes.len() as u64).to_le_bytes())
  191                 .update(bytes);
  192         }
  193         Ok((
  194             ExecReport {
  195                 exit_code: out.status.code().unwrap_or(1),
  196                 stdout: String::from_utf8_lossy(&out.stdout).into_owned(),
  197                 stderr: String::from_utf8_lossy(&out.stderr).into_owned(),
  198                 duration_ms: elapsed.as_millis(),
  199                 duration_us: elapsed.as_micros() as u64,
  200             },
  201             attempt.name.clone(),
  202             digest.finalize().to_string(),
  203         ))
  204     })();
  205     attempt
  206         .retire()
  207         .with_context(|| format!("failed to retire {}", path.display()))?;
  208     result
  209 }
  210 
  211 const STREAM_LIMIT: u64 = 1024 * 1024;
  212 
  213 // Own the child handle until reaped. Never signal a cached PID. The two
  214 // readers keep a verbose child from filling either pipe while we wait.
  215 fn cancellable_output(cmd: &mut Command, flag: &super::AtomicBool) -> Result<std::process::Output> {
  216     use std::{
  217         io::Read,
  218         process::{Output, Stdio},
  219         thread,
  220         time::Duration,
  221     };
  222     super::check_cancelled(Some(flag))?;
  223     let mut child = cmd
  224         .stdin(Stdio::null())
  225         .stdout(Stdio::piped())
  226         .stderr(Stdio::piped())
  227         .spawn()?;
  228     fn read(pipe: impl Read, abort: &super::AtomicBool) -> Result<Vec<u8>> {
  229         let mut bytes = vec![];
  230         let result = pipe.take(STREAM_LIMIT + 1).read_to_end(&mut bytes);
  231         if result.is_err() || bytes.len() as u64 > STREAM_LIMIT {
  232             // Even a child ignoring EPIPE must be stopped and reaped.
  233             abort.store(true, std::sync::atomic::Ordering::Release);
  234             result?;
  235             anyhow::bail!("virtual diagnostic output exceeds 1 MiB per stream");
  236         }
  237         Ok(bytes)
  238     }
  239     let abort = super::AtomicBool::new(false);
  240     thread::scope(|scope| {
  241         let stdout = child.stdout.take().unwrap();
  242         let stderr = child.stderr.take().unwrap();
  243         let out = scope.spawn(|| read(stdout, &abort));
  244         let err = scope.spawn(|| read(stderr, &abort));
  245         let status = loop {
  246             if let Some(status) = child.try_wait()? {
  247                 break status;
  248             }
  249             if flag.load(std::sync::atomic::Ordering::Acquire)
  250                 || abort.load(std::sync::atomic::Ordering::Acquire)
  251             {
  252                 // Terminating the sandbox supervisor tears down the private
  253                 // PID namespace. Do not release pins before reaping it.
  254                 let _ = child.kill();
  255                 break child.wait()?;
  256             }
  257             thread::sleep(Duration::from_millis(20));
  258         };
  259         let stdout = out
  260             .join()
  261             .map_err(|_| anyhow::anyhow!("stdout reader failed"))??;
  262         let stderr = err
  263             .join()
  264             .map_err(|_| anyhow::anyhow!("stderr reader failed"))??;
  265         super::check_cancelled(Some(flag))?;
  266         Ok(Output {
  267             status,
  268             stdout,
  269             stderr,
  270         })
  271     })
  272 }
~~~~

~~~~
  295     }
  296 
  297     #[test]
  298     fn virtual_source_rejects_excess_output_even_on_success() {
  299         let mut cmd = Command::new("head");
  300         cmd.args(["-c", "1048577", "/dev/zero"]);
  301         let error = cancellable_output(&mut cmd, &AtomicBool::new(false)).unwrap_err();
  302         assert!(error.to_string().contains("exceeds"));
  303     }
~~~~

## attempt

`crates/vepo-project/src/pnpm/attempt.rs`

~~~~
   13 pub(super) struct Attempt {
   14     owner: File,
   15     dir: PathBuf,
   16     pub name: String,
   17 }
   18 
   19 impl Drop for Attempt {
   20     fn drop(&mut self) {
   21         // Between fork and exec another thread's child can temporarily hold
   22         // a duplicate of this descriptor. Closing our copy alone can leave
   23         // the next recovery scan seeing an owner that has already finished.
   24         let _ = self.owner.unlock();
   25     }
   26 }
   27 
   28 impl Attempt {
   29     pub fn begin(parent: &Path) -> Result<Self> {
   30         fs::create_dir_all(parent)?;
   31         let parent = parent.canonicalize()?;
   32         // Serialize only registration and recovery, never user execution.
   33         let registry = File::open(&parent)?;
   34         registry.lock()?;
   35         for entry in fs::read_dir(&parent)? {
   36             let entry = entry?;
   37             let name = entry.file_name().to_string_lossy().into_owned();
   38             if !name
   39                 .strip_prefix("vepo-")
   40                 .is_some_and(|s| s.len() == 16 && s.bytes().all(|c| c.is_ascii_hexdigit()))
   41             {
   42                 continue;
   43             }
   44             let dir = entry.path();
   45             let owner = match File::options()
   46                 .read(true)
   47                 .custom_flags(libc::O_DIRECTORY | libc::O_NOFOLLOW)
   48                 .open(&dir)
   49             {
   50                 Ok(file) => file,
   51                 Err(e) if e.kind() == ErrorKind::NotFound => continue,
   52                 Err(e) => return Err(e.into()),
   53             };
   54             match owner.try_lock() {
   55                 Err(std::fs::TryLockError::WouldBlock) => continue,
   56                 Err(std::fs::TryLockError::Error(e)) => return Err(e.into()),
   57                 Ok(()) => {}
   58             }
   59             let dead = Self { owner, dir, name };
   60             dead.recover()?;
   61         }
   62         let name = format!("vepo-{}", vepo_core::events::new_op_id());
   63         let dir = parent.join(&name);
   64         fs::create_dir(&dir)?;
   65         let owner = File::open(&dir)?;
   66         owner.lock()?;
   67         let run = Self { owner, dir, name };
   68         fs::create_dir(run.path())?;
   69         Ok(run)
   70     }
   71 
   72     pub fn path(&self) -> PathBuf {
   73         self.dir.join("root")
   74     }
   75 
   76     /// remove_dir fails on both a busy mount and unexpected files. Only
   77     /// attempt lazy detach when mountinfo confirms our FUSE label and path.
   78     fn recover(&self) -> Result<()> {
   79         // The owner can retire after we open its directory and before
   80         // we acquire its lock. A removed directory needs no recovery.
   81         if self.owner.metadata()?.nlink() == 0 {
   82             return Ok(());
   83         }
   84         let root = self.path();
   85         let path = root
   86             .to_str()
   87             .context("non-UTF8 mount path")?
   88             .replace('\\', "\\134")
   89             .replace(' ', "\\040")
   90             .replace('\t', "\\011")
   91             .replace('\n', "\\012");
   92         for line in fs::read_to_string("/proc/self/mountinfo")?.lines() {
   93             if line.split_whitespace().nth(4) != Some(path.as_str()) {
   94                 continue;
   95             }
   96             let (_, source) = line.split_once(" - ").context("invalid mount record")?;
   97             ensure!(
   98                 source.starts_with(&format!("fuse {} ", self.name)),
   99                 "unexpected volume on {path}"
  100             );
  101             ensure!(
  102                 Command::new("/usr/bin/fusermount3")
  103                     .arg("-uz")
  104                     .arg(&root)
  105                     .status()?
  106                     .success(),
  107                 "cannot detach abandoned virtual diagnostic {path}"
  108             );
  109         }
  110         self.retire()
  111     }
  112 
  113     pub fn retire(&self) -> Result<()> {
  114         match fs::remove_dir(self.path()) {
  115             Err(e) if e.kind() == ErrorKind::NotFound => (),
  116             result => result?,
  117         }
  118         fs::remove_dir(&self.dir)?;
  119         Ok(())
  120     }
  121 }
  122 
  123 #[cfg(test)]
  124 mod tests {
  125     use super::*;
  126     #[test]
  127     fn virtual_source_recovery_racing_successful_retirement() {
  128         let tmp = tempfile::tempdir().unwrap();
  129         let run = Attempt::begin(tmp.path()).unwrap();
  130         let scan = Attempt {
  131             owner: File::open(&run.dir).unwrap(),
  132             dir: run.dir.clone(),
  133             name: run.name.clone(),
  134         };
  135         run.retire().unwrap();
  136         drop(run);
  137         scan.owner.try_lock().unwrap();
  138         scan.recover().unwrap();
  139         assert!(!scan.dir.exists());
  140     }
  141 
  142     #[test]
  143     fn restart_only_reclaims_abandoned_attempts() {
  144         let tmp = tempfile::tempdir().unwrap();
  145         let a = Attempt::begin(tmp.path()).unwrap();
  146         let b = Attempt::begin(tmp.path()).unwrap();
  147         let path = b.path();
  148         assert!(a.path().exists());
  149         // Model a sibling between fork and exec. It has no attempt of its
  150         // own at this path and must not extend the dead owner's lifetime.
  151         let _other_handle = b.owner.try_clone().unwrap();
  152         drop(b);
  153         let c = Attempt::begin(tmp.path()).unwrap();
  154         assert!(!path.exists());
  155         assert!(a.path().exists());
  156         assert!(c.path().exists());
  157         fs::write(c.path().join("unexpected"), "retain").unwrap();
  158         assert!(c.retire().is_err());
  159         assert!(c.path().join("unexpected").exists());
  160         a.retire().unwrap();
  161     }
  162 }
~~~~

## tools

`crates/vepo-project/src/pnpm/installation.rs`

~~~~
   52 pub(super) struct Tools {
   53     pub node: PathBuf,
   54     pub pnpm: PathBuf,
   55 }
   56 
   57 impl Tools {
   58     pub fn locate() -> Result<Self> {
   59         let env = std::env::var_os("VEPO_PNPM_TOOLS").context(
   60             "set VEPO_PNPM_TOOLS to a trusted directory containing standalone node and pnpm binaries",
   61         )?;
   62         let root = PathBuf::from(env);
   63         ensure!(
   64             root.is_absolute(),
   65             "VEPO_PNPM_TOOLS must be an absolute path"
   66         );
   67         Ok(Self {
   68             node: root.join("node").canonicalize()?,
   69             pnpm: root.join("pnpm").canonicalize()?,
   70         })
   71     }
   72     fn hashes(&self) -> Result<[String; 2]> {
   73         let hash = |p: &Path| -> Result<String> {
   74             let mut hasher = blake3::Hasher::new();
   75             std::io::copy(&mut fs::File::open(p)?, &mut hasher)?;
   76             Ok(hasher.finalize().to_string())
   77         };
   78         Ok([hash(&self.node)?, hash(&self.pnpm)?])
   79     }
   80 }
~~~~

~~~~
  352 pub(super) fn load(cache: &Path, id: &str, files: &Files, tools: &Tools) -> Result<Installation> {
  353     ensure!(
  354         id.len() == 64 && id.bytes().all(|c| c.is_ascii_hexdigit()),
  355         "invalid installation ID"
  356     );
  357     let dir = cache.join(id);
  358     let mut bytes = Vec::new();
  359     open_regular(&dir.join("record.json"))
  360         .context("missing installation record, run prepare-pnpm")?
  361         .read_to_end(&mut bytes)?;
  362     ensure!(
  363         blake3::hash(&bytes).to_hex().as_str() == id,
  364         "damaged installation record"
  365     );
  366     let record: Record = serde_json::from_slice(&bytes)?;
  367     ensure!(
  368         // Version 3 filtered installs may omit dependencies of a linked
  369         // workspace. The unfiltered image layout and checks are unchanged.
  370         (record.format == 4 || (record.format == 3 && record.filter.is_empty()))
  371             && record.platform == platform(),
  372         "installation platform or format changed, run prepare-pnpm"
  373     );
  374     let wanted = fingerprint(files);
  375     for path in record.inputs.keys().chain(wanted.keys()) {
  376         if record.inputs.get(path) != wanted.get(path) {
  377             bail!("installation input changed: {path}. Run prepare-pnpm");
  378         }
  379     }
  380     ensure!(
  381         record.tools == tools.hashes()?,
  382         "node or pnpm changed, run prepare-pnpm"
  383     );
  384     let (layer, image) = open_image(&dir, &record.packages, files)?;
  385     Ok(Installation {
  386         layer,
  387         image,
  388         input_times: record.input_times,
  389     })
  390 }
~~~~

## vfs

`crates/vepo-project/src/vfs_engine.rs`

~~~~
  305         let mut engine = Self::new(
  306             root,
  307             volume,
  308             identity,
  309             view,
  310             opts.virtual_env_file.as_deref(),
  311             opts.readonly_slot || !opts.capture_writes,
  312             opts.readonly_paths.clone(),
  313         )?;
  314         let git = crate::git_lower::GitLower::open(&engine.repo_root, base)?;
  315         engine.readonly_paths.push(".git".into());
  316         Ok((engine, git, base))
  317     }
  318 
  319     /// A diagnostic owns a fresh disposable upper layer. Only this engine
  320     /// receives the frozen files. No capture or ownership transfer follows.
  321     pub(crate) fn for_attempt(
  322         view: &VirtualView<'_>,
  323         opts: &MountOpts,
  324         draft: vepo_core::store::drafts::Buffers,
  325         packages: BTreeMap<String, DeltaEntry>,
  326         input_times: BTreeMap<String, std::time::Duration>,
  327     ) -> Result<Self, VfsError> {
  328         let (mut engine, git, _) = Self::from_revision(view.repo_root(), "vepo", view, opts)?;
  329         engine.git = Some(git);
  330         engine.readonly = false;
  331         engine.input_times = input_times;
  332         for (path, buf) in draft {
  333             if validate_rel_path(&path).map_err(|_| VfsError::PermissionDenied)? != path {
  334                 return Err(VfsError::PermissionDenied);
  335             }
  336             Self::record_delta_ancestors(&mut engine.delta_dirs, &path);
  337             engine.delta_deleted.remove(&path);
  338             engine.delta_files.insert(
  339                 path,
  340                 DeltaEntry::File {
  341                     bytes: Arc::new(buf.data),
  342                     executable: buf.executable,
  343                 },
  344             );
  345         }
  346         for (path, entry) in packages {
  347             Self::record_delta_ancestors(&mut engine.delta_dirs, &path);
  348             if engine.delta_files.insert(path, entry).is_some() {
  349                 return Err(VfsError::AlreadyExists);
  350             }
  351         }
  352         Ok(engine)
  353     }
~~~~

~~~~
  385         for raw_rel in view.touched_paths() {
  386             let rel = validate_rel_path(&raw_rel)
  387                 .map_err(|e| VfsError::InvalidArgument(e.to_string()))?;
  388             use vepo_direct::source::Leaf;
  389             let entry = match view.leaf(&rel).map_err(|e| {
  390                 VfsError::InvalidArgument(format!("failed to project delta path `{rel}`: {e}"))
  391             })? {
  392                 Leaf::Link(raw) => DeltaEntry::Symlink {
  393                     target: String::from_utf8(raw).map_err(|_| {
  394                         VfsError::InvalidArgument(format!("non-UTF-8 link at {rel}"))
  395                     })?,
  396                 },
  397                 Leaf::File(bytes, executable) => DeltaEntry::File {
  398                     bytes: Arc::new(bytes),
  399                     executable,
  400                 },
  401                 Leaf::Absent => {
  402                     deleted.insert(rel);
  403                     continue;
  404                 }
~~~~

~~~~
  523     fn check_writable(&self, rel: &str) -> Result<(), VfsError> {
  524         if self.readonly {
  525             return Err(VfsError::PermissionDenied);
  526         }
  527         for ro in &self.readonly_paths {
  528             if rel == ro || rel.starts_with(&format!("{ro}/")) {
  529                 return Err(VfsError::PermissionDenied);
  530             }
  531         }
  532         Ok(())
  533     }
~~~~

~~~~
  808         if let Some(git) = &mut self.git {
  809             let (kind, mode, size) = git.stat(rel)?;
  810             if kind != VfsItemKind::Directory {
  811                 self.git_leaves.insert(rel.to_owned());
  812             }
  813             let (sec, nsec) = self.mount_time;
  814             return Ok(VfsAttr {
  815                 ino,
  816                 parent_ino,
  817                 kind,
  818                 size,
  819                 mode,
  820                 uid: self.uid,
  821                 gid: self.gid,
  822                 nlink: if kind == VfsItemKind::Directory { 2 } else { 1 },
  823                 atime_sec: sec,
  824                 atime_nsec: nsec,
  825                 mtime_sec: sec,
  826                 mtime_nsec: nsec,
  827                 ctime_sec: sec,
  828                 ctime_nsec: nsec,
  829             });
  830         }
  831 
  832         // 3. Fall through to host repo (zero-copy read-only passthrough)
  833         let host = self.host_path(rel);
  834         let meta = fs::symlink_metadata(&host).map_err(|e| {
~~~~

~~~~
 1077         if self.git.is_some()
 1078             || self.upper.contains_key(&rel)
 1079             || self.delta_files.contains_key(&rel)
 1080         {
 1081             return Ok(slice_bytes(&self.file_body(&rel)?, offset, len));
 1082         }
 1083         // Direct range read from host file (zero full-file copy for large files)
 1084         let host = self.host_path(&rel);
 1085         let mut f = fs::File::open(&host)?;
 1086         f.seek(SeekFrom::Start(offset))?;
 1087         let mut buf = vec![0u8; len];
~~~~

~~~~
 1102     fn file_body(&mut self, rel: &str) -> Result<Arc<Vec<u8>>, VfsError> {
 1103         if let Some(UpperEntry::File { bytes, .. }) = self.upper.get(rel) {
 1104             return Ok(Arc::clone(bytes));
 1105         }
 1106         if rel == ".git" {
 1107             if let Some(git) = &mut self.git {
 1108                 git.ensure_index()?;
 1109             }
 1110         }
 1111         match self.delta_files.get(rel) {
 1112             Some(DeltaEntry::File { bytes, .. }) => return Ok(Arc::clone(bytes)),
 1113             Some(DeltaEntry::Packed { file, .. }) => return Ok(file.bytes()?),
 1114             _ => {}
 1115         }
 1116         if let Some(git) = &mut self.git {
 1117             return git.blob(rel).map(Arc::new);
 1118         }
 1119         Ok(Arc::new(fs::read(self.host_path(rel))?))
~~~~

~~~~
 1144     pub fn write(&mut self, ino: u64, offset: u64, data: &[u8]) -> Result<u64, VfsError> {
 1145         if let Some((attr, bytes)) = self.detached.get_mut(&ino) {
 1146             if attr.kind != VfsItemKind::File {
 1147                 return Err(VfsError::IsADirectory);
 1148             }
 1149             write_range(Arc::make_mut(bytes), offset, data)?;
 1150             attr.size = bytes.len() as u64;
 1151             (attr.mtime_sec, attr.mtime_nsec) = now_timespec();
 1152             return Ok(data.len() as u64);
 1153         }
 1154         let rel = self.path_for_ino(ino)?;
 1155         self.check_writable(&rel)?;
 1156         self.ensure_upper_file(&rel)?;
 1157         let (sec, nsec) = now_timespec();
 1158         if let Some(UpperEntry::File {
 1159             bytes,
 1160             mtime_sec,
 1161             mtime_nsec,
 1162             ..
 1163         }) = self.upper.get_mut(&rel)
 1164         {
 1165             write_range(Arc::make_mut(bytes), offset, data)?;
 1166             *mtime_sec = sec;
 1167             *mtime_nsec = nsec;
 1168             Ok(data.len() as u64)
~~~~

~~~~
 1381         // Prepare the entire move first. Resolve both the old and new
 1382         // protections for every child, including already-open descendants.
 1383         let mut pending = vec![(old.clone(), source)];
 1384         let mut moved = Vec::new();
 1385         while let Some((from, a)) = pending.pop() {
 1386             let to = format!("{new}{}", &from[old.len()..]);
 1387             self.check_writable(&from)?;
 1388             self.check_writable(&to)?;
 1389             let (mtime_sec, mtime_nsec) = (a.mtime_sec, a.mtime_nsec);
 1390             let entry = match a.kind {
 1391                 VfsItemKind::Directory => {
 1392                     for (name, id, _) in self.collect_dir_children(&from)? {
 1393                         pending.push((Self::join_rel(&from, &name), self.getattr(id)?));
 1394                     }
 1395                     UpperEntry::Dir {
 1396                         mode: a.mode,
~~~~

~~~~
 1620 fn write_range(bytes: &mut Vec<u8>, offset: u64, data: &[u8]) -> Result<(), VfsError> {
 1621     if data.is_empty() {
 1622         return Ok(());
 1623     }
 1624     let end = offset
 1625         .checked_add(data.len() as u64)
 1626         .ok_or_else(|| VfsError::Io(std::io::Error::from_raw_os_error(libc::EFBIG)))?;
 1627     if end > bytes.len() as u64 {
 1628         resize_file(bytes, end)?;
 1629     }
 1630     bytes[offset as usize..end as usize].copy_from_slice(data);
 1631     Ok(())
 1632 }
 1633 
~~~~

## git

`crates/vepo-project/src/git_lower.rs`

~~~~
   30 impl GitLower {
   31     pub fn open(path: &Path, base: &str) -> Result<Self, VfsError> {
   32         let repo = gix::open_opts(path, gix::open::Options::isolated()).map_err(io)?;
   33         let root = source::open_tree(&repo, base).map_err(io)?.id;
   34         Ok(Self {
   35             repo,
   36             root,
   37             trees: HashMap::new(),
   38             sizes: HashMap::new(),
   39             git_dir: None,
   40             index_ready: false,
   41         })
   42     }
~~~~

~~~~
   81     fn tree(&mut self, id: ObjectId) -> Result<&HashMap<String, Entry>, VfsError> {
   82         if let std::collections::hash_map::Entry::Vacant(slot) = self.trees.entry(id) {
   83             let tree = source::tree(&self.repo, id).map_err(io)?;
   84             let mut children = HashMap::new();
   85             for entry in tree.iter() {
   86                 let entry = entry.map_err(io)?;
   87                 let name = std::str::from_utf8(entry.filename()).map_err(io)?;
   88                 let mode = entry.mode();
   89                 let (kind, mode) = if mode.is_tree() || mode.is_commit() {
   90                     (VfsItemKind::Directory, 0o755)
   91                 } else if mode.is_link() {
   92                     (VfsItemKind::Symlink, 0o777)
   93                 } else {
   94                     (
   95                         VfsItemKind::File,
   96                         if mode.is_executable() { 0o755 } else { 0o644 },
   97                     )
   98                 };
   99                 // An uninitialized gitlink appears as an empty directory.
  100                 let id = if entry.mode().is_commit() {
  101                     ObjectId::empty_tree(self.repo.object_hash())
  102                 } else {
  103                     entry.oid().to_owned()
  104                 };
  105                 children.insert(name.to_owned(), Entry { id, kind, mode });
  106             }
  107             slot.insert(children);
  108         }
  109         Ok(&self.trees[&id])
~~~~

## mount

`crates/vepo-project/src/lazy_slot.rs`

~~~~
  141 #[cfg(target_os = "linux")]
  142 pub(crate) fn mount_engine(
  143     engine: Arc<Mutex<VfsEngine>>,
  144     mount_path: &std::path::Path,
  145     name: &str,
  146 ) -> std::io::Result<fuser::BackgroundSession> {
  147     fuser::spawn_mount2(
  148         crate::linux_fuse::Fuse(engine),
  149         mount_path,
  150         &[
  151             fuser::MountOption::FSName(name.into()),
  152             fuser::MountOption::DefaultPermissions,
  153             fuser::MountOption::NoSuid,
  154             fuser::MountOption::NoDev,
  155         ],
  156     )
  157 }
~~~~

## policy

`crates/vepo-project/src/execution.rs`

~~~~
   11 impl MountOpts {
   12     /// The caller's config snapshot must also supply the check command and backend.
   13     pub fn for_run(
   14         cfg: &VepoConfig,
   15         target: &str,
   16         op_id: &str,
   17         intent: RunIntent,
   18         readonly: Vec<String>,
   19     ) -> Self {
   20         let mut readonly_paths = cfg.readonly_paths.clone();
   21         for path in readonly {
   22             if !readonly_paths.contains(&path) {
   23                 readonly_paths.push(path);
   24             }
   25         }
   26         Self {
   27             readonly_paths,
   28             env_templates: cfg.env.clone(),
   29             on_mount_hook: cfg.hooks.on_mount.clone(),
   30             on_teardown_hook: cfg.hooks.on_teardown.clone(),
   31             writable_deps: cfg.writable_deps,
   32             capture_writes: intent == RunIntent::Capture,
   33             delta_name: Some(target.to_owned()),
   34             services: cfg.services.clone(),
   35             sync_files: cfg.sync_files.clone(),
   36             setup_cmd: cfg.setup_cmd.clone(),
   37             parent_op_id: Some(op_id.to_owned()),
   38             ..Self::default()
   39         }
   40     }
~~~~

## races

`crates/vepo-cli/tests/virtual_source_live.rs`

~~~~
  150 fn virtual_source_live_stream_drains_on_eof_and_reruns_finished_jobs() {
  151     let repo = Repo::new();
  152     let mut snapshot = repo.snapshot();
  153     let mut live = repo.stream(&["live", "--jobs", "1"]);
  154     for generation in [1, 2] {
  155         snapshot["generation"] = json!(generation);
  156         live.send(&snapshot);
  157         if generation == 2 {
  158             drop(live.child.stdin.take());
  159         }
  160         live.expect("accepted", generation);
  161         let inputs = &snapshot["checks"][0]["inputs"];
  162         let start = live.expect("started", generation);
  163         assert_eq!(&start["inputs"], inputs);
  164         assert_eq!(start["integrated"], inputs[0]);
  165         let failure = live.expect("failed", generation);
  166         assert_eq!(failure["key"], "unit");
  167         assert_eq!(failure["started_generation"], generation);
  168         assert_eq!(failure["stale"], false);
  169         assert_eq!(&failure["inputs"], inputs);
  170         #[cfg(not(target_os = "linux"))]
  171         assert!(
  172             failure["error"].as_str().unwrap().contains("Linux"),
  173             "{failure}"
  174         );
  175     }
  176     assert_eq!(live.expect("summary", 2)["success"], false);
  177     live.done(false);
  178 }
  179 
  180 #[test]
  181 fn virtual_source_live_rejects_partial_admission_and_bad_lanes() {
  182     let repo = Repo::new();
  183     for jobs in ["0", "5"] {
  184         let mut live = repo.stream(&["live", "--jobs", jobs]);
  185         live.done(false);
  186     }
  187     for invalid in ["a", &"f".repeat(64)] {
  188         let mut snapshot = repo.snapshot();
  189         snapshot["checks"]
  190             .as_array_mut()
  191             .unwrap()
  192             .push(json!({"key":"other","inputs":[invalid],"argv":["/usr/bin/true"]}));
  193         let mut live = repo.stream(&["live"]);
  194         live.send(&snapshot);
  195         drop(live.child.stdin.take());
  196         assert_eq!(live.expect("summary", 0)["success"], false);
  197         live.done(false);
  198     }
  199 }
  200 
  201 #[test]
  202 fn virtual_source_live_fault_and_interrupt_exit_with_stdin_open() {
  203     let repo = Repo::new();
  204     let snapshot = repo.snapshot();
  205     for interrupt in [false, true] {
  206         let mut live = repo.stream(&["live"]);
  207         live.send(&snapshot);
  208         live.expect("accepted", 1);
  209         live.expect("started", 1);
  210         live.expect("failed", 1);
  211         if interrupt {
  212             // The process is our unreaped child.
  213             assert_eq!(
  214                 unsafe { libc::kill(live.child.id() as i32, libc::SIGINT) },
  215                 0
  216             );
  217         } else {
  218             live.send(&snapshot);
  219         }
  220         assert_eq!(live.expect("summary", 1)["success"], false);
  221         live.done(false);
  222     }
  223 }
  224 
  225 #[test]
~~~~

~~~~
  315     fn retired(repo: &Repo) {
  316         assert!(fs::read_dir(repo.0.path().join(".vepo/pnpm-runs"))
  317             .unwrap()
  318             .next()
  319             .is_none());
  320         assert!(!repo.0.path().join(".ready").exists());
  321     }
  322 
  323     #[test]
  324     #[ignore = "requires Linux FUSE and bubblewrap"]
  325     fn virtual_source_live_reversion_needs_fresh_success() {
  326         let repo = Repo::new();
  327         let mut live = repo.stream(&["live", "--jobs", "1"]);
  328         let mut a = held(&repo);
  329         live.send(&a);
  330         live.expect("accepted", 1);
  331         live.expect("started", 1);
  332         let first = ready(&repo);
  333 
  334         // Change argv only. No lane is free to start generation 2.
  335         let mut b = repo.snapshot();
  336         b["generation"] = json!(2);
  337         live.send(&b);
  338         live.expect("accepted", 2);
  339         live.expect("superseded", 1);
  340         a["generation"] = json!(3);
  341         live.send(&a);
  342         live.expect("accepted", 3);
  343         live.expect("superseded", 2);
  344         drop(live.child.stdin.take());
  345 
  346         fs::write(first.join(".release"), "").unwrap();
  347         let stale = live.expect("finished", 1);
  348         assert_eq!(stale["stale"], true);
  349         assert_eq!(stale["inputs"], a["checks"][0]["inputs"]);
  350         assert_eq!(stale["diagnostic"]["receipt"]["retired"], true);
  351         live.expect("started", 3);
  352         let second = ready(&repo);
  353         assert_ne!(first, second);
  354         fs::write(second.join(".release"), "").unwrap();
  355         let current = live.expect("finished", 3);
  356         assert_eq!(current["started_generation"], 3);
  357         assert_eq!(current["stale"], false);
  358         assert_eq!(current["inputs"], a["checks"][0]["inputs"]);
  359         assert_eq!(current["diagnostic"]["receipt"]["retired"], true);
  360         assert_eq!(live.expect("summary", 3)["success"], true);
  361         live.done(true);
  362         retired(&repo);
  363     }
  364 
  365     #[test]
  366     #[ignore = "requires Linux FUSE and bubblewrap"]
  367     fn virtual_source_live_mcp_disconnect_retires_without_next_request() {
  368         let repo = Repo::new();
  369         let snapshot = held(&repo);
  370         for eof in [false, true] {
  371             // This client disappears before the finite call can send any reply.
  372             let mut mcp = repo.read_events(&["mcp"], 0);
  373             mcp.send(&json!({"jsonrpc":"2.0","method":"tools/call","id":42,"params":{"name":"vepo_live","arguments":{"snapshot":snapshot}}}));
  374             if eof {
  375                 drop(mcp.child.stdin.take());
  376             }
  377             ready(&repo);
  378             drop(mcp.child.stdout.take());
  379             mcp.done(false);
  380             retired(&repo);
  381         }
  382     }
  383 
  384     #[test]
  385     #[ignore = "requires Linux FUSE and bubblewrap"]
  386     fn virtual_source_live_cancel_active_cli_and_mcp() {
  387         let repo = Repo::new();
  388         let snapshot = held(&repo);
  389         let mut live = repo.stream(&["live"]);
  390         live.send(&snapshot);
  391         live.expect("accepted", 1);
  392         live.expect("started", 1);
  393         ready(&repo);
  394         assert_eq!(
  395             unsafe { libc::kill(live.child.id() as i32, libc::SIGINT) },
  396             0
  397         );
  398         assert_eq!(
  399             live.expect("cancelled", 1)["inputs"],
  400             snapshot["checks"][0]["inputs"]
  401         );
  402         assert_eq!(live.expect("summary", 1)["success"], false);
  403         live.done(false);
  404         retired(&repo);
  405 
  406         let mut broken = repo.read_events(&["live"], 2);
  407         broken.send(&snapshot);
  408         broken.expect("accepted", 1);
  409         broken.expect("started", 1);
  410         ready(&repo);
  411         drop(broken.child.stdout.take());
  412         broken.done(false);
  413         retired(&repo);
  414 
  415         let mut mcp = repo.stream(&["mcp"]);
  416         mcp.send(&json!({"jsonrpc":"2.0","method":"tools/call","id":42,"params":{"name":"vepo_live","arguments":{"snapshot":snapshot}}}));
  417         ready(&repo);
  418         mcp.send(
  419             &json!({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":42}}),
  420         );
  421         let reply = mcp.next();
  422         assert_eq!(reply["id"], 42);
  423         assert_eq!(reply["result"]["isError"], true, "{reply}");
  424         assert!(
  425             reply["result"]["content"][0]["text"]
  426                 .as_str()
  427                 .unwrap()
  428                 .contains("cancel"),
  429             "{reply}"
  430         );
  431         retired(&repo);
  432         drop(mcp.child.stdin.take());
  433         mcp.done(true);
  434     }
  435 }
~~~~

## refusal

`crates/vepo-cli/tests/virtual_source_refusal.rs`

~~~~
   94 #[test]
   95 fn virtual_source_rejects_incompatible_options() {
   96     let f = Fixture::new();
   97     f.reject_cli("saved", &["--virtual"], "capture off");
   98     f.reject_cli(
   99         "saved",
  100         &["--virtual", "--no-capture", "--backend", "remote"],
  101         "backend",
  102     );
  103     f.reject_cli(
  104         "saved",
  105         &["--no-capture", "--draft-token", "x"],
  106         "draft-token",
  107     );
  108     for flag in [
  109         "--no-sandbox",
  110         "--writable-deps",
  111         "--keep-artifacts",
  112         "--pty",
  113         "--on-mount=true",
  114         "--on-teardown=true",
  115         "--env-file=file",
  116         "--manifest=file",
  117     ] {
  118         f.reject_cli(
  119             "saved",
  120             &["--virtual", "--no-capture", flag],
  121             "cannot be used with",
  122         );
  123     }
  124     for (key, value, reason) in [
  125         ("delta", json!(false), "delta"),
  126         ("backend", json!("remote"), "backend"),
  127         ("virtual", json!("true"), "virtual"),
  128         ("virtual", Value::Null, "virtual"),
  129         ("capture", json!(true), "capture off"),
  130         ("capture", json!(0), "capture"),
  131         ("readonly_paths", json!([1]), "readonly"),
  132         ("command", json!(["echo", false]), "command"),
  133         ("installation", Value::Null, "installation"),
  134         ("draft_token", json!(1), "draft"),
  135     ] {
  136         let mut args = f.request("saved");
  137         args[key] = value;
  138         f.reject_mcp(args, reason);
  139     }
  140     let mut args = f.request("saved");
  141     args.as_object_mut().unwrap().remove("capture");
  142     f.reject_mcp(args, "capture off");
  143     let mut args = f.request("saved");
  144     args["virtual"] = json!(false);
  145     args["draft_token"] = json!("x");
  146     f.reject_mcp(args, "draft");
  147 }
  148 
  149 #[test]
  150 fn virtual_source_never_downgrades_installation() {
  151     let f = Fixture::new();
  152     for explicit in [false, true] {
  153         let mut flags = vec!["--installation", "wrong", "--no-capture"];
  154         let mut args = f.request("saved");
  155         args["installation"] = json!("wrong");
  156         if explicit {
  157             flags.push("--virtual");
  158         } else {
  159             args.as_object_mut().unwrap().remove("virtual");
  160         }
  161         f.reject_cli("saved", &flags, "invalid installation ID");
  162         f.reject_mcp(args, "invalid installation ID");
  163     }
  164 }
  165 
~~~~

~~~~
  212 #[test]
  213 fn virtual_source_requires_fuse() {
  214     #[cfg(target_os = "linux")]
  215     if std::env::var("VEPO_TEST_NO_FUSE").as_deref() != Ok("1") {
  216         eprintln!("Linux missing-FUSE proof not requested; set VEPO_TEST_NO_FUSE=1 on a host without /dev/fuse");
  217         return;
  218     }
  219     #[cfg(target_os = "linux")]
  220     assert!(!std::path::Path::new("/dev/fuse").try_exists().unwrap());
  221     let f = Fixture::new();
  222     let saved: Value =
  223         serde_json::from_str(&f.run(VEPO, &["read", "saved", "source", "--json"], "", true))
  224             .unwrap();
  225     for target in ["saved", saved["delta_id"].as_str().unwrap()] {
  226         f.reject_cli(
  227             target,
  228             &["--virtual", "--no-capture", "--readonly", "source"],
  229             "FUSE",
  230         );
  231         let mut args = f.request(target);
  232         args["readonly_paths"] = json!(["source"]);
  233         f.reject_mcp(args, "FUSE");
  234     }
  235 }
  236 
  237 #[test]
  238 fn virtual_source_refuses_configured_side_effects() {
  239     let f = Fixture::new();
  240     for config in [
  241         "backend = \"remote\"",
  242         "setup_cmd = \"true\"",
  243         "hooks.on_mount = \"true\"",
  244         "hooks.on_teardown = \"true\"",
  245         "services.db.mode = \"cow-file\"",
  246         "writable_deps = true",
  247         "sync_files = [\"source\"]",
  248         "env.SECRET = \"value\"",
  249     ] {
  250         fs::write(f.0.path().join("vepo.toml"), config).unwrap();
  251         f.reject_cli(
  252             "saved",
  253             &["--virtual", "--no-capture"],
  254             "unsupported configured",
  255         );
  256         f.reject_mcp(f.request("saved"), "unsupported configured");
  257     }
  258 }
  259 
  260 #[test]
  261 fn virtual_source_refuses_unfinished_transitions_without_repair() {
  262     let f = Fixture::new();
  263     let marker = vepo_project::lease_client::transition_path(f.0.path(), "saved");
  264     fs::create_dir_all(marker.parent().unwrap()).unwrap();
  265     fs::write(&marker, b"in progress").unwrap();
  266     f.reject_cli(
  267         "saved",
  268         &["--virtual", "--no-capture"],
  269         "unfinished transition",
  270     );
  271     f.reject_mcp(f.request("saved"), "unfinished transition");
  272     assert_eq!(fs::read(marker).unwrap(), b"in progress");
  273 }
~~~~

## python

`crates/vepo-cli/tests/virtual_source.rs`

~~~~
  184     for (target, id, n, code) in [(pass.as_str(), &pass, 42, 0), ("fail", &fail, 7, 1)] {
  185         let mut args = vec![
  186             "run",
  187             target,
  188             "--virtual",
  189             "--no-capture",
  190             "--readonly",
  191             "protected",
  192             "--",
  193         ];
  194         args.extend(PYTHON);
  195         let out = repo.run(VEPO, &args, "", code);
  196         let stderr = String::from_utf8(out.stderr).unwrap();
  197         let label = inspect(std::str::from_utf8(&out.stdout).unwrap(), &stderr, n);
  198         assert!(
  199             stderr.contains(&format!(
  200                 "delta={id} exit={code} attempt={label} retired=true base={}",
  201                 base.trim()
  202             )),
  203             "{stderr}"
  204         );
  205     }
  206     let draft = repo.cli(&["draft", "start", "repair", "--from", "fail"]);
  207     let token = draft["heads"][0]["token"].as_str().unwrap();
  208     let edited = repo.run(
  209         VEPO,
  210         &["draft", "edit", "repair", "--token", token],
  211         r#"[{"path":"sibling.py","start_byte":9,"end_byte":10,"content":"42"}]"#,
  212         0,
  213     );
  214     let state: Value = serde_json::from_slice(&edited.stdout).unwrap();
  215     let token = state["heads"][0]["token"].as_str().unwrap();
  216     for (target, n, code) in [("repair", 42, 0), (fail.as_str(), 7, 1)] {
  217         let mut args = json!({"delta":target,"command":PYTHON,"virtual":true,"capture":false,"readonly_paths":["protected"]});
  218         if target == "repair" {
  219             args["draft_token"] = json!(token);
  220         }
  221         let result = repo.mcp(args);
  222         assert_eq!(result["delta_id"], fail);
  223         assert!(result["installation"].is_null());
  224         let exec = &result["exec"];
  225         assert_eq!(exec["exit_code"], code, "{exec}");
  226         let label = inspect(
  227             exec["stdout"].as_str().unwrap(),
  228             exec["stderr"].as_str().unwrap(),
  229             n,
  230         );
  231         let receipt = &result["receipt"];
  232         assert_eq!(receipt["base"], base.trim());
  233         assert_eq!(receipt["attempt"], label);
  234         assert_eq!(receipt["retired"], true);
  235         assert_eq!(receipt["exit_code"], code);
  236         assert!(receipt["installation"].is_null());
  237         if target == "repair" {
  238             assert_eq!(
  239                 receipt["draft_digest"],
  240                 blake3::hash(token.as_bytes()).to_string()
  241             );
  242         }
  243     }
  244     let trace = fs::read_to_string(root.join(".diagnostic-trace")).unwrap();
  245     assert!(!trace.contains(token) && !trace.contains("unittest"));
  246     journal[2]["draft_digest"] = json!(blake3::hash(token.as_bytes()).to_string());
  247     // Compare the complete durable metadata. Neither output nor argv belongs here.
  248     let rows = repo.run(
  249         "/usr/bin/python3",
  250         &[
  251             "-IB",
  252             "-c",
  253             r#"import sqlite3, json
  254 db = sqlite3.connect("file:.vepo/vepo.db?mode=ro", uri=True)
  255 query = "SELECT delta_id, current_at_exit, metadata FROM virtual_diagnostics ORDER BY id"
  256 print(json.dumps([[d,c,json.loads(m)] for d,c,m in db.execute(query)]))"#,
  257         ],
  258         "",
  259         0,
  260     );
  261     let records: Vec<Value> = serde_json::from_slice(&rows.stdout).unwrap();
  262     assert_eq!(records.len(), 4);
  263     for (i, receipt) in journal.iter().enumerate() {
  264         let id = if i == 0 { &pass } else { &fail };
  265         assert_eq!(records[i], json!([id, 1, receipt]));
  266     }
  267     let after = repo.cli(&["draft", "read", "repair", "sibling.py"]);
  268     assert_eq!(after["heads"][0]["token"], token);
  269     assert_eq!(after["file"]["content"], "answer = 42\n");
  270     for (name, id) in [("pass", pass), ("fail", fail)] {
  271         assert_eq!(
  272             repo.cli(&["read", name, "sibling.py", "--json"])["delta_id"],
  273             id
  274         );
  275     }
  276     assert_eq!(fs::read(root.join(".git/index")).unwrap(), index);
  277     assert_eq!(
  278         fs::read_to_string(root.join("sibling.py")).unwrap(),
  279         "answer = 0\n"
  280     );
  281     assert_eq!(fs::read_to_string(root.join("protected")).unwrap(), "safe");
  282 }
~~~~

## discovery

`crates/vepo-cli/tests/e2e.rs`

~~~~
  215 
  216     let reqs = format!(
  217         "{}\n{}\n{}\n",
  218         r#"{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}"#,
  219         r#"{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}"#,
  220         r#"{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"vepo_delta_create","arguments":{"name":"mcp-d"}}}"#
  221     );
  222     let (rc, out, err) = run_cmd(p, vepo_bin(), &["mcp"], Some(&reqs));
  223     assert_eq!(rc, 0, "stderr: {err}");
  224     let lines: Vec<serde_json::Value> = out
  225         .lines()
  226         .map(|l| serde_json::from_str(l).unwrap())
  227         .collect();
  228     assert_eq!(lines.len(), 3);
  229     // Not in a Slot: `initialize` carries no Slot guidance (unchanged from before it existed).
  230     assert!(
  231         lines[0]["result"].get("instructions").is_none(),
  232         "{}",
  233         lines[0]
  234     );
  235     let tools = lines[1]["result"]["tools"].as_array().unwrap();
  236     assert_eq!(tools.len(), 30);
  237     for name in ["vepo_draft", "vepo_splice", "vepo_syntax"] {
  238         assert!(tools.iter().any(|tool| tool["name"] == name));
  239     }
  240     assert!(lines[2]["result"]["content"][0]["text"]
~~~~

## frozen

`scripts/virtual-pnpm/live.py`

~~~~
   90     def sdk(a, version):
   91         return dict(key="sdk", inputs=[a], installation=installation,
   92                     argv=["sh", "-c", SDK_BUILD, "worker", version])
   93 
   94     attempts = set()
   95 
   96     def verify(event, job, generation, stale=False, broken=False):
   97         assert event["event"] == ("failed" if broken else "finished"), event
   98         assert event["key"] == job["key"] and event["inputs"] == job["inputs"]
   99         assert event["generation"] == generation and event["stale"] is stale
  100         assert event["started_generation"] == (1 if job["key"] == "other" else generation)
  101         diag = event["diagnostic"]
  102         assert diag["delta_id"] == event["integrated"] and diag["base"] == base
  103         receipt = diag["receipt"]
  104         assert receipt["installation"] == diag["installation"] == job.get("installation")
  105         assert receipt["retired"] and receipt["attempt"] not in attempts
  106         attempts.add(receipt["attempt"])
  107         assert receipt["exit_code"] == diag["exec"]["exit_code"] == (1 if broken else 0)
  108         for oid in job["inputs"]:
  109             path, text = sources[oid]
  110             assert call(binary, "read", event["integrated"], path) == text
  111         out = diag["exec"]["stdout"]
  112         if job["key"] == "other":
  113             assert out.strip() == "independent"
  114         elif broken:
  115             assert "checked v2" in out and "consumer requires v1" in out
  116         else:
  117             version = "v1" if job["inputs"][0] == a1 else "v2"
  118             assert out.count("checked " + version) == (1 if job["key"] == "sdk" else 2)
  119 
  120     # Establish the compatible baseline via the finite MCP surface.
  121     initial = dict(build(a1, b1), argv=["sh", "-c", fixture["BUILD"], "worker", "v1", "free"])
  122     args = dict(snapshot=dict(generation=1, checks=[initial]))
  123     request = dict(jsonrpc="2.0", id=1, method="tools/call",
  124                    params=dict(name="vepo_live", arguments=args))
  125     raw = call(binary, "mcp", data=json.dumps(request) + "\n")
  126     print(raw, flush=True)
  127     body = json.loads(json.loads(raw)["result"]["content"][0]["text"])
  128     assert body["passed"] and body["events"][-1]["success"]
  129     verify(next(e for e in body["events"] if e["event"] == "finished"), initial, 1)
~~~~

~~~~
  163         try:
  164             signal.alarm(240)
  165             first = sdk(a1, "v1")
  166             send(1, held, first)
  167             verify(completion(), first, 1)
  168             old, independent = ready(".ready"), ready(".other")
  169             assert old != independent
  170             a2 = producer("v2")
  171             broken, second = build(a2, b1), sdk(a2, "v2")
  172             send(2, broken, second)
  173             results = {e["key"]: e for e in (completion(), completion())}
  174             verify(results["sdk"], second, 2)
  175             verify(results["client"], broken, 2, broken=True)
  176             repaired = build(a2, consumer("v2"))
  177             send(3, repaired)
  178             verify(completion(), repaired, 3)
  179             # A delayed successful completion cannot stand in for the repaired client.
  180             (old / ".release").touch()
  181             verify(completion(), held, 1, stale=True)
  182             (independent / ".release").touch()
  183             proc.stdin.close()
  184             verify(completion(), other, 3)
  185             summary = receive()
  186             assert summary["event"] == "summary" and summary["success"] and summary["generation"] == 3
  187             assert [e["generation"] for e in events if e["event"] == "accepted"] == [1, 2, 3]
  188             starts = [(e["generation"], e["key"]) for e in events if e["event"] == "started"]
  189             assert sorted(starts) == [(1, "client"), (1, "other"), (1, "sdk"),
  190                                       (2, "client"), (2, "sdk"), (3, "client")]
  191             assert [e["inputs"] for e in events if e["event"] == "superseded"] == [[a1, b1]]
  192             assert proc.wait(timeout=15) == 0 and not proc.stdout.read()
  193         finally:
  194             signal.alarm(0)
  195             if proc.poll() is None:
  196                 proc.send_signal(signal.SIGINT)
  197                 try:
  198                     proc.wait(timeout=15)
  199                 except subprocess.TimeoutExpired:
  200                     proc.kill()
  201 
  202     config = "pnpm-workspace.yaml"
  203     changed = save("changed", config, (root / config).read_text() + "overrides:\n  zod: 4.6.7\n")
  204     invalid = dict(key="wrong", inputs=[changed], installation=installation, argv=["echo", "UNEXPECTED"])
  205     raw = call(binary, "live", data=json.dumps(dict(generation=1, checks=[invalid])) + "\n", fail=True)
  206     print(raw, flush=True)
  207     failed = next(e for e in map(json.loads, raw.splitlines()) if e["event"] == "failed")
  208     assert failed["inputs"] == [changed] and not failed.get("diagnostic")
  209     assert "installation input changed" in failed["error"] and "UNEXPECTED" not in raw
  210     assert not list(registry.iterdir())
  211     for path in ("producer/dist", "node_modules", ".private", ".ready", ".other", ".release", "c.txt"):
  212         assert not (root / path).exists(), path
  213     call("git", "diff", "--exit-code", "HEAD")
  214     print("PASS live frozen pnpm with independent source task")
~~~~

## base-cli

`crates/vepo-cli/src/main.rs`

~~~~
 4030             remote_host,
 4031             remote_repo,
 4032             sudo,
 4033             net_isolate,
 4034             no_sandbox,
 4035             readonly,
 4036             env_file,
 4037             on_mount,
 4038             on_teardown,
 4039             no_capture,
 4040             keep_artifacts,
 4041             writable_deps,
 4042             pty,
 4043             manifest,
 4044             command,
 4045         } => {
 4046             if let Some(id) = installation {
 4047                 if backend != "auto" {
 4048                     bail!("--installation does not accept a different backend");
 4049                 }
 4050                 let store = VepoStore::open(&repo_root)?;
 4051                 let request = vepo_project::pnpm::Request {
 4052                     cancellation: None,
 4053                     target: &target,
 4054                     draft_token: draft_token.as_deref(),
 4055                     installation: &id,
 4056                     command: &command,
 4057                     capture: !no_capture,
 4058                     readonly,
 4059                 };
 4060                 let result = vepo_project::pnpm::run(&repo_root, &store, request)?;
 4061                 print!("{}", result.exec.stdout);
 4062                 eprint!("{}", result.exec.stderr);
 4063                 eprintln!(
 4064                     "[vepo] virtual diagnostic delta={} installation={} exit={}",
 4065                     result.delta_id, id, result.exec.exit_code
 4066                 );
 4067                 if result.exec.exit_code != 0 {
 4068                     return Err(CliExit::new(result.exec.exit_code, vepo_core::events::Outcome::CommandFailed).into());
 4069                 }
 4070                 return Ok(());
 4071             }
 4072             let code = run_in_slot(
~~~~

## base-linux

`crates/vepo-project/src/pnpm/linux.rs`

~~~~
  177         let cmd = &mut sandbox(&path, tools, false);
  178         cmd.args(command);
  179         let out = match cancellation {
  180             None => cmd.output()?,
  181             Some(flag) => cancellable_output(cmd, flag)?,
  182         };
~~~~

~~~~
  221         .stdout(Stdio::piped())
  222         .stderr(Stdio::piped())
  223         .spawn()?;
  224     fn read(mut pipe: impl Read) -> std::io::Result<Vec<u8>> {
  225         let mut bytes = vec![];
  226         pipe.read_to_end(&mut bytes)?;
  227         Ok(bytes)
  228     }
  229     thread::scope(|scope| {
  230         let stdout = child.stdout.take().unwrap();
  231         let stderr = child.stderr.take().unwrap();
  232         let out = scope.spawn(move || read(stdout));
  233         let err = scope.spawn(move || read(stderr));
  234         let status = loop {
  235             if let Some(status) = child.try_wait()? {
  236                 break status;
  237             }
~~~~

## base-selection

`crates/vepo-project/src/pnpm/mod.rs`

~~~~
   50     target: &str,
   51     token: Option<&str>,
   52 ) -> Result<Selected<'a>> {
   53     let (delta, draft, pins) = if let Some(token) = token {
   54         let (head, files) = store.draft_snapshot(target)?;
   55         ensure!(head.token == token, "stale draft token");
   56         let (base, pins) = store.retain_input(head.base.as_str())?;
   57         ensure!(base.id == head.base, "draft base changed");
   58         (base, files, pins)
   59     } else {
   60         lease_client::checkpoint_before_read(root, target).map_err(anyhow::Error::msg)?;
   61         lease_client::require_no_transition(root, target).map_err(anyhow::Error::msg)?;
   62         let (d, pins) = store.retain_input(target)?;
   63         (d, Buffers::new(), pins)
   64     };
   65     ensure!(
   66         !delta.has_conflicts(),
~~~~

~~~~
  179         bail!("unsupported configured backend, hooks, setup, services, environment or writable dependencies for frozen pnpm");
  180     }
  181     let selected = select(root, store, request.target, request.draft_token)?;
  182     let view = VirtualView::for_delta(root, &selected.delta, store.cas());
  183     let files = inputs::select(&view, &selected.draft)?;
  184     let tools = Tools::locate()?;
  185     let installed = installation::load(
  186         &store.vepo_dir().join("pnpm"),
  187         request.installation,
  188         &files,
  189         &tools,
  190     )?;
  191     let engine = VfsEngine::for_attempt(
  192         &view,
  193         &opts,
  194         selected.draft,
  195         installed.layer,
  196         installed.input_times,
  197     )?;
  198     let (exec, attempt, output_digest) = platform::execute(
  199         engine,
  200         &tools,
  201         request.command,
  202         &store.vepo_dir().join("pnpm-runs"),
  203         request.cancellation,
  204     )
  205     .context("virtual pnpm diagnostic")?;
~~~~

## base-mcp

`crates/vepo-mcp/src/lib.rs`

~~~~
   21     #[allow(dead_code)]
   22     jsonrpc: Option<String>,
   23     id: Option<Value>,
   24     method: String,
   25     #[serde(default)]
   26     params: Value,
   27 }
~~~~

~~~~
   39 pub fn serve_stdio(repo_root: &Path) -> io::Result<()> {
   40     vepo_project::slot_guidance::observe_process(
   41         vepo_project::slot_guidance::BypassSurface::Mcp,
   42         Some(repo_root),
   43         None,
   44     );
   45     let stdin = io::stdin();
   46     let stdout = std::sync::Arc::new(std::sync::Mutex::new(io::stdout()));
   47     let mut store = VepoStore::open(repo_root).ok();
   48     let cas = CasStore::open_readonly(repo_root.join(".vepo").join("objects"));
   49     let mut cached_view: Option<CachedView<'_>> = None;
   50     struct Pending {
   51         id: Value,
   52         cancelled: Arc<AtomicBool>,
   53         handle: std::thread::JoinHandle<()>,
   54     }
   55     let mut in_flight: Vec<Pending> = Vec::new();
   56 
   57     for line in stdin.lock().lines() {
   58         let line = line?;
   59         if line.trim().is_empty() {
   60             continue;
   61         }
   62         let req: JsonRpcReq = match serde_json::from_str(&line) {
~~~~

~~~~
 1336         "vepo_run" => {
 1337             let dref = resolve_writable_delta(repo_root, args)?;
 1338             let store = ensure_writable_store(repo_root, store)?;
 1339             let cmd_arr = args["command"].as_array().ok_or("missing `command`")?;
 1340             let cmd: Vec<String> = cmd_arr
 1341                 .iter()
 1342                 .map(|v| {
 1343                     v.as_str()
 1344                         .map(str::to_string)
~~~~

~~~~
 2141         "tools/list" => JsonRpcResp {
 2142             jsonrpc: "2.0",
 2143             id,
 2144             result: Some(json!({ "tools": tool_definitions() })),
 2145             error: None,
 2146         },
~~~~

