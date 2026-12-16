use super::*;

fn file(bytes: &[u8], executable: bool) -> Entry {
    Entry::File {
        content: blake3::hash(bytes),
        executable,
    }
}

fn link(bytes: &[u8]) -> Entry {
    Entry::Symlink {
        target: blake3::hash(bytes),
    }
}

fn state(previous: Entry, target: Entry, working: Entry) -> PathState {
    PathState {
        previous: Some(previous),
        target: Some(target),
        working: Some(working),
        ownership: Ownership::Managed,
        index: Index::Clean,
    }
}

fn exact(name: &str) -> Option<String> {
    Some(name.to_owned())
}

#[test]
fn all_managed_transitions_preserve_local_edits_or_reach_target() {
    // Same bytes, different type and mode. Also distinguish different raw
    // symlink targets which would collapse under lossy UTF-8 conversion.
    let entries = [
        Entry::Absent,
        file(b"a", false),
        file(b"b", false),
        file(b"a", true),
        link(b"a"),
        link(&[0xff]),
        link(&[0xfe]),
    ];
    for previous in entries {
        for target in entries {
            for working in entries {
                let paths = BTreeMap::from([("p".into(), state(previous, target, working))]);
                let result = plan(&paths, exact);
                if previous != target && working != target && working != previous {
                    assert_eq!(
                        result,
                        Err(Refusal {
                            path: "p",
                            reason: Reason::Diverged
                        })
                    );
                    continue;
                }
                let result = result.unwrap();
                assert_eq!(
                    result.preserved.contains("p"),
                    previous == target && working != target
                );
                if working == target || previous == target {
                    assert!(result.updates.is_empty());
                } else {
                    assert_eq!(
                        result.updates["p"],
                        Replacement {
                            expected: working,
                            target
                        }
                    );
                }
            }
        }
    }
}

#[test]
fn one_unsafe_path_blocks_the_entire_plan() {
    let old = file(b"old", false);
    let new = file(b"new", false);
    let clean = state(old, new, old);
    for (unsafe_state, reason) in [
        (
            PathState {
                previous: None,
                ..clean
            },
            Reason::Unknown,
        ),
        (
            PathState {
                target: None,
                ..clean
            },
            Reason::Unknown,
        ),
        (
            PathState {
                working: None,
                ..clean
            },
            Reason::Unknown,
        ),
        (
            PathState {
                ownership: Ownership::Unknown,
                ..clean
            },
            Reason::Unknown,
        ),
        (
            PathState {
                index: Index::Unknown,
                ..clean
            },
            Reason::Unknown,
        ),
        (
            PathState {
                index: Index::Staged,
                ..clean
            },
            Reason::Staged,
        ),
        (
            PathState {
                index: Index::Staged,
                working: Some(new),
                ..clean
            },
            Reason::Staged,
        ),
        (
            PathState {
                ownership: Ownership::Protected,
                ..clean
            },
            Reason::Protected,
        ),
        (state(Entry::Absent, new, old), Reason::Diverged),
        (state(old, new, Entry::Absent), Reason::Diverged),
    ] {
        let paths = BTreeMap::from([("a".into(), clean), ("z".into(), unsafe_state)]);
        assert_eq!(plan(&paths, exact), Err(Refusal { path: "z", reason }));
    }
    let paths = BTreeMap::from([
        (
            "artifact".into(),
            PathState {
                ownership: Ownership::Protected,
                ..state(Entry::Absent, Entry::Absent, new)
            },
        ),
        (
            "staged".into(),
            PathState {
                index: Index::Staged,
                ..state(old, old, old)
            },
        ),
        ("source".into(), clean),
    ]);
    let result = plan(&paths, exact).unwrap();
    assert_eq!(result.updates.len(), 1);
    assert_eq!(result.preserved, BTreeSet::from(["artifact", "staged"]));
}

#[test]
fn reject_reserved_or_overlapping_paths_under_backend_name_rules() {
    let add = state(Entry::Absent, file(b"x", false), Entry::Absent);
    // Simulate two known aliases without assuming the host's volume settings.
    let fold = |name: &str| Some(name.to_lowercase().replace("e\u{301}", "é"));
    for path in [
        "../p",
        "d//p",
        "d/./p",
        ".GIT/HEAD",
        ".Git/config",
        "dir/.VePo/state",
        ".VePo-SlOt-intent-added",
        ".VEPO-SKELETON-READY",
        ".vepo/cache",
        ".vepo-slot-intent-added",
        ".vepo-skeleton-ready/p",
    ] {
        let paths = BTreeMap::from([(path.into(), add)]);
        assert_eq!(plan(&paths, fold).unwrap_err().reason, Reason::InvalidPath);
        assert_eq!(
            plan(&paths, |name| Some(name.to_ascii_uppercase()))
                .unwrap_err()
                .reason,
            Reason::InvalidPath
        );
    }
    let invalid = BTreeMap::from([("../p".into(), add)]);
    assert_eq!(
        plan(&invalid, |_| panic!("invalid path sent to backend"))
            .unwrap_err()
            .reason,
        Reason::InvalidPath
    );
    let siblings = BTreeMap::from([("Src/a".into(), add), ("Src/b".into(), add)]);
    assert_eq!(plan(&siblings, fold).unwrap().updates.len(), 2);
    assert_eq!(
        plan(&siblings, |_| Some("flat".into())).unwrap_err().reason,
        Reason::InvalidPath
    );
    for (first, second) in [
        ("p", "P"),
        ("é", "e\u{301}"),
        ("p/a", "P"),
        ("p", "p/a"),
        ("Src/a", "src/b"),
        ("abc/é/a", "abc/e\u{301}/b"),
    ] {
        let paths = BTreeMap::from([(first.into(), add), (second.into(), add)]);
        assert!(matches!(
            plan(&paths, fold).unwrap_err().reason,
            Reason::Overlap(_)
        ));
        assert_eq!(plan(&paths, |_| None).unwrap_err().reason, Reason::Unknown);
    }
}

