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

// Track replacement of an installation (including symlink retargeting).
// Files inside it must still remain stable for the duration of the session.
fn hash_installation(path: &Path, hash: &mut blake3::Hasher) -> io::Result<bool> {
    if !path.try_exists()? {
        hash.update(&[0]);
        return Ok(false);
    }
    let meta = fs::metadata(path)?;
    if !meta.is_dir() {
        return Err(io::Error::other(format!(
            "expected directory: {}",
            path.display()
        )));
    }
    hash.update(&[1]);
    hash.update(blake3::hash(path.canonicalize()?.as_os_str().as_encoded_bytes()).as_bytes());
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        hash.update(&meta.dev().to_le_bytes());
        hash.update(&meta.ino().to_le_bytes());
    }
    Ok(true)
}

// Match Projector::check_external_deps. The private checkout can copy either
// host environment independently, but only checks manifests when Python is active.
fn hash_python_inputs(repo: &Path, hash: &mut blake3::Hasher) -> io::Result<()> {
    let mut active = std::env::var_os("VIRTUAL_ENV").is_some();
    hash.update(&[u8::from(active)]);
    for name in vepo_project::python_venv::VENV_DIR_NAMES {
        active |= hash_installation(&repo.join(name), hash)?;
    }
    if !active {
        return Ok(());
    }
    for name in vepo_project::python_venv::MANIFESTS {
        let path = repo.join(name);
        if !path.try_exists()? {
            hash.update(&[0]);
            continue;
        }
        if !path.is_file() {
            return Err(io::Error::other(format!("expected regular file: {name}")));
        }
        let mut contents = blake3::Hasher::new();
        io::copy(&mut fs::File::open(path)?, &mut contents)?;
        hash.update(&[1]);
        hash.update(contents.finalize().as_bytes());
    }
    Ok(())
}

