//! `rewind`, `redo`, `unrecord` and Delta naming at the command line.
//!
//! - A ref-moving command given a Delta ID refuses (`IMMUTABLE_TARGET`, exit `2`) instead of
//!   creating a ref named after the ID.
//! - `rewind` past the root and `unrecord` with no matching operation fail and change nothing.
//! - `redo` returns a ref to where `rewind` moved it from, until new work is saved on it.
//! - Delta ID prefixes need 8 hex digits, and names with Delta ID syntax cannot be created.
#![cfg(unix)]

use std::fs;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use tempfile::TempDir;

struct Fixture {
    _tmp: TempDir,
    repo: PathBuf,
    home: PathBuf,
}

impl Fixture {
    /// A repository with Delta `one` holding three revisions of `a.txt` (`a` -> `b` -> `c`).
    fn new() -> Self {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let fx = Self {
            repo: root.join("repo"),
            home: root.join("home"),
            _tmp: tmp,
        };
        fs::create_dir_all(&fx.repo).unwrap();
        fs::create_dir_all(&fx.home).unwrap();
        fs::write(fx.repo.join("a.txt"), "a\n").unwrap();
        for args in [
            &["init", "-q", "-b", "main"][..],
            &["config", "user.email", "history@vepo.test"],
            &["config", "user.name", "vepo"],
            &["add", "a.txt"],
            &["commit", "-q", "-m", "init"],
        ] {
            let ok = Command::new("git")
                .args(args)
                .current_dir(&fx.repo)
                .status()
                .unwrap()
                .success();
            assert!(ok, "git {args:?}");
        }
        fx.ok(&["init"]);
        fx.ok(&["new", "one"]);
        fx.ok(&["edit", "one", "a.txt", "--replace", "a", "--with", "b"]);
        fx.ok(&["edit", "one", "a.txt", "--replace", "b", "--with", "c"]);
        fx
    }

    fn vepo(&self, args: &[&str]) -> (i32, String, String) {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.args(args)
            .current_dir(&self.repo)
            .stdin(Stdio::null())
            .env("HOME", &self.home)
            .env("VEPO_DATA_DIR", self.home.join("vepo-data"))
            .env("VEPO_CACHE_DIR", self.home.join("vepo-cache"))
            .env("VEPO_SKELETON_DIR", self.home.join("skeletons"))
            .env("VEPO_INDEX_DIR", self.home.join("index"));
        for name in [
            "VEPO_BASE",
            "VEPO_TASK",
            "VEPO_DELTA",
            "VEPO_SLOT",
            "VEPO_SLOT_DIR",
            "VEPO_LEASE_SOCK",
        ] {
            cmd.env_remove(name);
        }
        let out = cmd.output().unwrap();
        (
            out.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&out.stdout).to_string(),
            String::from_utf8_lossy(&out.stderr).to_string(),
        )
    }

    fn ok(&self, args: &[&str]) -> String {
        let (rc, out, err) = self.vepo(args);
        assert_eq!(rc, 0, "vepo {args:?}\nstdout:\n{out}\nstderr:\n{err}");
        out
    }

    /// 12-digit IDs of `one`'s revisions, newest first.
    fn history(&self) -> Vec<String> {
        self.ok(&["log", "one"])
            .lines()
            .filter_map(|line| line.split_whitespace().next())
            .map(str::to_string)
            .collect()
    }

    /// `vepo list` as `(name, short id)` pairs.
    fn refs(&self) -> Vec<(String, String)> {
        self.ok(&["list"])
            .lines()
            .filter_map(|line| {
                let mut words = line.split_whitespace();
                Some((words.next()?.to_string(), words.next()?.to_string()))
            })
            .collect()
    }
}

