use super::*;

use std::collections::BTreeSet;
use std::path::PathBuf;

struct HeldObject {
    object: String,
    path: PathBuf,
    kind: &'static str,
}

struct Schedule<'a> {
    nodes: &'a [[u8; 3]],
    fixed: &'a [u8],
    losses: &'a [u8],
    expected_adaptive: &'a [(usize, u32)],
}

// Generated from the two finite fixtures in exact_fixture.py.
const ONE: Schedule<'_> = Schedule {
    nodes: &[
        [1, 1, 5],
        [2, 2, 4],
        [4, 255, 3],
        [0, 1, 0],
        [0, 2, 0],
        [6, 6, 7],
        [0, 3, 0],
        [0, 0, 0],
    ],
    fixed: &[1, 2, 4],
    losses: &[0, 3, 5, 6],
    expected_adaptive: &[(2, 3), (3, 3), (2, 2), (2, 3)],
};
const TWO: Schedule<'_> = Schedule {
    nodes: &[
        [1, 1, 6],
        [2, 2, 4],
        [60, 255, 3],
        [0, 1, 0],
        [56, 255, 5],
        [0, 2, 0],
        [8, 7, 12],
        [16, 8, 10],
        [38, 255, 9],
        [0, 4, 0],
        [6, 255, 11],
        [0, 5, 0],
        [6, 13, 15],
        [48, 255, 14],
        [0, 3, 0],
        [48, 16, 17],
        [0, 6, 0],
        [0, 0, 0],
    ],
    fixed: &[9, 18, 36, 7, 56],
    losses: &[0, 3, 5, 6, 24, 40, 48],
    expected_adaptive: &[(4, 6), (3, 6), (3, 5), (4, 6), (4, 6), (4, 5), (4, 6)],
};

fn require_clean(result: Outcome, target: &str) -> Vec<Diagnostic> {
    let Outcome::Clean(checked) = result else {
        panic!("expected clean: {result:?}");
    };
    assert_eq!(checked.delta_id, target);
    assert!(checked.draft.is_none());
    checked.files
}