/// The plan is fixed per session. Re-read declared dependencies on each
/// observation, including the executable itself even if argv is unchanged.
/// This cannot detect a mutation restored between observations. The caller
/// must keep external tools and inputs stable throughout execution.
pub(super) fn identity(repo: &Path, plan: &Plan) -> Result<String, String> {
    let mut hash = blake3::Hasher::new();
    let tool = if let Some(compute) = &plan.virtual_compute {
        let cfg = crate::verify::checked_config(repo)?;
        // Frozen packages belong to the plan. Host installations play
        // no part in virtual execution or its feedback identity.
        hash.update(
            &serde_json::to_vec(&("virtual", compute, &plan.inputs, &cfg))
                .map_err(|e| e.to_string())?,
        );
        let mut cache = std::collections::HashMap::new();
        for step in &compute.steps {
            // Resolve executables in the same namespace as the runner.
            // In particular /work and /tools do not name files on the host.
            let recipe = vepo_project::compute::key::virtual_recipe_digest(step, repo, &mut cache)
                .map_err(|e| e.to_string())?;
            hash.update(recipe.as_bytes());
        }
        None
    } else if let Some(compute) = &plan.selected_compute {
        use vepo_project::compute::key::{recipe_digest, resolve_toolchain_with_env};

        let cfg = crate::verify::checked_config(repo)?;
        hash.update(
            &serde_json::to_vec(&("selected", compute, &plan.inputs, &cfg))
                .map_err(|e| e.to_string())?,
        );
        // The plan includes argv[0] in each absolute tool list. Match the
        // native executor's environment and hash each tool once per observation.
        let mut cache = std::collections::HashMap::new();
        for step in &compute.steps {
            let tools = resolve_toolchain_with_env(&step.toolchain, &step.env, repo, &mut cache)
                .map_err(|e| e.to_string())?;
            let recipe = recipe_digest(step, &tools).map_err(|e| e.to_string())?;
            hash.update(recipe.as_bytes());
            // The recipe covers file bytes but not installation changes
            // through a symlink, or permission changes to an executable.
            for tool in tools.keys() {
                let resolved = fs::canonicalize(tool).map_err(|e| e.to_string())?;
                hash.update(blake3::hash(resolved.as_os_str().as_encoded_bytes()).as_bytes());
                #[cfg(unix)]
                {
                    use std::os::unix::fs::PermissionsExt;
                    let meta = fs::metadata(resolved).map_err(|e| e.to_string())?;
                    hash.update(&meta.permissions().mode().to_le_bytes());
                }
            }
        }
        None
    } else {
        let tool = Path::new(plan.command.first().ok_or("missing command")?);
        // Keep the original profile byte-for-byte when isolation is absent.
        if let Some(budget) = plan.isolate_budget {
            hash.update(b"vepo.integration.isolate_budget.v1\0");
            hash.update(&(budget as u64).to_le_bytes());
        }
        hash_private_inputs(repo, plan, &mut hash)?;
        Some(tool)
    };
    // Each appended digest has fixed width, so file boundaries are significant.
    for path in tool
        .into_iter()
        .chain(plan.inputs.iter().map(|p| p.as_path()))
    {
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

fn hash_private_inputs(repo: &Path, plan: &Plan, hash: &mut blake3::Hasher) -> Result<(), String> {
    let cfg = crate::verify::checked_config(repo)?;
    // Match the two dependency keys checked by verify::integrate. These
    // read known manifests and lockfiles, without walking node_modules.
    let installed =
        hash_installation(&repo.join("node_modules"), hash).map_err(|e| e.to_string())?;
    let requested = Projector::compute_dep_inputs_key_from_host_files(repo);
    // Writable projections may seed from an untracked cache if the root
    // install is missing or a projected pnpm workspace lacks an install.
    if (!installed || repo.join("pnpm-workspace.yaml").is_file())
        && requested
            .as_deref()
            .is_some_and(|key| Projector::new(repo, "").has_cached_node_modules(key))
    {
        return Err("integration cannot verify an implicit node_modules cache seed".into());
    }
    let dependencies = (requested, Projector::compute_dep_env_key_from_host(repo));
    hash.update(
        &serde_json::to_vec(&(&plan.command, &plan.inputs, &cfg, dependencies))
            .map_err(|e| e.to_string())?,
    );
    hash_python_inputs(repo, hash).map_err(|e| e.to_string())?;
    Ok(())
}

pub(super) fn target(repo: &Path, plan: &Plan) -> Result<String, String> {
    check_git_env(|key| std::env::var_os(key).is_some())?;
    if let Some(oid) = &plan.target_oid {
        vepo_direct::source::validate_commit_tree(repo, oid).map_err(|e| e.to_string())?;
        return Ok(oid.clone());
    }
    let name = plan
        .target_ref
        .as_deref()
        .ok_or("missing integration target")?;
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
            watch_refs: false,
            compact_reports: false,
            isolate_budget: None,
            target_ref: Some("refs/heads/main".into()),
            target_oid: None,
            virtual_compute: None,
            selected_compute: None,
            selected_jobs: None,
            trusted_selected: false,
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

    #[cfg(unix)]
    #[test]
    fn tracks_replaced_installations_with_matching_manifests() {
        let repo = std::env::temp_dir().join(format!("vepo-mcp-installs-{}", std::process::id()));
        fs::create_dir(&repo).unwrap();
        let plan = Plan {
            groups: vec![],
            watch_refs: false,
            compact_reports: false,
            isolate_budget: None,
            target_ref: Some("refs/heads/main".into()),
            target_oid: None,
            virtual_compute: None,
            selected_compute: None,
            selected_jobs: None,
            trusted_selected: false,
            command: vec!["/bin/sh".into()],
            inputs: vec![],
        };
        fs::write(repo.join("package.json"), "{}").unwrap();
        let bare = identity(&repo, &plan).unwrap();
        for name in ["node_modules", ".venv", "venv"] {
            let path = repo.join(name);
            fs::create_dir(&path).unwrap();
            let first = identity(&repo, &plan).unwrap();
            assert_ne!(first, bare);
            fs::rename(&path, repo.join("old")).unwrap();
            fs::create_dir(&path).unwrap();
            assert_ne!(identity(&repo, &plan).unwrap(), first);
            fs::remove_dir(&path).unwrap();
            fs::remove_dir(repo.join("old")).unwrap();
            assert_eq!(identity(&repo, &plan).unwrap(), bare);
        }
        fs::remove_dir_all(repo).unwrap();
    }

    #[test]
    fn tracks_python_admission_without_declared_inputs() {
        let dir = std::env::temp_dir().join(format!("vepo-mcp-python-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let tool = dir.join("tool");
        fs::write(&tool, "tool").unwrap();
        let plan = Plan {
            groups: vec![],
            watch_refs: false,
            compact_reports: false,
            isolate_budget: None,
            target_ref: Some("refs/heads/main".into()),
            target_oid: None,
            virtual_compute: None,
            selected_compute: None,
            selected_jobs: None,
            trusted_selected: false,
            command: vec![tool.to_str().unwrap().into()],
            inputs: vec![],
        };
        let profile = || identity(&dir, &plan).unwrap();
        let bare = profile();
        fs::create_dir(dir.join(".venv")).unwrap();
        let active = profile();
        assert_ne!(active, bare);
        for name in [
            "uv.lock",
            "poetry.lock",
            "pyproject.toml",
            "requirements.txt",
        ] {
            let path = dir.join(name);
            fs::write(&path, "# a").unwrap();
            let matching = profile();
            assert_ne!(matching, active);
            fs::write(&path, "# b").unwrap();
            assert_ne!(profile(), matching);
            fs::remove_file(&path).unwrap();
            assert_eq!(profile(), active);
        }
        fs::rename(dir.join(".venv"), dir.join("venv")).unwrap();
        assert_ne!(profile(), bare);
        assert_ne!(profile(), active);
        fs::remove_dir_all(dir).unwrap();
    }

    #[cfg(unix)]
    #[test]
    fn selected_tracks_native_recipe_and_tool_installation() {
        use std::os::unix::fs::{symlink, PermissionsExt};

        let dir = std::env::temp_dir().join(format!("vepo-mcp-selected-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let first = dir.join("first");
        let second = dir.join("second");
        let link = dir.join("tool");
        for path in [&first, &second] {
            fs::write(path, "a").unwrap();
            fs::set_permissions(path, fs::Permissions::from_mode(0o755)).unwrap();
        }
        symlink(&first, &link).unwrap();
        let mut plan: Plan = serde_json::from_value(serde_json::json!({
            "groups":[["a"]], "target_ref":"refs/heads/main", "trusted_selected":true,
            "selected_compute":{"steps":[{
                "name":"check","command":["/bin/sh"],
                "toolchain":{"binaries":["/bin/sh",link]}
            }]}
        }))
        .unwrap();
        let original = identity(&dir, &plan).unwrap();
        plan.selected_jobs = Some(4);
        assert_eq!(identity(&dir, &plan).unwrap(), original);
        fs::write(dir.join("unrelated"), "ignored").unwrap();
        assert_eq!(identity(&dir, &plan).unwrap(), original);
        fs::remove_file(&link).unwrap();
        symlink(&second, &link).unwrap();
        let moved = identity(&dir, &plan).unwrap();
        assert_ne!(moved, original);
        fs::set_permissions(&second, fs::Permissions::from_mode(0o700)).unwrap();
        let mode = identity(&dir, &plan).unwrap();
        assert_ne!(mode, moved);
        fs::write(&second, "b").unwrap();
        let bytes = identity(&dir, &plan).unwrap();
        assert_ne!(bytes, mode);
        plan.selected_compute.as_mut().unwrap().steps[0]
            .env
            .insert("OPT".into(), "1".into());
        let env = identity(&dir, &plan).unwrap();
        assert_ne!(env, bytes);
        // An invalid edit must never recover the original defaults-based identity.
        fs::write(dir.join("vepo.toml"), "check_cmd = 5").unwrap();
        let err = identity(&dir, &plan).unwrap_err();
        assert!(err.starts_with("INVALID_CONFIG: "), "{err}");
        fs::write(dir.join("vepo.toml"), "check_cmd = 'unused'").unwrap();
        assert_ne!(identity(&dir, &plan).unwrap(), env);
        fs::remove_file(&second).unwrap();
        assert!(identity(&dir, &plan).is_err());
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
            watch_refs: false,
            compact_reports: false,
            isolate_budget: None,
            target_ref: Some("refs/heads/main".into()),
            target_oid: None,
            virtual_compute: None,
            selected_compute: None,
            selected_jobs: None,
            trusted_selected: false,
            command: vec![tool.to_str().unwrap().into()],
            inputs: vec![input.clone()],
        };
        fs::write(&tool, "a").unwrap();
        fs::write(&input, "b").unwrap();
        let original = identity(&dir, &plan).unwrap();
        plan.compact_reports = true;
        assert_eq!(identity(&dir, &plan).unwrap(), original);
        plan.compact_reports = false;
        plan.isolate_budget = Some(1);
        let isolated = identity(&dir, &plan).unwrap();
        assert_ne!(isolated, original);
        plan.isolate_budget = Some(2);
        assert_ne!(identity(&dir, &plan).unwrap(), isolated);
        plan.isolate_budget = None;
        assert_eq!(identity(&dir, &plan).unwrap(), original);
        plan.command.push("--strict".into());
        assert_ne!(identity(&dir, &plan).unwrap(), original);
        plan.command.pop();
        fs::write(&tool, "c").unwrap();
        let changed = identity(&dir, &plan).unwrap();
        assert_ne!(changed, original);
        fs::write(&input, "d").unwrap();
        let updated = identity(&dir, &plan).unwrap();
        assert_ne!(updated, changed);
        // An invalid edit must never recover the original defaults-based identity.
        fs::write(dir.join("vepo.toml"), "check_cmd = 5").unwrap();
        let err = identity(&dir, &plan).unwrap_err();
        assert!(err.starts_with("INVALID_CONFIG: "), "{err}");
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