#[test]
fn rewind_moves_only_named_refs_and_refuses_to_pass_the_root() {
    let fx = Fixture::new();
    let history = fx.history();
    assert_eq!(history.len(), 3, "{history:?}");
    let tip = [("one".to_string(), history[0].clone())];

    // A Delta ID (as printed, or a shorter prefix of it) is not something to rewind.
    for id in [&history[0][..], &history[0][..10]] {
        let (rc, out, err) = fx.vepo(&["rewind", id, "1"]);
        assert_eq!(rc, 2, "stdout:\n{out}\nstderr:\n{err}");
        assert!(err.contains("IMMUTABLE_TARGET"), "{err}");
        assert!(err.contains(&format!("vepo fork {id} <ref>")), "{err}");
        assert_eq!(out, "");
        assert_eq!(fx.refs(), tip, "no ref may be created or moved");
    }

    // Two earlier revisions exist; asking for more moves nothing and says why.
    let (rc, out, err) = fx.vepo(&["rewind", "one", "3"]);
    assert_eq!(rc, 1, "stdout:\n{out}\nstderr:\n{err}");
    assert!(err.contains("cannot rewind `one` by 3"), "{err}");
    assert!(err.contains("only 2 earlier revisions exist"), "{err}");
    assert!(err.contains(&history[2]), "{err}");
    assert_eq!(fx.refs(), tip);

    let out = fx.ok(&["rewind", "one", "2"]);
    assert_eq!(out, format!("Rewound `one` to {}\n", history[2]));
    let (rc, _, err) = fx.vepo(&["rewind", "one"]);
    assert_eq!(rc, 1, "{err}");
    assert!(err.contains("already at its root"), "{err}");
}

#[test]
fn redo_returns_to_the_rewound_head_until_new_work_is_saved() {
    let fx = Fixture::new();
    let history = fx.history();

    assert_eq!(fx.ok(&["redo", "one"]), "Nothing to redo for `one`.\n");

    fx.ok(&["rewind", "one", "2"]);
    let out = fx.ok(&["redo", "one"]);
    assert_eq!(
        out,
        format!("Redid `one`: {} -> {}\n", history[2], history[0])
    );
    assert_eq!(fx.refs(), [("one".to_string(), history[0].clone())]);
    assert_eq!(fx.ok(&["redo", "one"]), "Nothing to redo for `one`.\n");

    // `undo` is redoable as well.
    fx.ok(&["undo", "--ref", "one"]);
    assert_eq!(fx.refs()[0].1, history[2]);
    fx.ok(&["redo", "one"]);
    assert_eq!(fx.refs()[0].1, history[0]);

    // New work after a rewind replaces what was rewound away.
    fx.ok(&["rewind", "one", "1"]);
    fx.ok(&["edit", "one", "a.txt", "--replace", "b", "--with", "z"]);
    let edited = fx.refs();
    assert_eq!(fx.ok(&["redo", "one"]), "Nothing to redo for `one`.\n");
    assert_eq!(fx.refs(), edited);

    // An ID is refused like any other ref move.
    let (rc, _, err) = fx.vepo(&["redo", &history[0]]);
    assert_eq!(rc, 2, "{err}");
    assert!(err.contains("IMMUTABLE_TARGET"), "{err}");
}

#[test]
fn unrecord_without_a_matching_operation_fails_and_writes_nothing() {
    let fx = Fixture::new();
    let history = fx.history();
    let op_log = fx.ok(&["op", "log"]);

    let (rc, out, err) = fx.vepo(&["unrecord", "one", "nope.txt", "no-such-key"]);
    assert_eq!(rc, 1, "stdout:\n{out}\nstderr:\n{err}");
    assert!(
        err.contains("no operation `nope.txt::no-such-key` in `one`"),
        "{err}"
    );
    assert!(err.contains("nothing changed"), "{err}");
    assert_eq!(out, "");
    assert_eq!(fx.history(), history);
    assert_eq!(fx.ok(&["op", "log"]), op_log);

    let (rc, _, err) = fx.vepo(&["unrecord", &history[0], "a.txt", "file:*"]);
    assert_eq!(rc, 2, "{err}");
    assert!(err.contains("IMMUTABLE_TARGET"), "{err}");
    assert_eq!(fx.refs(), [("one".to_string(), history[0].clone())]);
}

#[test]
fn delta_id_prefixes_need_eight_hex_digits() {
    let fx = Fixture::new();
    let history = fx.history();
    let tip = &history[0];

    for prefix in [&tip[..8], &tip[..12]] {
        let out = fx.ok(&["log", prefix]);
        assert!(out.starts_with(tip.as_str()), "{prefix}: {out}");
    }
    for prefix in [&tip[..1], &tip[..4], &tip[..7]] {
        let (rc, out, err) = fx.vepo(&["log", prefix]);
        assert_eq!(rc, 1, "{prefix}: {out}");
        assert!(err.contains("not found"), "{err}");
        assert!(err.contains("at least 8 hex digits"), "{err}");
    }
}