#[test]
fn native_subtree_blob_overlay_groups_match_finite_schedules() {
    let repo = tempfile::tempdir().unwrap();
    let hold = tempfile::tempdir().unwrap();
    let root = repo.path();
    git(root, &["init", "-qb", "main"]);
    let mut paths = Vec::new();
    let mut expected_sources = Vec::new();
    for group in 0..2 {
        let inner = format!("g{group}/a");
        fs::create_dir_all(root.join(&inner)).unwrap();
        let shared = format!("package p\nvar Shared = {group}\n");
        let independent = format!("package p\nvar Independent = {group}\n");
        let overlay = format!("package p\nvar Overlay = {group}\n");
        let members = [
            format!("{inner}/a.go"),
            format!("{inner}/b.go"),
            format!("g{group}/c.go"),
        ];
        for (name, data) in members.iter().zip([&shared, &independent, &shared]) {
            fs::write(root.join(name), data).unwrap();
        }
        paths.extend(members);
        expected_sources.extend([shared, overlay.clone(), overlay]);
    }
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let store = VepoStore::init(root).unwrap();
    let loose = |object: &str| {
        root.join(".git/objects")
            .join(&object[..2])
            .join(&object[2..])
    };
    let mut providers = Vec::new();
    let mut edits = Vec::new();
    for group in 0..2 {
        let first = group * 3;
        let subtree = git(root, &["rev-parse", &format!("HEAD:g{group}/a")]);
        assert_eq!(git(root, &["cat-file", "-t", &subtree]), "tree");
        let blob = git(root, &["rev-parse", &format!("HEAD:{}", paths[first])]);
        assert_eq!(git(root, &["cat-file", "-t", &blob]), "blob");
        assert_eq!(
            blob,
            git(root, &["rev-parse", &format!("HEAD:{}", paths[first + 2])])
        );
        assert_ne!(
            blob,
            git(root, &["rev-parse", &format!("HEAD:{}", paths[first + 1])])
        );
        let overlay = store
            .put_blob(expected_sources[first + 1].as_bytes())
            .unwrap();
        for ordinal in [first + 1, first + 2] {
            edits.push(DeltaOp {
                path: paths[ordinal].clone(),
                key: "file:*".into(),
                tier: OpTier::Blob,
                op: OpKind::PutBlob {
                    blob: overlay.clone(),
                    executable: ordinal % 3 == 2,
                    base_hash: None,
                },
            });
        }
        providers.push(HeldObject {
            path: loose(&subtree),
            object: subtree,
            kind: "Git",
        });
        providers.push(HeldObject {
            path: loose(&blob),
            object: blob,
            kind: "Git",
        });
        providers.push(HeldObject {
            path: store
                .cas()
                .root()
                .join(&overlay.0[..2])
                .join(&overlay.0[2..]),
            object: overlay.0,
            kind: "CAS",
        });
    }
    assert_eq!(
        providers
            .iter()
            .map(|provider| &provider.path)
            .collect::<BTreeSet<_>>()
            .len(),
        6
    );
    assert!(providers.iter().all(|provider| provider.path.is_file()));
    let target = store
        .create_root_delta(
            "groups",
            base.clone(),
            edits,
            Provenance::new("groups", "native"),
            false,
        )
        .unwrap()
        .id
        .0;
    let control = store
        .create_root_delta(
            "groups-no-overlay",
            base,
            vec![],
            Provenance::new("groups", "no-overlay"),
            false,
        )
        .unwrap()
        .id
        .0;
    assert_ne!(target, control);
    let request = |id: &str, mask: u8| Request {
        deltas: vec![id.to_string()],
        drafts: vec![],
        paths: paths
            .iter()
            .enumerate()
            .filter(|(ordinal, _)| mask & (1 << ordinal) != 0)
            .map(|(_, path)| path.clone())
            .collect(),
    };
    let ordinary = |session: &mut Session, mask| {
        let (report, _) = session.run(root, request(&target, mask)).unwrap();
        report
    };
    let one_result = |mut report: Report| {
        assert_eq!(report.results.len(), 1);
        report.results.pop().unwrap()
    };
    let baseline = require_clean(one_result(ordinary(&mut Session::default(), 63)), &target);
    assert_eq!(baseline.len(), paths.len());
    for (ordinal, file) in baseline.iter().enumerate() {
        assert_eq!(file.path, paths[ordinal]);
        assert_eq!(
            file.digest,
            HashId::from_bytes(expected_sources[ordinal].as_bytes()).0
        );
        assert_eq!(file.executable, ordinal % 3 == 2);
    }
    let expected: Vec<_> = baseline
        .iter()
        .map(|file| serde_json::to_value(file).unwrap())
        .collect();
    let control_run = |mask| {
        one_result(
            Session::default()
                .run(root, request(&control, mask))
                .unwrap()
                .0,
        )
    };
    let control_baseline: Vec<_> = require_clean(control_run(63), &control)
        .iter()
        .map(|file| serde_json::to_value(file).unwrap())
        .collect();
    assert_eq!(control_baseline.len(), paths.len());
    let mut carry = Session::default();
    let mut all_tree_errors = BTreeSet::new();
    for (world, &model_losses) in TWO.losses.iter().enumerate() {
        let tree_group = match world {
            1 => Some(0),
            4 => Some(1),
            _ => None,
        };
        let losses = if tree_group.is_some() {
            63
        } else {
            model_losses
        };
        let provider = world.checked_sub(1).map(|index| &providers[index]);
        let held = hold.path().join("object");
        if let Some(provider) = provider {
            fs::rename(&provider.path, &held).unwrap();
            assert!(!provider.path.exists());
        }
        let mut singleton_live = 0u8;
        for (ordinal, retained) in expected.iter().enumerate() {
            let mask = 1 << ordinal;
            let reference = ordinary(&mut Session::default(), mask);
            let (actual, trace, carried) =
                carry.run_go_receipts(root, request(&target, mask)).unwrap();
            assert_eq!(
                serde_json::to_vec(&actual).unwrap(),
                serde_json::to_vec(&reference).unwrap()
            );
            let result = one_result(actual);
            if losses & mask == 0 {
                let files = require_clean(result, &target);
                assert_eq!(files.len(), 1);
                assert_eq!(&serde_json::to_value(&files[0]).unwrap(), retained);
                assert_eq!(carried.carried, usize::from(ordinal % 3 != 0));
                singleton_live |= mask;
            } else {
                let Outcome::Unavailable {
                    delta_id,
                    draft,
                    error,
                } = result
                else {
                    panic!("world={world} path={ordinal}: {result:?}");
                };
                let object = provider.unwrap();
                assert_eq!(delta_id.as_deref(), Some(target.as_str()));
                assert!(draft.is_none());
                if let Some(group) = tree_group {
                    let directory = format!("g{group}/a/");
                    assert!(
                        error.contains(&format!("cannot read Git tree at {directory:?}")),
                        "{error}"
                    );
                    all_tree_errors.insert(error.clone());
                } else {
                    assert!(error.contains(&object.object), "{error}");
                }
                if object.kind == "CAS" {
                    assert!(error.contains("CAS error: blob not found"), "{error}");
                }
                assert_eq!(trace.calls, 0);
                assert_eq!(carried.carried, 0);
                eprintln!(
                    "group-provider world={world} path={} kind={} id={} error={error}",
                    paths[ordinal], object.kind, object.object
                );
            }
        }
        assert_eq!(singleton_live, 63 ^ losses);
        let control_losses = if matches!(world, 3 | 6) {
            0
        } else {
            model_losses
        };
        let mut control_live = 0;
        for (ordinal, retained) in control_baseline.iter().enumerate() {
            let mask = 1 << ordinal;
            let result = control_run(mask);
            if control_losses & mask == 0 {
                let files = require_clean(result, &control);
                assert_eq!(files.len(), 1);
                assert_eq!(&serde_json::to_value(&files[0]).unwrap(), retained);
                control_live |= mask;
            } else {
                let Outcome::Unavailable {
                    delta_id,
                    draft,
                    error,
                } = result
                else {
                    panic!("no-overlay world={world} path={ordinal}: {result:?}");
                };
                assert_eq!(delta_id.as_deref(), Some(control.as_str()));
                assert!(draft.is_none());
                assert!(error.contains(&provider.unwrap().object), "{error}");
            }
        }
        assert_eq!(control_live, 63 ^ control_losses);
        eprintln!("group-singleton world={world} overlay_live={singleton_live} no_overlay_live={control_live}");
        if let Some(group) = tree_group {
            let mut bundle = Session::default();
            let directory = format!("g{group}/a/");
            let message = format!("cannot read Git tree at {directory:?}");
            for mask in 1..=63 {
                let result = one_result(ordinary(&mut bundle, mask));
                let Outcome::Unavailable {
                    delta_id,
                    draft,
                    error,
                } = result
                else {
                    panic!("tree world={world} mask={mask}: {result:?}");
                };
                assert_eq!(delta_id.as_deref(), Some(target.as_str()));
                assert!(draft.is_none());
                assert!(error.contains(&message), "{error}");
            }
            eprintln!("group-tree-bundles world={world} unavailable=63 directory={directory}");
        }
        for (groups, schedule) in [(1, &ONE), (2, &TWO)] {
            if tree_group.is_some() || world >= schedule.losses.len() {
                continue;
            }
            let all = if groups == 1 { 7 } else { 63 };
            let live = singleton_live & all;
            let mut run = Session::default();
            let mut query = |mask: u8| -> bool {
                let outcome = one_result(ordinary(&mut run, mask));
                match outcome {
                    Outcome::Unavailable {
                        delta_id, draft, ..
                    } => {
                        assert_eq!(delta_id.as_deref(), Some(target.as_str()));
                        assert!(draft.is_none());
                        assert_ne!(mask & !live, 0);
                        false
                    }
                    full => {
                        let receipts = require_clean(full, &target);
                        let ordered: Vec<_> = expected
                            .iter()
                            .enumerate()
                            .filter(|(i, _)| mask & (1 << i) != 0)
                            .map(|(_, entry)| entry.clone())
                            .collect();
                        let got: Vec<_> = receipts
                            .iter()
                            .map(|file| serde_json::to_value(file).unwrap())
                            .collect();
                        assert_eq!(got, ordered);
                        assert_eq!(mask & !live, 0);
                        true
                    }
                }
            };
            let mut node = 0;
            let mut calls = 0;
            let mut volume = 0;
            let mut acquired = 0;
            while schedule.nodes[node][0] != 0 {
                let [mask, erase, accept] = schedule.nodes[node];
                calls += 1;
                volume += mask.count_ones();
                node = usize::from(if query(mask) {
                    acquired |= mask;
                    accept
                } else {
                    erase
                });
            }
            assert_eq!(usize::from(schedule.nodes[node][1]), world);
            assert_eq!(acquired, live);
            assert_eq!((calls, volume), schedule.expected_adaptive[world]);
            let mut fixed_acquired = 0;
            let statuses: Vec<_> = schedule
                .fixed
                .iter()
                .map(|&mask| {
                    let success = query(mask);
                    if success {
                        fixed_acquired |= mask;
                    }
                    success
                })
                .collect();
            let compatible: Vec<_> = schedule
                .losses
                .iter()
                .enumerate()
                .filter(|(_, lost)| {
                    schedule
                        .fixed
                        .iter()
                        .zip(&statuses)
                        .all(|(q, ok)| (q & *lost == 0) == *ok)
                })
                .map(|(w, _)| w)
                .collect();
            assert_eq!(compatible, [world]);
            assert_eq!(fixed_acquired, live);
            let fixed_volume: u32 = schedule.fixed.iter().map(|q| q.count_ones()).sum();
            eprintln!("group-schedule groups={groups} world={world} adaptive_calls={calls} adaptive_paths={volume} fixed_calls={} fixed_paths={fixed_volume} live={live}",
                      schedule.fixed.len());
        }
        if let Some(provider) = provider {
            fs::rename(&held, &provider.path).unwrap();
            assert!(provider.path.is_file());
            let clean = require_clean(one_result(ordinary(&mut Session::default(), 63)), &target);
            assert_eq!(
                clean
                    .iter()
                    .map(|file| serde_json::to_value(file).unwrap())
                    .collect::<Vec<_>>(),
                expected
            );
            let clean = require_clean(control_run(63), &control);
            assert_eq!(
                clean
                    .iter()
                    .map(|file| serde_json::to_value(file).unwrap())
                    .collect::<Vec<_>>(),
                control_baseline
            );
        }
    }
    assert_eq!(all_tree_errors.len(), 2);
}