type Tree = BTreeMap<String, Entry>;

fn transition(from: &Tree, to: &Tree, disk: &mut Tree, paths: &[String], limit: usize) -> usize {
    let inputs = paths
        .iter()
        .map(|p| (p.clone(), state(from[p], to[p], disk[p])))
        .collect();
    let result = plan(&inputs, exact).unwrap();
    assert!(result.preserved.is_empty());
    for (path, update) in result.updates.iter().take(limit) {
        assert_eq!(disk[*path], update.expected);
        disk.insert(path.to_string(), update.target);
    }
    result.updates.len()
}

#[test]
fn generated_clean_trees_converge_even_after_an_interrupted_transition() {
    let paths: Vec<_> = (0..12).map(|n| format!("src/file{n}")).collect();
    let mut seed = 0x58a43ac5_u32;
    let mut tree = || -> Tree {
        let options = [
            Entry::Absent,
            file(b"x", false),
            file(b"x", true),
            file(b"y", true),
            link(b"x"),
        ];
        paths
            .iter()
            .map(|p| {
                seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
                (p.clone(), options[(seed as usize >> 12) % options.len()])
            })
            .collect()
    };
    for i in 0..256 {
        let (a, b, c) = (tree(), tree(), tree());
        let mut disk = a.clone();
        let limit = i % (paths.len() + 1);
        let writes = transition(&a, &b, &mut disk, &paths, limit);
        let retry = transition(&a, &b, &mut disk, &paths, usize::MAX);
        assert_eq!(retry, writes.saturating_sub(limit));
        assert_eq!(disk, b);
        assert_eq!(transition(&b, &b, &mut disk, &paths, usize::MAX), 0);
        transition(&b, &c, &mut disk, &paths, usize::MAX);
        assert_eq!(disk, c);
        let mut direct = a.clone();
        transition(&a, &c, &mut direct, &paths, usize::MAX);
        assert_eq!(direct, disk);
        transition(&c, &a, &mut disk, &paths, usize::MAX);
        assert_eq!(disk, a);
    }
}

#[cfg(unix)]
#[test]
fn planned_edits_match_a_fresh_materialization_with_local_exceptions() {
    use std::fs;
    use std::os::unix::{
        ffi::OsStrExt,
        fs::{symlink, PermissionsExt},
    };
    use std::path::Path;

    fn snapshot(root: &Path) -> Tree {
        fs::read_dir(root)
            .unwrap()
            .map(|item| {
                let item = item.unwrap();
                let p = item.path();
                let metadata = p.symlink_metadata().unwrap();
                let entry = if metadata.is_symlink() {
                    link(fs::read_link(&p).unwrap().as_os_str().as_bytes())
                } else {
                    file(
                        &fs::read(&p).unwrap(),
                        metadata.permissions().mode() & 0o111 != 0,
                    )
                };
                (item.file_name().into_string().unwrap(), entry)
            })
            .collect()
    }

    let previous = tempfile::tempdir().unwrap();
    let fresh = tempfile::tempdir().unwrap();
    let slot = tempfile::tempdir().unwrap();
    for root in [previous.path(), slot.path()] {
        fs::write(root.join("remove"), b"x").unwrap();
        fs::write(root.join("script"), b"run").unwrap();
        fs::write(root.join("convert"), b"script").unwrap();
        symlink("remove", root.join("replace")).unwrap();
        fs::write(root.join("local"), b"original").unwrap();
    }
    fs::write(slot.path().join("local"), b"unsaved").unwrap();
    fs::write(fresh.path().join("script"), b"run").unwrap();
    fs::set_permissions(
        fresh.path().join("script"),
        fs::Permissions::from_mode(0o755),
    )
    .unwrap();
    symlink("script", fresh.path().join("convert")).unwrap();
    fs::write(fresh.path().join("replace"), b"ordinary").unwrap();
    fs::write(fresh.path().join("new"), b"added").unwrap();
    fs::write(fresh.path().join("local"), b"original").unwrap();

    let a = snapshot(previous.path());
    let b = snapshot(fresh.path());
    let w = snapshot(slot.path());
    let at = |tree: &Tree, p: &String| tree.get(p).copied().unwrap_or(Entry::Absent);
    let inputs = a
        .keys()
        .chain(b.keys())
        .chain(w.keys())
        .map(|p| (p.clone(), state(at(&a, p), at(&b, p), at(&w, p))))
        .collect();
    let result = plan(&inputs, exact).unwrap();
    assert_eq!(result.preserved, BTreeSet::from(["local"]));
    for (p, update) in result.updates {
        let dst = slot.path().join(p);
        let src = fresh.path().join(p);
        if update.expected != Entry::Absent {
            fs::remove_file(&dst).unwrap();
        }
        match update.target {
            Entry::Absent => (),
            Entry::File { .. } => {
                fs::copy(src, dst).unwrap();
            }
            Entry::Symlink { .. } => symlink(fs::read_link(src).unwrap(), dst).unwrap(),
        }
    }
    let mut expected = b;
    expected.insert("local".into(), file(b"unsaved", false));
    assert_eq!(snapshot(slot.path()), expected);
}
