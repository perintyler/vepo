pub mod algebra;
pub mod cas;
pub mod config;
pub mod store;
pub mod types;

pub use algebra::{compose_deltas, resolve_conflict};
pub use cas::{CasError, CasStore};
pub use config::{HooksConfig, RemoteConfig, ServiceConfig, VepoConfig};
pub use store::{StoreError, VepoStore};
pub use types::{
    validate_rel_path, BaseRef, BlobId, ComposeResult, Conflict, ConflictSide, Delta, DeltaId,
    DeltaOp, HashId, MaterializedFile, OpKind, OpTier, PathError, Provenance,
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
}
