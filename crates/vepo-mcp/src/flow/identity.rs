use super::plan::Plan;
use std::{fs, io, path::Path, process::Command};
use vepo_project::MacWarmSkeletonProjector as Projector;

// Target lookup, rebase and the diagnostic process must agree on which
// repository to use. Do not silently sanitize just the lookup subprocess.
fn check_git_env(has: impl Fn(&str) -> bool) -> Result<(), String> {
    for key in [
        "GIT_DIR",
        "GIT_COMMON_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_NAMESPACE",
        "GIT_REPLACE_REF_BASE",
        "GIT_GRAFT_FILE",
        "GIT_SHALLOW_FILE",
    ] {
        if has(key) {
            return Err(format!(
                "integration cannot use a Git repository override ({key})"
            ));
        }
    }
    Ok(())
}

/// The plan is fixed per connection. Re-read declared dependencies on each
/// observation, including the executable itself even if argv is unchanged.
/// This cannot detect a mutation restored between observations. The caller
/// must keep external tools and inputs stable throughout execution.
pub(super) fn identity(repo: &Path, plan: &Plan) -> Result<String, String> {
    let tool = Path::new(plan.command.first().ok_or("missing command")?);
    let mut hash = blake3::Hasher::new();
    let cfg = vepo_core::VepoConfig::load(repo);
    // Match the two dependency keys checked by verify::integrate. These
    // read known manifests and lockfiles, without walking node_modules.
    let dependencies = (
        repo.join("node_modules")
            .try_exists()
            .map_err(|e| e.to_string())?,
        Projector::compute_dep_inputs_key_from_host_files(repo),
        Projector::compute_dep_env_key_from_host(repo),
    );
    hash.update(
        &serde_json::to_vec(&(&plan.command, &plan.inputs, &cfg, dependencies))
            .map_err(|e| e.to_string())?,
    );
    // Each appended digest has fixed width, so file boundaries are significant.
    for path in std::iter::once(tool).chain(plan.inputs.iter().map(|p| p.as_path())) {
        if !path.is_absolute() || !path.is_file() {
            return Err("integration requires absolute, regular files".into());
        }
        // A symlink can select a different installation with identical tool bytes.
        let resolved = path.canonicalize().map_err(|e| e.to_string())?;
        hash.update(blake3::hash(resolved.as_os_str().as_encoded_bytes()).as_bytes());
        let mut file = fs::File::open(resolved).map_err(|e| e.to_string())?;
        let metadata = file.metadata().map_err(|e| e.to_string())?;
        if !metadata.is_file() {
            return Err("integration input changed type".into());
        }
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            hash.update(&metadata.permissions().mode().to_le_bytes());
        }
        let mut contents = blake3::Hasher::new();
        io::copy(&mut file, &mut contents).map_err(|e| e.to_string())?;
        hash.update(contents.finalize().as_bytes());
    }
    Ok(hash.finalize().to_hex().to_string())
}

pub(super) fn target(repo: &Path, plan: &Plan) -> Result<String, String> {
    check_git_env(|key| std::env::var_os(key).is_some())?;
    let name = plan.target_ref.as_str();
    if !name.starts_with("refs/heads/") && !name.starts_with("refs/remotes/") {
        return Err("expected a full local or remote-tracking branch ref".into());
    }
    // Match Git's actual ref name, never a revision expression or DWIM alias.
    let mut git = Command::new("git");
    for (key, _) in std::env::vars_os() {
        if key.as_encoded_bytes().starts_with(b"GIT_") && key != "GIT_CONFIG_NOSYSTEM" {
            git.env_remove(key);
        }
    }
    let out = git
        .current_dir(repo)
        .env("GIT_NO_LAZY_FETCH", "1")
        .env("GIT_NO_REPLACE_OBJECTS", "1")
        .args([
            "for-each-ref",
            "--format=%(refname)%09%(objecttype)%09%(objectname)",
            "--",
            name,
        ])
        .output()
        .map_err(|e| e.to_string())?;
    if out.status.success() {
        let rows = String::from_utf8(out.stdout).map_err(|e| e.to_string())?;
        if let Some(oid) = exact_commit(&rows, name) {
            return Ok(oid.into());
        }
    }
    Err("integration target unavailable or not an exact commit ref".into())
}

