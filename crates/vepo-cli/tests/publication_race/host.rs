use super::*;

fn head(fx: &Fixture) -> String {
    vepo_git::pin_host_head(&fx.repo).unwrap().head_oid
}

#[test]
fn guarded_land_rejects_alternate_worktree_and_staging_area() {
    let fx = Fixture::new();
    let other = Fixture::new();
    fx.edit("src/lib.ts", "saved\n");
    let before = head(&fx);
    let other_head = head(&other);
    let host_bytes = fs::read(fx.repo.join("src/lib.ts")).unwrap();
    let other_index = fs::read(other.repo.join(".git/index")).unwrap();

    for (name, path) in [
        ("GIT_INDEX_FILE", other.repo.join(".git/index")),
        ("GIT_DIR", other.repo.join(".git")),
        ("GIT_WORK_TREE", other.repo.clone()),
    ] {
        let out = fx
            .vepo()
            .env(name, path)
            .args(["land", "work", "--expected-head", &before])
            .output()
            .unwrap();
        assert!(!out.status.success(), "{name}: {out:?}");
        assert_eq!(head(&fx), before);
        assert_eq!(head(&other), other_head);
        for repo in [&fx.repo, &other.repo] {
            assert_eq!(fs::read(repo.join("src/lib.ts")).unwrap(), host_bytes);
            assert!(!repo.join(".git/index.lock").exists());
        }
        assert_eq!(
            fs::read(other.repo.join(".git/index")).unwrap(),
            other_index
        );
    }
}

#[test]
fn stale_oid_at_prepare_is_a_clean_refusal_without_sigpipe() {
    let fx = Fixture::new();
    fx.edit("src/lib.ts", "saved\n");
    let before = head(&fx);
    let original = fs::read(fx.repo.join("src/lib.ts")).unwrap();

    // Advance HEAD at the last possible point before Git takes its lock.
    // The child rejects the old OID and exits without reading more stdin.
    let shim = fx.editor_script(
        r#"
        export PATH="$ORIGINAL_PATH"
        case "$*" in
          *"update-ref --stdin")
            tree=$(git rev-parse 'HEAD^{tree}')
            next=$(git commit-tree "$tree" -p HEAD -m concurrent)
            git update-ref HEAD "$next" "$EXPECTED_BEFORE"
            ;;
        esac
        exec git "$@"
    "#,
    );
    fs::rename(shim, fx.ctl.join("git")).unwrap();
    let original_path = std::env::var_os("PATH").unwrap();
    let path = std::env::join_paths(
        std::iter::once(fx.ctl.clone()).chain(std::env::split_paths(&original_path)),
    )
    .unwrap();
    let out = fx
        .vepo()
        .env("ORIGINAL_PATH", original_path)
        .env("PATH", path)
        .env("EXPECTED_BEFORE", &before)
        .args(["land", "work", "--expected-head", &before])
        .output()
        .unwrap();
    assert_eq!(out.status.code(), Some(4), "{out:?}");
    assert_ne!(head(&fx), before);
    assert_eq!(fs::read(fx.repo.join("src/lib.ts")).unwrap(), original);
    assert!(!fx.repo.join(".git/index.lock").exists());
}
