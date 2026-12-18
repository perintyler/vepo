mod common;

use std::{fs, os::unix::net::UnixListener, process::Command};
use vepo_core::{BaseRef, Provenance, VepoStore};
use vepo_project::lease_client;

#[test]
fn virtual_run_checks_admission_before_opening_the_backend() -> anyhow::Result<()> {
    let data = common::ensure_isolated_data_dir();
    let repo = tempfile::tempdir()?;
    let root = repo.path();
    let store = VepoStore::init(root)?;
    store.create_root_delta(
        "candidate",
        BaseRef {
            repo_root: root.display().to_string(),
            git_oid: "a".repeat(40),
        },
        vec![],
        Provenance::new("test", "virtual diagnostic"),
        false,
    )?;
    fs::write(
        root.join("plan.json"),
        r#"{"steps":[{"name":"check","command":["/bin/true"]}]}"#,
    )?;
    let rejected = |reason: &str| -> anyhow::Result<()> {
        for args in [["--plan", "plan.json"], ["--", "/bin/true"]] {
            let output = Command::new(env!("CARGO_BIN_EXE_vepo"))
                .current_dir(root)
                .env("HOME", data)
                .env_remove("VEPO_DELTA")
                .env_remove("VEPO_TASK")
                .args(["-C", ".", "run", "candidate", "--virtual", "--no-capture"])
                .args(args)
                .output()?;
            let err = String::from_utf8_lossy(&output.stderr);
            assert!(!output.status.success(), "{args:?}");
            assert!(err.contains(reason), "{args:?}: {err}");
        }
        Ok(())
    };

    {
        let socket = lease_client::lease_sock_path(root, "candidate");
        let _listener = UnixListener::bind(&socket)?;
        let _cleanup = tempfile::TempPath::try_from_path(socket)?;
        rejected("active lease")?;
    }
    let transition = lease_client::transition_path(root, "candidate");
    fs::create_dir_all(transition.parent().unwrap())?;
    fs::write(&transition, "interrupted")?;
    rejected("unfinished transition")?;
    fs::remove_file(transition)?;

    fs::write(root.join("vepo.toml"), "setup_cmd = 'false'\n")?;
    rejected("unsupported configured backend")?;
    fs::write(root.join("vepo.toml"), "readonly_paths = ['../outside']\n")?;
    rejected("invalid readonly path")?;
    Ok(())
}