fn exact_commit<'a>(rows: &'a str, name: &str) -> Option<&'a str> {
    let mut lines = rows.lines();
    let (actual, rest) = lines.next()?.split_once('\t')?;
    let oid = rest.strip_prefix("commit\t")?;
    (actual == name
        && lines.next().is_none()
        && matches!(oid.len(), 40 | 64)
        && oid.bytes().all(|b| b.is_ascii_hexdigit()))
    .then_some(oid)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reject_repository_overrides_without_blocking_unrelated_git_settings() {
        for key in [
            "GIT_DIR",
            "GIT_COMMON_DIR",
            "GIT_INDEX_FILE",
            "GIT_OBJECT_DIRECTORY",
        ] {
            assert!(check_git_env(|k| k == key).is_err());
        }
        assert!(check_git_env(|k| matches!(k, "GIT_CONFIG_NOSYSTEM" | "GIT_AUTHOR_NAME")).is_ok());
    }

    #[test]
    fn only_exact_commit_refs() {
        let name = "refs/heads/main";
        let oid = "f".repeat(40);
        let line = format!("{name}\tcommit\t{oid}\n");
        assert_eq!(exact_commit(&line, name), Some(oid.as_str()));
        assert_eq!(exact_commit(&line, "refs/heads/ma*"), None);
        assert_eq!(exact_commit(&line.replace("commit", "tree"), name), None);
        assert_eq!(exact_commit(&line.repeat(2), name), None);
    }

    #[test]
    fn tracks_requested_and_installed_dependencies_independently() {
        let dir = std::env::temp_dir().join(format!("vepo-mcp-deps-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let tool = dir.join("tool");
        fs::write(&tool, "tool").unwrap();
        let plan = Plan {
            groups: vec![],
            target_ref: "refs/heads/main".into(),
            command: vec![tool.to_str().unwrap().into()],
            inputs: vec![],
        };
        let requested = dir.join("pnpm-lock.yaml");
        let installed = dir.join("node_modules/.pnpm/lock.yaml");
        fs::create_dir_all(installed.parent().unwrap()).unwrap();
        fs::write(&requested, "v: 1").unwrap();
        fs::write(&installed, "v: 1").unwrap();
        let fresh = identity(&dir, &plan).unwrap();
        fs::write(&requested, "v: 2").unwrap();
        assert_ne!(identity(&dir, &plan).unwrap(), fresh);
        fs::write(&requested, "v: 1").unwrap();
        fs::write(&installed, "v: 2").unwrap();
        assert_ne!(identity(&dir, &plan).unwrap(), fresh);
        fs::write(&installed, "v: 1").unwrap();
        fs::write(dir.join("unrelated"), "ignored").unwrap();
        assert_eq!(identity(&dir, &plan).unwrap(), fresh);
        fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    fn tracks_tool_and_input_bytes_and_effective_config() {
        let dir = std::env::temp_dir().join(format!("vepo-mcp-identity-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let tool = dir.join("tool");
        let input = dir.join("input");
        let mut plan = Plan {
            groups: vec![],
            target_ref: "refs/heads/main".into(),
            command: vec![tool.to_str().unwrap().into()],
            inputs: vec![input.clone()],
        };
        fs::write(&tool, "a").unwrap();
        fs::write(&input, "b").unwrap();
        let original = identity(&dir, &plan).unwrap();
        plan.command.push("--strict".into());
        assert_ne!(identity(&dir, &plan).unwrap(), original);
        plan.command.pop();
        fs::write(&tool, "c").unwrap();
        let changed = identity(&dir, &plan).unwrap();
        assert_ne!(changed, original);
        fs::write(&input, "d").unwrap();
        let updated = identity(&dir, &plan).unwrap();
        assert_ne!(updated, changed);
        fs::write(dir.join("vepo.toml"), "check_cmd = 'unused'").unwrap();
        assert_ne!(identity(&dir, &plan).unwrap(), updated);
        plan.inputs = vec![dir.clone()];
        assert!(identity(&dir, &plan).is_err());
        plan.inputs.clear();
        fs::remove_file(&tool).unwrap();
        assert!(identity(&dir, &plan).is_err());
        #[cfg(unix)]
        {
            use std::os::unix::fs::symlink;
            let copy = dir.join("copy");
            fs::copy(&input, &copy).unwrap();
            symlink(&input, &tool).unwrap();
            let first = identity(&dir, &plan).unwrap();
            fs::remove_file(&tool).unwrap();
            symlink(&copy, &tool).unwrap();
            assert_ne!(identity(&dir, &plan).unwrap(), first);
        }
        fs::remove_dir_all(dir).unwrap();
    }
}
