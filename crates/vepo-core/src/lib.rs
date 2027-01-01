pub mod algebra;
pub mod build;
pub mod cas;
pub mod config;
pub mod events;
pub mod interface;
pub mod status_summary;
pub mod store;
pub mod trace;
pub mod types;

pub use algebra::{
    compose_deltas, compose_deltas_with_lca, diff3_merge_nway, resolve_conflict,
    resolve_conflict_side,
};
pub use build::{build_info, set_build_info, BuildInfo};
pub use cas::{CasError, CasStore};
pub use config::{
    CacheConfig, ConfigFileError, HooksConfig, IndexPrewarmPolicy, RemoteConfig, ServiceConfig,
    VepoConfig, VerificationPolicy, WorkspaceConfig,
};
pub use interface::{
    check_ref_df_collision, looks_like_delta_id, validate_ref_name, Advisories, AssumptionKind,
    AssumptionProvenance, AssumptionRecord, CompareCandidate, CompareCell, CompareResult,
    Completeness, ConflictStrategy, CounterfactualCheck, CounterfactualMatrix, CounterfactualSplit,
    CounterfactualVerdict, DeltaListItem, DiskAccounting, ErrorBody, ErrorCode, ErrorEnvelope,
    EvidenceLevel, ExecutionMeta, ExecutionPhasesMs, ExitCode, GrepMatchItem, GrepResult,
    InconclusiveReason, JobHandle, JobState, ObservedView, OverlapAdvisory, QueueAccepted,
    QueueRejected, QueueResult, ReplayOutcome, RunResult, StaleAssumptionAdvisory, StandardVerdict,
    StatusResult, SwitchResult, VerdictRecord, VerificationStatus, WorkerTier, WorkspaceClass,
    WorkspaceInfo, WorkspaceState, SCHEMA_VERSION,
};
pub use interface::{DELTA_ID_LEN, MIN_DELTA_ID_PREFIX_LEN};
pub use store::{DeltaSummary, GcGuard, OpLogEntry, RefSummary, StoreError, VepoStore};
pub use types::{
    is_slot_marker_path, validate_rel_path, BaseRef, BlobId, ComposeResult, Conflict, ConflictSide,
    Delta, DeltaId, DeltaOp, HashId, MaterializedFile, OpKind, OpTier, PathError, Provenance,
    SLOT_MARKER_FILES,
};

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    fn sample_base() -> BaseRef {
        BaseRef {
            repo_root: "/tmp/repo".into(),
            git_oid: "deadbeef".into(),
        }
    }

    #[test]
    fn cas_put_get_deduplicates() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();
        let data = b"hello vepo content-addressed world!";
        let id1 = cas.put(data).unwrap();
        let id2 = cas.put(data).unwrap();
        assert_eq!(id1, id2);
        assert_eq!(cas.get(&id1).unwrap(), data);
    }

    #[test]
    fn compose_commutes_disjoint_tier1_ops_and_detects_true_conflicts() {
        let base = sample_base();
        let d_a = Delta::new(
            vec![],
            base.clone(),
            vec![
                DeltaOp {
                    path: "src/lib.ts".into(),
                    tier: OpTier::Structural,
                    key: "import:./a.js:alpha".into(),
                    op: OpKind::AddImport {
                        module: "./a.js".into(),
                        symbol: Some("alpha".into()),
                        text: r#"import { alpha } from "./a.js";"#.into(),
                        after_import: None,
                    },
                },
                DeltaOp {
                    path: "src/lib.ts".into(),
                    tier: OpTier::Structural,
                    key: "decl:mergeBounds#body".into(),
                    op: OpKind::ReplaceDecl {
                        symbol: "mergeBounds".into(),
                        base_hash: "111".into(),
                        text: "export function mergeBounds() { return 1; }".into(),
                        base_text: None,
                    },
                },
            ],
            vec![],
            Provenance::new("agent-a", "add alpha & update mergeBounds"),
        );

        let d_b = Delta::new(
            vec![],
            base.clone(),
            vec![
                DeltaOp {
                    path: "src/lib.ts".into(),
                    tier: OpTier::Structural,
                    key: "import:./b.js:beta".into(),
                    op: OpKind::AddImport {
                        module: "./b.js".into(),
                        symbol: Some("beta".into()),
                        text: r#"import { beta } from "./b.js";"#.into(),
                        after_import: None,
                    },
                },
                DeltaOp {
                    path: "src/lib.ts".into(),
                    tier: OpTier::Structural,
                    key: "decl:mergeBounds#doc".into(),
                    op: OpKind::ReplaceDoc {
                        symbol: "mergeBounds".into(),
                        base_hash: None,
                        text: "/** Merges two bounds. */".into(),
                    },
                },
            ],
            vec![],
            Provenance::new("agent-b", "add beta & doc mergeBounds"),
        );

        // Clean commutative compose (even #doc vs #body on the SAME symbol!)
        let res = compose_deltas(&[&d_a, &d_b]);
        assert!(
            res.is_clean(),
            "expected 0 conflicts, got {:?}",
            res.conflicts
        );
        assert_eq!(res.ops.len(), 4);

        // Now add a competing body edit on mergeBounds
        let d_c = Delta::new(
            vec![],
            base,
            vec![DeltaOp {
                path: "src/lib.ts".into(),
                tier: OpTier::Structural,
                key: "decl:mergeBounds#body".into(),
                op: OpKind::ReplaceDecl {
                    symbol: "mergeBounds".into(),
                    base_hash: "111".into(),
                    text: "export function mergeBounds() { return 2; }".into(),
                    base_text: None,
                },
            }],
            vec![],
            Provenance::new("agent-c", "conflicting mergeBounds edit"),
        );

        let res2 = compose_deltas(&[&d_a, &d_b, &d_c]);
        assert!(!res2.is_clean());
        assert_eq!(res2.conflicts.len(), 1);
        assert_eq!(res2.conflicts[0].key, "decl:mergeBounds#body");
        assert_eq!(res2.conflicts[0].sides.len(), 2);
    }

    #[test]
    fn store_dag_fork_rewind_unrecord_and_compose() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let base = sample_base();

        let d1 = store
            .create_delta(
                Some("agent-a"),
                vec![],
                base.clone(),
                vec![DeltaOp {
                    path: "a.ts".into(),
                    tier: OpTier::Structural,
                    key: "decl:foo#body".into(),
                    op: OpKind::AddDecl {
                        symbol: "foo".into(),
                        text: "export function foo() {}".into(),
                        after_symbol: None,
                    },
                }],
                Provenance::new("agent-a", "turn 1"),
            )
            .unwrap();

        let _d2 = store
            .create_delta(
                Some("agent-a"),
                vec![d1.id.clone()],
                base.clone(),
                vec![
                    d1.ops[0].clone(),
                    DeltaOp {
                        path: "a.ts".into(),
                        tier: OpTier::Structural,
                        key: "decl:bar#body".into(),
                        op: OpKind::AddDecl {
                            symbol: "bar".into(),
                            text: "export function bar() {}".into(),
                            after_symbol: None,
                        },
                    },
                ],
                Provenance::new("agent-a", "turn 2"),
            )
            .unwrap();

        // O(1) fork
        store.fork("agent-a", "agent-a-exp").unwrap();
        assert_eq!(
            store.resolve("agent-a").unwrap().id,
            store.resolve("agent-a-exp").unwrap().id
        );

        // Unrecord `bar` from fork
        let unrec = store
            .unrecord_op("agent-a-exp", "a.ts", "decl:bar#body", Some("agent-a-exp"))
            .unwrap();
        assert_eq!(unrec.ops.len(), 1);

        // Rewind agent-a 1 step back to d1
        let rewound = store.rewind("agent-a", 1).unwrap();
        assert_eq!(rewound.id, d1.id);
    }

    /// Checks the results of a 256-hop LCA and a 6,000-hunk compose. The timings are printed for
    /// the record and are not asserted: this is a correctness test at scale, not a performance
    /// gate (wall-clock bounds live in `scripts/perf_gate.py`, against a release build).
    #[test]
    fn phase1_lca_256_deep_and_6000_hunk_compose_are_correct() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();

        // Build a 128-deep shared stem, then fork two 128-deep sibling branches (256 hops apart)
        let mut cur = store
            .create_delta(
                Some("stem"),
                vec![],
                sample_base(),
                vec![],
                Provenance::new("bench", "root"),
            )
            .unwrap();
        for i in 0..128 {
            cur = store
                .create_delta(
                    None,
                    vec![cur.id.clone()],
                    sample_base(),
                    vec![],
                    Provenance::new("bench", format!("stem-{i}")),
                )
                .unwrap();
        }
        let lca_expected = cur.id.clone();

        let mut a = cur.clone();
        let mut b = cur.clone();
        for i in 0..128 {
            a = store
                .create_delta(
                    None,
                    vec![a.id.clone()],
                    sample_base(),
                    vec![],
                    Provenance::new("a", format!("a-{i}")),
                )
                .unwrap();
            b = store
                .create_delta(
                    None,
                    vec![b.id.clone()],
                    sample_base(),
                    vec![],
                    Provenance::new("b", format!("b-{i}")),
                )
                .unwrap();
        }

        let t_lca = std::time::Instant::now();
        let found = store.find_lca_id(&[a.id.clone(), b.id.clone()]).unwrap();
        let lca_us = t_lca.elapsed().as_micros();
        assert_eq!(found, Some(lca_expected));

        // 6,000-hunk disjoint Markdown compose (3,000 per sibling)
        let mk_hunks = |offset: usize| -> Vec<DeltaOp> {
            (0..3000)
                .map(|i| {
                    let line = i * 4 + offset;
                    DeltaOp {
                        path: "README.md".into(),
                        tier: OpTier::Anchored,
                        key: format!("hunk:{}..{}", line, line + 1),
                        op: OpKind::ReplaceAnchor {
                            anchor_before: String::new(),
                            target: "old\n".into(),
                            anchor_after: String::new(),
                            replacement: format!("new-{line}\n"),
                        },
                    }
                })
                .collect()
        };
        let da = Delta::new(
            vec![],
            sample_base(),
            mk_hunks(0),
            vec![],
            Provenance::new("a", "3000 hunks"),
        );
        let db = Delta::new(
            vec![],
            sample_base(),
            mk_hunks(2),
            vec![],
            Provenance::new("b", "3000 hunks"),
        );
        let t_cmp = std::time::Instant::now();
        let res = compose_deltas_with_lca(&[&da, &db], None);
        let cmp_ms = t_cmp.elapsed().as_millis();
        assert!(res.conflicts.is_empty());
        assert_eq!(res.ops.len(), 6000);

        // Measure 50 set_ref/op_log writes
        let t_ref = std::time::Instant::now();
        for _ in 0..50 {
            store.set_ref("stem", &a.id).unwrap();
        }
        let per_ref_us = t_ref.elapsed().as_micros() / 50;

        eprintln!(
            "[phase1 perf] 256-hop LCA={}us, 6000-hunk compose={}ms, set_ref+oplog={}us/op",
            lca_us, cmp_ms, per_ref_us
        );
    }

    #[test]
    fn phase5_256_edit_incremental_checkpoint_storage_and_rewind_gate() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let mut cur = store
            .create_delta(
                Some("deep"),
                vec![],
                sample_base(),
                vec![],
                Provenance::new("bench", "root"),
            )
            .unwrap();
        let root_id = cur.id.clone();
        let mut ops = Vec::new();
        for i in 0..256 {
            ops.push(DeltaOp {
                path: format!("src/mod_{i:03}.ts"),
                tier: OpTier::Structural,
                key: format!("decl:fn_{i}#body"),
                op: OpKind::AddDecl {
                    symbol: format!("fn_{i}"),
                    text: format!(
                        "export function fn_{i}(x: number): number {{ return x + {i}; }}"
                    ),
                    after_symbol: None,
                },
            });
            cur = store
                .create_delta(
                    Some("deep"),
                    vec![cur.id.clone()],
                    sample_base(),
                    ops.clone(),
                    Provenance::new("bench", format!("edit {i}")),
                )
                .unwrap();
        }
        let loaded_tip = store.resolve("deep").unwrap();
        assert_eq!(loaded_tip.ops.len(), 256);

        let db_bytes = std::fs::metadata(dir.path().join(".vepo/vepo.db"))
            .unwrap()
            .len();
        assert!(
            db_bytes < 1024 * 1024,
            "256-edit SQLite DB exceeded 1 MiB O(N) gate: {db_bytes} bytes"
        );

        let t_rew = std::time::Instant::now();
        let rewound = store.rewind("deep", 256).unwrap();
        let rew_ms = t_rew.elapsed().as_millis();
        assert_eq!(rewound.id, root_id);
        eprintln!(
            "[phase5 perf] 256-edit DB={} KiB (<1024 KiB gate), rewind 256={}ms",
            db_bytes / 1024,
            rew_ms
        );
    }

    #[test]
    fn p1_1_must_conflict_adjacent_hunks_container_member_rust_use_and_associativity() {
        let base = BaseRef {
            repo_root: "/tmp/p1".into(),
            git_oid: "0".repeat(40),
        };
        let mk = |ops: Vec<DeltaOp>, name: &str| {
            Delta::new(
                vec![],
                base.clone(),
                ops,
                vec![],
                Provenance::new(name, name),
            )
        };

        // 1. [20-N11] Adjacent-line Tier-2 hunks MUST conflict
        let ha = mk(
            vec![DeltaOp {
                path: "a.py".into(),
                tier: OpTier::Anchored,
                key: "hunk:1..2".into(),
                op: OpKind::ReplaceAnchor {
                    anchor_before: "".into(),
                    target: "if ready:\n".into(),
                    replacement: "if ready and safe:\n".into(),
                    anchor_after: "    launch()\n".into(),
                },
            }],
            "a",
        );
        let hb = mk(
            vec![DeltaOp {
                path: "a.py".into(),
                tier: OpTier::Anchored,
                key: "hunk:2..3".into(),
                op: OpKind::ReplaceAnchor {
                    anchor_before: "if ready:\n".into(),
                    target: "    launch()\n".into(),
                    replacement: "    abort()\n".into(),
                    anchor_after: "".into(),
                },
            }],
            "b",
        );
        assert!(!compose_deltas(&[&ha, &hb]).is_clean());

        // 2. [20-N12] Container `ReplaceDecl C` vs member `AddDecl C::b` MUST conflict
        let ca = mk(
            vec![DeltaOp {
                path: "c.ts".into(),
                tier: OpTier::Structural,
                key: "decl:C#body".into(),
                op: OpKind::ReplaceDecl {
                    symbol: "C".into(),
                    base_hash: "111".into(),
                    text: "export class C extends Base {}".into(),
                    base_text: None,
                },
            }],
            "ca",
        );
        let cb = mk(
            vec![DeltaOp {
                path: "c.ts".into(),
                tier: OpTier::Structural,
                key: "decl:C::b#body".into(),
                op: OpKind::AddDecl {
                    symbol: "C::b".into(),
                    text: "b() {}".into(),
                    after_symbol: None,
                },
            }],
            "cb",
        );
        assert!(!compose_deltas(&[&ca, &cb]).is_clean());

        // 3. [20-N5] Duplicate Rust `use` leaf identifier MUST conflict
        let ra = mk(
            vec![DeltaOp {
                path: "lib.rs".into(),
                tier: OpTier::Structural,
                key: "import:rust_h1".into(),
                op: OpKind::AddImport {
                    module: "rust_h1".into(),
                    symbol: None,
                    text: "use std::collections::HashMap;".into(),
                    after_import: None,
                },
            }],
            "ra",
        );
        let rb = mk(
            vec![DeltaOp {
                path: "lib.rs".into(),
                tier: OpTier::Structural,
                key: "import:rust_h2".into(),
                op: OpKind::AddImport {
                    module: "rust_h2".into(),
                    symbol: None,
                    text: "use std::collections::{HashMap, HashSet};".into(),
                    after_import: None,
                },
            }],
            "rb",
        );
        assert!(!compose_deltas(&[&ra, &rb]).is_clean());

        // 4. [20-N13] Canonical conflict IDs (`compose(a,b) == compose(b,a)`) AND associativity (`(a⊕b)⊕d == a⊕b⊕d`)
        let mk_rep = |txt: &str, who: &str| {
            mk(
                vec![DeltaOp {
                    path: "f.ts".into(),
                    tier: OpTier::Structural,
                    key: "decl:f#body".into(),
                    op: OpKind::ReplaceDecl {
                        symbol: "f".into(),
                        base_hash: "aaa".into(),
                        text: txt.into(),
                        base_text: None,
                    },
                }],
                who,
            )
        };
        let d1 = mk_rep("fn f() { 1 }", "d1");
        let d2 = mk_rep("fn f() { 2 }", "d2");
        let d3 = mk_rep("fn f() { 3 }", "d3");
        let ab = compose_deltas(&[&d1, &d2]);
        let ba = compose_deltas(&[&d2, &d1]);
        assert_eq!(ab.conflicts[0].id, ba.conflicts[0].id);
        let ab_delta = Delta::new(
            vec![d1.id.clone(), d2.id.clone()],
            base.clone(),
            ab.ops,
            ab.conflicts,
            Provenance::new("ab", "ab"),
        );
        let nested = compose_deltas(&[&ab_delta, &d3]);
        let flat = compose_deltas(&[&d1, &d2, &d3]);
        assert_eq!(nested.ops.len(), 0);
        assert_eq!(nested.conflicts.len(), 1);
        assert_eq!(nested.conflicts[0].sides.len(), 3);
        assert_eq!(nested.conflicts[0].id, flat.conflicts[0].id);
    }

    #[test]
    fn p1_3_cas_is_thread_safe_and_verifies_hash() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();
        let handles: Vec<_> = (0..8)
            .map(|t| {
                let c = cas.clone();
                std::thread::spawn(move || {
                    for i in 0..50 {
                        let payload = format!("shared-blob-{i}-{}", t % 2);
                        let id = c.put(payload.as_bytes()).unwrap();
                        assert_eq!(c.get(&id).unwrap(), payload.as_bytes());
                    }
                })
            })
            .collect();
        for h in handles {
            h.join().unwrap();
        }
    }

    #[test]
    fn slot_marker_ops_are_dropped_on_create_and_hidden_on_read() {
        let marker = |path: &str| DeltaOp {
            path: path.into(),
            tier: OpTier::Blob,
            key: "file:*".into(),
            op: OpKind::DeleteFile,
        };
        assert!(is_slot_marker_path(".vepo-slot-intent-added"));
        assert!(is_slot_marker_path(".vepo-skeleton-ready"));
        assert!(!is_slot_marker_path("src/.vepo-slot-intent-added"));
        assert!(!is_slot_marker_path(".vepo-slotted.txt"));
        assert!(!is_slot_marker_path(".vepo-slot-notes"));

        let made = Delta::new(
            vec![],
            sample_base(),
            vec![
                marker(".vepo-slot-intent-added"),
                marker(".vepo-slot-notes"),
                marker("a.txt"),
            ],
            vec![],
            Provenance::new("t", "new"),
        );
        assert_eq!(made.ops, vec![marker(".vepo-slot-notes"), marker("a.txt")]);

        // A Delta stored before markers were filtered keeps its row and id; readers never
        // see the marker op.
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let ops = vec![marker(".vepo-slot-intent-added"), marker("a.txt")];
        let prov = Provenance::new("t", "old capture");
        let id = Delta::compute_id(&[], &sample_base(), &ops, &[], &prov);
        let old = Delta {
            id: id.clone(),
            parents: vec![],
            base: sample_base(),
            ops,
            conflicts: vec![],
            provenance: prov,
        };
        store.put_delta_and_set_ref(&old, "old").unwrap();
        let read = store.get_delta(&id).unwrap();
        assert_eq!(read.id, id);
        assert_eq!(read.ops, vec![marker("a.txt")]);
        assert_eq!(store.resolve("old").unwrap().ops, vec![marker("a.txt")]);
    }
}