#[test]
fn an_ambiguous_delta_id_prefix_exits_2_from_every_command() {
    use std::collections::HashMap;
    use vepo_core::{BaseRef, Delta, Provenance, VepoStore};

    let fx = Fixture::new();
    let before = fx.refs();
    let base = BaseRef {
        repo_root: fx.repo.display().to_string(),
        git_oid: "0123456789abcdef".into(),
    };
    // Two Deltas sharing their first 8 hex digits: a birthday search over 32 bits.
    let mut seen: HashMap<String, Delta> = HashMap::new();
    let (first, second) = (0u64..)
        .find_map(|i| {
            let delta = Delta::new(
                vec![],
                base.clone(),
                vec![],
                vec![],
                Provenance::new("t", format!("{i}")),
            );
            let prefix = delta.id.as_str()[..8].to_string();
            seen.insert(prefix, delta.clone())
                .map(|earlier| (earlier, delta))
        })
        .unwrap();
    {
        let store = VepoStore::open(&fx.repo).unwrap();
        store.put_delta(&first).unwrap();
        store.put_delta(&second).unwrap();
    }
    let prefix = &first.id.as_str()[..8];

    // Reading commands and ref-moving commands agree: exit 2, the code, and the candidates.
    for args in [
        &["log", prefix][..],
        &["diff", prefix],
        &["read", prefix, "a.txt"],
        &["rewind", prefix],
        &["redo", prefix],
        &["unrecord", prefix, "a.txt", "file:*"],
    ] {
        let (rc, out, err) = fx.vepo(args);
        assert_eq!(rc, 2, "{args:?}: {out}{err}");
        assert!(err.contains("AMBIGUOUS_TARGET"), "{args:?}: {err}");
        assert!(err.contains("matches 2 Deltas"), "{args:?}: {err}");
        assert!(err.contains(&first.id.as_str()[..12]), "{args:?}: {err}");
        assert!(err.contains(&second.id.as_str()[..12]), "{args:?}: {err}");
    }
    assert_eq!(fx.refs(), before);
}

#[test]
fn names_with_delta_id_syntax_are_refused_and_ordinary_names_are_not() {
    let fx = Fixture::new();

    for name in [
        "fix-auth",
        "feat/oauth-2",
        "bbn-plan-a",
        "abc123",
        "beef",
        "deadbee",
        "deadbeef-fix",
        "v1.2",
        "d_main",
    ] {
        fx.ok(&["new", name]);
        fx.ok(&["fork", name, &format!("{name}-copy")]);
    }

    let tip = fx.history().remove(0);
    for (name, why) in [
        ("deadbeef", "reserved for Delta IDs"),
        ("0123456789ab", "reserved for Delta IDs"),
        (tip.as_str(), "reserved for Delta IDs"),
        ("d_12345678", "reserved for Delta IDs"),
        ("a/.b", "violates Git ref rules"),
        ("a.lock/b", "violates Git ref rules"),
        ("a b", "forbidden character"),
        ("a..b", "forbidden Git ref sequence"),
    ] {
        for args in [&["new", name][..], &["fork", "one", name]] {
            let (rc, out, err) = fx.vepo(args);
            assert_eq!(rc, 1, "vepo {args:?}\nstdout:\n{out}\nstderr:\n{err}");
            assert!(err.contains("invalid delta name"), "{args:?}: {err}");
            assert!(err.contains(why), "{args:?}: {err}");
        }
    }
    assert!(
        fx.refs().iter().all(|(name, _)| name != "deadbeef"),
        "{:?}",
        fx.refs()
    );
}

#[test]
fn an_empty_assumptions_list_says_nothing_records_them() {
    let fx = Fixture::new();

    let (rc, out, err) = fx.vepo(&["assumptions", "list"]);
    assert_eq!(rc, 0, "{err}");
    assert_eq!(out, "No recorded assumptions.\n");
    assert!(err.contains("does not record assumptions"), "{err}");

    // The JSON shape is unchanged: an array on stdout and nothing else.
    let (rc, out, err) = fx.vepo(&["assumptions", "list", "--json"]);
    assert_eq!(rc, 0, "{err}");
    assert_eq!(out.trim(), "[]");
    assert_eq!(err, "");
}
