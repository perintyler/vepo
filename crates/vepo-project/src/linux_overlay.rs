use crate::{
    ExecReport, MountOpts, MountedCheckout, ProjectError, Projector, RawWrite, RawWriteSet,
};
use std::collections::{BTreeMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{Duration, Instant, SystemTime};
use vepo_core::validate_rel_path;
use vepo_direct::VirtualView;
use walkdir::WalkDir;

static OVERLAY_COUNTER: AtomicU64 = AtomicU64::new(0);

pub struct LinuxOverlayProjector {
    repo_root: PathBuf,
    base_oid: String,
    use_sudo: bool,
    isolate_network: bool,
}

impl LinuxOverlayProjector {
    pub fn new(
        repo_root: impl AsRef<Path>,
        base_oid: impl Into<String>,
        use_sudo: bool,
        isolate_network: bool,
    ) -> Self {
        let repo_root = fs::canonicalize(repo_root.as_ref())
            .unwrap_or_else(|_| repo_root.as_ref().to_path_buf());
        Self {
            repo_root,
            base_oid: base_oid.into(),
            use_sudo,
            isolate_network,
        }
    }

    fn is_full_git_oid(s: &str) -> bool {
        s.len() == 40 && s.bytes().all(|b| b.is_ascii_hexdigit())
    }

    /// Populate `base_lower` with:
    /// 1) Tracked files that differ between the host working tree and `self.base_oid`
    ///    (covers both `--base <rev>` and dirty uncommitted host edits),
    /// 2) Isolated `.git/HEAD` pinned to `self.base_oid` (including linked worktrees),
    /// 3) Any cached per-Delta build artifacts (`opts.artifact_overlay_dir`).
    ///
    /// Returns `(has_base_lower, base_whiteouts)` where `base_whiteouts` are host files
    /// that do not exist in `self.base_oid` and must be hidden via whiteout in the overlay.
    fn populate_base_lower(
        &self,
        base_lower: &Path,
        touched_set: &HashSet<String>,
        opts: &MountOpts,
    ) -> Result<(bool, Vec<String>), ProjectError> {
        let mut created_any = false;
        let mut base_whiteouts = Vec::new();

        if Self::is_full_git_oid(&self.base_oid) {
            // Run `git diff` (tracked diffs vs base_oid) and `git ls-files` (untracked host files)
            // concurrently since both are read-only queries against the host repo.
            let (diff_out, untracked_out) = std::thread::scope(|s| {
                let h_diff = s.spawn(|| {
                    Command::new("git")
                        .arg("-C")
                        .arg(&self.repo_root)
                        .args(["diff", "-z", "--name-only", "--no-renames", &self.base_oid])
                        .output()
                });
                let h_untracked = s.spawn(|| {
                    Command::new("git")
                        .arg("-C")
                        .arg(&self.repo_root)
                        .args(["ls-files", "--others", "--exclude-standard", "-z"])
                        .output()
                });
                (
                    h_diff
                        .join()
                        .unwrap_or_else(|_| Err(std::io::Error::other("git diff thread panicked"))),
                    h_untracked.join().unwrap_or_else(|_| {
                        Err(std::io::Error::other("git ls-files thread panicked"))
                    }),
                )
            });
            // 1. Hydrate tracked paths that differ between host working tree and `self.base_oid`.
            if let Ok(out) = diff_out {
                if out.status.success() {
                    let mut diff_paths: Vec<String> = Vec::new();
                    for raw in out.stdout.split(|&b| b == 0) {
                        if raw.is_empty() {
                            continue;
                        }
                        let rel = String::from_utf8_lossy(raw);
                        if let Ok(clean) = validate_rel_path(rel.as_ref()) {
                            if !touched_set.contains(&clean) {
                                diff_paths.push(clean);
                            }
                        }
                    }
                    if !diff_paths.is_empty() {
                        let entries = vepo_direct::read_entries_from_git_oid(
                            &self.repo_root,
                            &self.base_oid,
                            &diff_paths,
                        )
                        .unwrap_or_default();
                        for (rel, entry) in diff_paths.iter().zip(entries) {
                            match entry {
                                Some(vepo_direct::GitTreeEntry::File { bytes, executable }) => {
                                    let dst = base_lower.join(rel);
                                    if let Some(parent) = dst.parent() {
                                        fs::create_dir_all(parent)?;
                                    }
                                    fs::write(&dst, &bytes)?;
                                    #[cfg(unix)]
                                    {
                                        use std::os::unix::fs::PermissionsExt;
                                        let mode = if executable { 0o755 } else { 0o644 };
                                        let _ = fs::set_permissions(
                                            &dst,
                                            fs::Permissions::from_mode(mode),
                                        );
                                    }
                                    set_deterministic_mtime(&dst, &bytes);
                                    created_any = true;
                                }
                                Some(vepo_direct::GitTreeEntry::Symlink { target }) => {
                                    let dst = base_lower.join(rel);
                                    if let Some(parent) = dst.parent() {
                                        fs::create_dir_all(parent)?;
                                    }
                                    #[cfg(unix)]
                                    std::os::unix::fs::symlink(&target, &dst)?;
                                    #[cfg(not(unix))]
                                    fs::write(&dst, target.as_bytes())?;
                                    created_any = true;
                                }
                                Some(vepo_direct::GitTreeEntry::Submodule) => {}
                                None => {
                                    base_whiteouts.push(rel.clone());
                                }
                            }
                        }
                    }
                }
            }

            // 1b. Hide undeclared untracked non-ignored host files via overlay whiteout [RB-3]
            //     so untracked host source files never leak into verification slots.
            if let Ok(out) = untracked_out {
                if out.status.success() {
                    for raw in out.stdout.split(|&b| b == 0) {
                        if raw.is_empty() {
                            continue;
                        }
                        let rel = String::from_utf8_lossy(raw);
                        if let Ok(clean) = validate_rel_path(rel.as_ref()) {
                            let is_sync = opts.sync_files.iter().any(|s| s == &clean);
                            let is_dist = clean.starts_with("dist/")
                                || clean.contains("/dist/")
                                || clean.starts_with("build/")
                                || clean.contains("/build/")
                                || clean.ends_with(".tsbuildinfo");
                            if !touched_set.contains(&clean) && !is_sync && !is_dist {
                                base_whiteouts.push(clean);
                            }
                        }
                    }
                }
            }

            // 2. Pin `.git/HEAD` to `self.base_oid` inside `base_lower` (including linked worktrees).
            let host_git = self.repo_root.join(".git");
            if host_git.is_dir() {
                let lower_git = base_lower.join(".git");
                fs::create_dir_all(&lower_git)?;
                fs::write(lower_git.join("HEAD"), format!("{}\n", self.base_oid))?;
                created_any = true;
            } else if host_git.is_file() {
                let resolve_git_dir = |flag: &str| -> Option<PathBuf> {
                    let out = Command::new("git")
                        .arg("-C")
                        .arg(&self.repo_root)
                        .args(["rev-parse", flag])
                        .output()
                        .ok()?;
                    if !out.status.success() {
                        return None;
                    }
                    let raw = String::from_utf8_lossy(&out.stdout).trim().to_string();
                    if raw.is_empty() {
                        return None;
                    }
                    let p = PathBuf::from(raw);
                    let abs = if p.is_absolute() {
                        p
                    } else {
                        self.repo_root.join(p)
                    };
                    Some(fs::canonicalize(&abs).unwrap_or(abs))
                };
                if let Some(common_git) = resolve_git_dir("--git-common-dir") {
                    let host_git_dir =
                        resolve_git_dir("--git-dir").unwrap_or_else(|| common_git.clone());
                    let lower_git = base_lower.join(".git");
                    fs::create_dir_all(&lower_git)?;
                    for item in ["objects", "refs", "packed-refs", "config", "info", "hooks"] {
                        let src_i = common_git.join(item);
                        if src_i.exists() {
                            #[cfg(unix)]
                            let _ = std::os::unix::fs::symlink(&src_i, lower_git.join(item));
                        }
                    }
                    fs::write(lower_git.join("HEAD"), format!("{}\n", self.base_oid))?;
                    let host_idx = host_git_dir.join("index");
                    if host_idx.is_file() {
                        let _ = fs::copy(&host_idx, lower_git.join("index"));
                    }
                    created_any = true;
                }
            }
        }

        // 3. Overlay cached per-Delta build artifacts (e.g. `dist/`) in `base_lower` so they are
        //    readable without polluting `upper` unless modified.
        if let Some(art_dir) = &opts.artifact_overlay_dir {
            if art_dir.is_dir() {
                for entry in WalkDir::new(art_dir).into_iter().flatten() {
                    if !entry.file_type().is_file() {
                        continue;
                    }
                    let Ok(rel_p) = entry.path().strip_prefix(art_dir) else {
                        continue;
                    };
                    let rel_str = rel_p.to_string_lossy().replace('\\', "/");
                    let Ok(clean_rel) = validate_rel_path(&rel_str) else {
                        continue;
                    };
                    if touched_set.contains(&clean_rel) {
                        continue;
                    }
                    let dst = base_lower.join(&clean_rel);
                    if let Some(parent) = dst.parent() {
                        fs::create_dir_all(parent)?;
                    }
                    let _ = fs::copy(entry.path(), &dst);
                    created_any = true;
                }
            }
        }

        Ok((created_any, base_whiteouts))
    }

    /// Build or reuse a cached read-only `.git/index` containing `intent_added_paths`
    /// and hard-link it into `base_lower/.git/index`.
    ///
    /// Because `base_lower` is a read-only overlayfs `lowerdir`, this eliminates the
    /// per-run `git add --intent-to-add` subprocess inside `unshare` and avoids forcing
    /// overlayfs to copy-up the entire host `.git/index` into `upper/` on every run.
    /// Returns `false` on linked worktrees or any error so the caller falls back cleanly
    /// to running `git add --intent-to-add` inside the overlay.
    fn prepare_cached_intent_index(
        &self,
        base_lower: &Path,
        upper: &Path,
        intent_added_paths: &[String],
    ) -> bool {
        #[cfg(unix)]
        let euid = unsafe { libc::geteuid() };
        #[cfg(not(unix))]
        let euid = 0u32;
        let cache_dir = std::env::temp_dir()
            .join("vepo-overlays")
            .join(format!(".index-cache-{euid}"));
        self.prepare_cached_intent_index_in(base_lower, upper, intent_added_paths, &cache_dir)
    }

    fn prepare_cached_intent_index_in(
        &self,
        base_lower: &Path,
        upper: &Path,
        intent_added_paths: &[String],
        cache_dir: &Path,
    ) -> bool {
        if intent_added_paths.is_empty() {
            return false;
        }
        let host_git = self.repo_root.join(".git");
        if !host_git.is_dir() {
            return false;
        }
        let host_index = host_git.join("index");
        // Open once and stat the open fd to avoid TOCTOU between metadata and copy.
        let Ok(mut host_index_file) = fs::File::open(&host_index) else {
            return false;
        };
        let Ok(meta) = host_index_file.metadata() else {
            return false;
        };
        if !meta.is_file() {
            return false;
        }

        let mut sorted_paths: Vec<&str> = intent_added_paths.iter().map(String::as_str).collect();
        sorted_paths.sort_unstable();
        sorted_paths.dedup();

        let mut hasher = blake3::Hasher::new();
        hasher.update(self.repo_root.to_string_lossy().as_bytes());
        hasher.update(b"\0");
        hasher.update(self.base_oid.as_bytes());
        hasher.update(b"\0");
        hasher.update(&meta.len().to_le_bytes());
        #[cfg(unix)]
        {
            use std::os::unix::fs::MetadataExt;
            hasher.update(&meta.ino().to_le_bytes());
            hasher.update(&meta.mtime().to_le_bytes());
            hasher.update(&meta.mtime_nsec().to_le_bytes());
            hasher.update(&meta.ctime().to_le_bytes());
            hasher.update(&meta.ctime_nsec().to_le_bytes());
        }
        // Include root `.gitignore` stat so ignore-rule edits invalidate cached entries.
        if let Ok(gi_meta) = fs::metadata(self.repo_root.join(".gitignore")) {
            hasher.update(b"\0gi:");
            hasher.update(&gi_meta.len().to_le_bytes());
            #[cfg(unix)]
            {
                use std::os::unix::fs::MetadataExt;
                hasher.update(&gi_meta.mtime().to_le_bytes());
                hasher.update(&gi_meta.mtime_nsec().to_le_bytes());
            }
        }
        // Include each path's mode/symlink kind from `upper` so mode-only changes never collide.
        for p in &sorted_paths {
            hasher.update(b"\0");
            hasher.update(p.as_bytes());
            let mode_tag: u8 = match fs::symlink_metadata(upper.join(p)) {
                Ok(m) if m.file_type().is_symlink() => 2,
                Ok(m) => {
                    #[cfg(unix)]
                    {
                        use std::os::unix::fs::PermissionsExt;
                        if m.permissions().mode() & 0o111 != 0 {
                            1
                        } else {
                            0
                        }
                    }
                    #[cfg(not(unix))]
                    {
                        let _ = m;
                        0
                    }
                }
                Err(_) => return false,
            };
            hasher.update(&[mode_tag]);
        }
        let key = hasher.finalize().to_hex()[..32].to_string();

        if !ensure_private_cache_dir(cache_dir) {
            return false;
        }
        let cache_path = cache_dir.join(format!("{key}.index"));
        let dst_git = base_lower.join(".git");
        let dst_index = dst_git.join("index");

        let cache_hit = fs::symlink_metadata(&cache_path)
            .map(|m| m.file_type().is_file())
            .unwrap_or(false);
        if !cache_hit {
            // Verify none of the intent-added paths are ignored by the host repo's `.gitignore`
            // rules, since `--work-tree upper` does not contain unmodified `.gitignore` files.
            // If any path is ignored, fall back to in-overlay `git add --intent-to-add`.
            if any_path_git_ignored(&self.repo_root, &sorted_paths) {
                return false;
            }
            let seq = OVERLAY_COUNTER.fetch_add(1, Ordering::Relaxed);
            let tmp_path = cache_dir.join(format!("{key}.{}.{seq}.tmp", std::process::id()));
            let mut open_opts = fs::OpenOptions::new();
            open_opts.write(true).create_new(true);
            #[cfg(unix)]
            {
                use std::os::unix::fs::OpenOptionsExt;
                open_opts.mode(0o600);
            }
            let Ok(mut tmp_file) = open_opts.open(&tmp_path) else {
                return false;
            };
            if std::io::copy(&mut host_index_file, &mut tmp_file).is_err() {
                drop(tmp_file);
                let _ = fs::remove_file(&tmp_path);
                return false;
            }
            drop(tmp_file);

            for chunk in sorted_paths.chunks(256) {
                let status = crate::slot_head::git_command()
                    .args(["-c", "core.splitIndex=false", "-c", "core.fsmonitor=false"])
                    .arg("--git-dir")
                    .arg(&host_git)
                    .arg("--work-tree")
                    .arg(upper)
                    .args(["add", "--intent-to-add", "--"])
                    .args(chunk)
                    .env("GIT_INDEX_FILE", &tmp_path)
                    .stdout(std::process::Stdio::null())
                    .stderr(std::process::Stdio::null())
                    .status();
                if !status.is_ok_and(|s| s.success()) {
                    let _ = fs::remove_file(&tmp_path);
                    return false;
                }
            }
            #[cfg(unix)]
            {
                use std::os::unix::fs::PermissionsExt;
                let _ = fs::set_permissions(&tmp_path, fs::Permissions::from_mode(0o400));
            }
            if fs::rename(&tmp_path, &cache_path).is_err() {
                let _ = fs::remove_file(&tmp_path);
                if !fs::symlink_metadata(&cache_path)
                    .map(|m| m.file_type().is_file())
                    .unwrap_or(false)
                {
                    return false;
                }
            }
        }

        if fs::create_dir_all(&dst_git).is_err() {
            return false;
        }
        let _ = fs::remove_file(&dst_index);
        let linked = fs::hard_link(&cache_path, &dst_index).is_ok();
        if linked && !cache_hit {
            prune_overlay_index_cache(cache_dir, 16, &cache_path);
        }
        linked
    }

    fn has_missing_workspace_node_modules(&self, base_lower: &Path, upper: &Path) -> bool {
        let has_ws = self.repo_root.join("pnpm-workspace.yaml").is_file()
            || base_lower.join("pnpm-workspace.yaml").is_file()
            || upper.join("pnpm-workspace.yaml").is_file();
        if !has_ws {
            return false;
        }
        let check_pkg = |pkg_json: &Path, rel_dir: &Path| -> bool {
            let Ok(raw) = fs::read_to_string(pkg_json) else {
                return false;
            };
            let Ok(val) = serde_json::from_str::<serde_json::Value>(&raw) else {
                return false;
            };
            let has_deps = ["dependencies", "devDependencies"].iter().any(|k| {
                val.get(*k)
                    .and_then(|v| v.as_object())
                    .map(|o| !o.is_empty())
                    .unwrap_or(false)
            });
            if !has_deps {
                return false;
            }
            let nm_exists = self.repo_root.join(rel_dir).join("node_modules").exists()
                || base_lower.join(rel_dir).join("node_modules").exists()
                || upper.join(rel_dir).join("node_modules").exists();
            !nm_exists
        };
        for root in [&self.repo_root, base_lower, upper] {
            if !root.is_dir() {
                continue;
            }
            for entry in WalkDir::new(root)
                .min_depth(2)
                .max_depth(3)
                .into_iter()
                .flatten()
            {
                if !entry.file_type().is_file() || entry.file_name() != "package.json" {
                    continue;
                }
                let p = entry.path();
                if p.components().any(|c| {
                    matches!(
                        c.as_os_str().to_str(),
                        Some("node_modules" | ".git" | ".vepo" | "target" | "dist")
                    )
                }) {
                    continue;
                }
                if let Some(parent) = p.parent() {
                    if let Ok(rel_dir) = parent.strip_prefix(root) {
                        if check_pkg(p, rel_dir) {
                            return true;
                        }
                    }
                }
            }
        }
        false
    }
}

fn set_deterministic_mtime(path: &Path, content: &[u8]) {
    let h = blake3::hash(content);
    let b = h.as_bytes();
    let secs =
        1_700_000_000u64 + (u64::from_le_bytes([b[0], b[1], b[2], b[3], 0, 0, 0, 0]) % 100_000_000);
    let nanos = u32::from_le_bytes([b[4], b[5], b[6], b[7]]) % 1_000_000_000;
    let t = SystemTime::UNIX_EPOCH + Duration::new(secs, nanos);
    if let Ok(f) = fs::OpenOptions::new().write(true).open(path) {
        let _ = f.set_modified(t);
    }
}

impl Projector for LinuxOverlayProjector {
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        let t0 = Instant::now();
        crate::MacWarmSkeletonProjector::check_external_deps(view)?;
        let seq = OVERLAY_COUNTER.fetch_add(1, Ordering::Relaxed);
        let run_id = format!("ovl-{}-{seq}", std::process::id());
        // Always place upper/work/base_lower OUTSIDE repo_root lowerdir (required by Linux overlayfs!)
        let base_tmp = std::env::temp_dir().join("vepo-overlays").join(run_id);
        let upper = base_tmp.join("upper");
        let work = base_tmp.join("work");
        let base_lower = base_tmp.join("base_lower");
        fs::create_dir_all(&upper)?;
        fs::create_dir_all(&work)?;

        let mut applied_paths = Vec::new();
        let mut deleted_paths = Vec::new();
        let mut intent_added_paths = Vec::new();
        let mut touched_set = HashSet::new();
        let use_git_base = self.base_oid.len() == 40;
        for raw_rel in view.touched_paths() {
            let rel = validate_rel_path(&raw_rel)?;
            touched_set.insert(rel.clone());
            let dst = upper.join(&rel);
            if let Some(sym_target) = view.symlink_target(&rel) {
                if let Some(parent) = dst.parent() {
                    fs::create_dir_all(parent)?;
                }
                #[cfg(unix)]
                std::os::unix::fs::symlink(&sym_target, &dst)?;
                #[cfg(not(unix))]
                fs::write(&dst, sym_target.as_bytes())?;
                if use_git_base
                    && vepo_direct::read_file_from_git_oid(&self.repo_root, &self.base_oid, &rel)
                        .ok()
                        .flatten()
                        .is_none()
                {
                    intent_added_paths.push(rel.clone());
                }
                applied_paths.push(rel);
            } else if let Some((bytes, executable)) = view.read_file(&rel)? {
                if let Some(parent) = dst.parent() {
                    fs::create_dir_all(parent)?;
                }
                fs::write(&dst, &bytes)?;
                #[cfg(unix)]
                if executable {
                    use std::os::unix::fs::PermissionsExt;
                    let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                }
                set_deterministic_mtime(&dst, &bytes);
                if use_git_base
                    && vepo_direct::read_file_from_git_oid(&self.repo_root, &self.base_oid, &rel)
                        .ok()
                        .flatten()
                        .is_none()
                {
                    intent_added_paths.push(rel.clone());
                }
                applied_paths.push(rel);
            } else {
                deleted_paths.push(rel);
            }
        }

        let (mut has_base_lower, base_whiteouts) =
            self.populate_base_lower(&base_lower, &touched_set, opts)?;
        let mut need_runtime_intent_add = !intent_added_paths.is_empty();
        if need_runtime_intent_add
            && self.prepare_cached_intent_index(&base_lower, &upper, &intent_added_paths)
        {
            has_base_lower = true;
            need_runtime_intent_add = false;
        }
        if !has_base_lower && base_lower.exists() {
            let _ = fs::remove_dir_all(&base_lower);
        }
        if need_runtime_intent_add {
            fs::write(
                base_tmp.join("intent_added.txt"),
                intent_added_paths.join("\n"),
            )?;
        }
        if !base_whiteouts.is_empty() {
            fs::write(
                base_tmp.join("base_whiteouts.txt"),
                base_whiteouts.join("\n"),
            )?;
        }
        if let Some(ref setup_cmd) = opts.setup_cmd {
            if self.has_missing_workspace_node_modules(&base_lower, &upper) {
                fs::write(base_tmp.join("setup_cmd.txt"), setup_cmd)?;
            }
        }

        let (slot_index, slot_lock) = acquire_linux_slot(&self.repo_root)?;
        let rendered_env = opts.virtual_env_file.clone().or_else(|| {
            vepo_core::VepoConfig::render_env_map(
                &opts.env_templates,
                slot_index,
                opts.delta_name.as_deref().unwrap_or("delta"),
            )
        });
        if let Some(env_content) = &rendered_env {
            fs::write(upper.join(".env"), env_content)?;
            applied_paths.push(".env".to_string());
        }
        Ok(MountedCheckout {
            mount_path: self.repo_root.clone(),
            canonical_path: self.repo_root.clone(),
            applied_paths,
            deleted_paths,
            pre_snapshot: BTreeMap::new(),
            upper_dir: Some(upper),
            work_dir: Some(work),
            cold_ms: 0,
            mount_ms: t0.elapsed().as_millis(),
            warmth: vepo_core::events::RunWarmth::Unknown,
            slot_index,
            readonly_slot: false,
            slot_lock: Some(slot_lock),
            captured_changed_paths: std::sync::Arc::new(std::sync::Mutex::new(None)),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
            no_sandbox: opts.no_sandbox,
            direct_seatbelt: false,
        })
    }

    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        readonly_paths: &[String],
    ) -> Result<ExecReport, ProjectError> {
        let t0 = Instant::now();
        let upper = checkout
            .upper_dir
            .as_ref()
            .ok_or_else(|| ProjectError::Backend("missing upper_dir".into()))?;
        let work = checkout
            .work_dir
            .as_ref()
            .ok_or_else(|| ProjectError::Backend("missing work_dir".into()))?;
        let base_tmp = upper.parent();
        let base_lower = base_tmp.map(|p| p.join("base_lower"));
        let lowerdir_spec = match &base_lower {
            Some(bl) if bl.is_dir() => format!(
                "{}:{}",
                shell_escape(&bl.to_string_lossy()),
                shell_escape(&self.repo_root.to_string_lossy())
            ),
            _ => shell_escape(&self.repo_root.to_string_lossy()),
        };

        let mut setup = format!(
            "mount -t overlay overlay -o lowerdir={lower},upperdir={upper},workdir={work} {repo} && cd {repo}",
            lower = lowerdir_spec,
            repo = shell_escape(&self.repo_root.to_string_lossy()),
            upper = shell_escape(&upper.to_string_lossy()),
            work = shell_escape(&work.to_string_lossy()),
        );
        if self.isolate_network || checkout.net_isolate {
            setup = format!("ip link set lo up 2>/dev/null || true; {setup}");
        }

        // Materialize DeleteFile ops AND post-base host whiteouts inside the mounted overlay!
        for del in &checkout.deleted_paths {
            let clean = validate_rel_path(del)?;
            setup.push_str(&format!(" && rm -f {}", shell_escape(&clean)));
        }
        if let Some(bt) = base_tmp {
            if let Ok(raw) = fs::read_to_string(bt.join("base_whiteouts.txt")) {
                for line in raw.lines().map(str::trim).filter(|l| !l.is_empty()) {
                    let clean = validate_rel_path(line)?;
                    setup.push_str(&format!(" && rm -rf {}", shell_escape(&clean)));
                }
            }
            if let Ok(raw) = fs::read_to_string(bt.join("intent_added.txt")) {
                let mut add_args = String::new();
                for line in raw.lines().map(str::trim).filter(|l| !l.is_empty()) {
                    let clean = validate_rel_path(line)?;
                    add_args.push(' ');
                    add_args.push_str(&shell_escape(&clean));
                }
                if !add_args.is_empty() {
                    setup.push_str(&format!(
                        " && (git add --intent-to-add --{add_args} >/dev/null 2>&1 || true)"
                    ));
                }
            }
        }

        // Run project `setup_cmd` inside the overlay if a workspace package is missing `node_modules`.
        if let Some(bt) = base_tmp {
            if let Ok(setup_cmd) = fs::read_to_string(bt.join("setup_cmd.txt")) {
                let trimmed = setup_cmd.trim();
                if !trimmed.is_empty() {
                    setup.push_str(&format!(" && sh -c {}", shell_escape(trimmed)));
                }
            }
        }

        setup.push_str(&readonly_mounts(readonly_paths)?);

        let shell_cmd = format!("{setup} && exec \"$@\"");

        let mut cmd = if self.use_sudo {
            let mut c = Command::new("sudo");
            c.arg("unshare");
            c
        } else {
            Command::new("unshare")
        };

        if !self.use_sudo {
            cmd.arg("-r");
        }
        cmd.arg("-m");
        if self.isolate_network || checkout.net_isolate {
            cmd.arg("-n");
        }
        cmd.arg("sh")
            .arg("-c")
            .arg(&shell_cmd)
            .arg("--")
            .arg(program)
            .args(args);

        for (k, v) in extra_env {
            cmd.env(k, v);
        }

        let t_exec = Instant::now();
        let output = crate::run_command_exec(&mut cmd, checkout.stream_output, checkout.pty)?;
        let exec_us = t_exec.elapsed().as_micros() as u64;
        Ok(ExecReport {
            exit_code: output.status.code().unwrap_or(-1),
            stdout: String::from_utf8_lossy(&output.stdout).to_string(),
            stderr: String::from_utf8_lossy(&output.stderr).to_string(),
            duration_ms: t0.elapsed().as_millis(),
            duration_us: exec_us,
        })
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        let Some(upper) = &checkout.upper_dir else {
            return Ok(RawWriteSet {
                writes: Vec::new(),
                ignored_artifacts: Vec::new(),
            });
        };

        let base_whiteouts: HashSet<String> = upper
            .parent()
            .and_then(|bt| fs::read_to_string(bt.join("base_whiteouts.txt")).ok())
            .map(|raw| {
                raw.lines()
                    .map(str::trim)
                    .filter(|l| !l.is_empty())
                    .map(str::to_string)
                    .collect()
            })
            .unwrap_or_default();

        let mut writes = Vec::new();
        for entry in WalkDir::new(upper).into_iter().flatten() {
            let p = entry.path();
            if p == upper {
                continue;
            }
            let Ok(rel) = p.strip_prefix(upper) else {
                continue;
            };
            let rel_str = rel.to_string_lossy().replace('\\', "/");
            if rel_str == ".git"
                || rel_str.starts_with(".git/")
                || rel_str == ".vepo"
                || rel_str.starts_with(".vepo/")
            {
                continue;
            }

            #[cfg(unix)]
            {
                use std::os::unix::fs::{FileTypeExt, MetadataExt, PermissionsExt};
                if let Ok(meta) = fs::symlink_metadata(p) {
                    if meta.file_type().is_char_device() && meta.rdev() == 0 {
                        if base_whiteouts.contains(&rel_str) {
                            continue;
                        }
                        writes.push(RawWrite {
                            path: rel_str,
                            content: None,
                            executable: false,
                            symlink_target: None,
                        });
                        continue;
                    }
                    if meta.file_type().is_symlink() {
                        if let Ok(target) = fs::read_link(p) {
                            writes.push(RawWrite {
                                path: rel_str,
                                content: None,
                                executable: false,
                                symlink_target: Some(target.to_string_lossy().to_string()),
                            });
                        }
                        continue;
                    }
                    if meta.file_type().is_file() {
                        let bytes = fs::read(p)?;
                        let executable = meta.permissions().mode() & 0o111 != 0;
                        writes.push(RawWrite {
                            path: rel_str,
                            content: Some(bytes),
                            executable,
                            symlink_target: None,
                        });
                    }
                }
            }
        }

        Ok(RawWriteSet {
            writes,
            ignored_artifacts: Vec::new(),
        })
    }

    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError> {
        if let Some(upper) = checkout.upper_dir {
            if let Some(parent) = upper.parent() {
                let _ = fs::remove_dir_all(parent);
            }
        }
        Ok(())
    }
}

// Resolve the path inside the projection. A missing path or symlink is
// ambiguous, so stop before the user's command instead of skipping the rule.
fn readonly_mounts(paths: &[String]) -> Result<String, ProjectError> {
    let mut setup = String::new();
    for path in paths {
        let rel = validate_rel_path(path)?;
        let esc = shell_escape(&format!("./{rel}"));
        setup.push_str(&format!(
            r#" && {{ [ -e {esc} ] && [ "$(realpath -e {esc})" = "$(pwd -P)/"{clean} ] || {{ echo 'vepo: --readonly requires an existing path without symlinks' >&2; exit 1; }}; }} && mount --bind {esc} {esc} && mount -o remount,ro,bind {esc}"#,
            clean = shell_escape(&rel),
        ));
    }
    Ok(setup)
}

/// Apply the same path rules in a private mount namespace for both
/// directory-backed runs and commands dispatched to a live lease.
#[cfg(target_os = "linux")]
pub fn directory_command(
    program: &str,
    args: &[String],
    paths: &[String],
) -> Result<Command, ProjectError> {
    if paths.is_empty() {
        let mut cmd = Command::new(program);
        cmd.args(args);
        return Ok(cmd);
    }
    let mut cmd = Command::new("unshare");
    cmd.args(["-r", "-m", "sh", "-c"])
        .arg(format!(r#"true{} && exec "$@""#, readonly_mounts(paths)?))
        .arg("--")
        .arg(program)
        .args(args);
    Ok(cmd)
}

pub(crate) fn shell_escape(s: &str) -> String {
    format!("'{}'", s.replace('\'', "'\\''"))
}

fn acquire_linux_slot(repo_root: &Path) -> Result<(usize, std::sync::Arc<fs::File>), ProjectError> {
    let repo_hash = &blake3::hash(repo_root.to_string_lossy().as_bytes()).to_hex()[..16];
    let slots_dir = std::env::temp_dir()
        .join("vepo-linux-slots")
        .join(repo_hash);
    fs::create_dir_all(&slots_dir)?;
    for idx in 0..64 {
        let lock_path = slots_dir.join(format!("slot-{idx}.lock"));
        let file = fs::OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&lock_path)?;
        #[cfg(unix)]
        let acquired = {
            use std::os::unix::io::AsRawFd;
            unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) == 0 }
        };
        #[cfg(not(unix))]
        let acquired = true;
        if acquired {
            return Ok((idx, std::sync::Arc::new(file)));
        }
    }
    Err(ProjectError::Backend(
        "all 64 Linux overlay slots are currently busy".into(),
    ))
}

fn ensure_private_cache_dir(cache_dir: &Path) -> bool {
    if let Some(parent) = cache_dir.parent() {
        let _ = fs::create_dir_all(parent);
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::{DirBuilderExt, MetadataExt, PermissionsExt};
        let _ = fs::DirBuilder::new()
            .mode(0o700)
            .recursive(false)
            .create(cache_dir);
        let Ok(meta) = fs::symlink_metadata(cache_dir) else {
            return false;
        };
        if !meta.file_type().is_dir() {
            return false;
        }
        let euid = unsafe { libc::geteuid() };
        if meta.uid() != euid {
            return false;
        }
        if meta.permissions().mode() & 0o077 != 0 {
            if fs::set_permissions(cache_dir, fs::Permissions::from_mode(0o700)).is_err() {
                return false;
            }
            let Ok(rechecked) = fs::symlink_metadata(cache_dir) else {
                return false;
            };
            if !rechecked.file_type().is_dir()
                || rechecked.uid() != euid
                || rechecked.permissions().mode() & 0o077 != 0
            {
                return false;
            }
        }
        true
    }
    #[cfg(not(unix))]
    {
        fs::create_dir_all(cache_dir).is_ok()
    }
}

fn any_path_git_ignored(repo_root: &Path, paths: &[&str]) -> bool {
    use std::io::Write;
    let Ok(mut child) = crate::slot_head::git_command()
        .arg("-C")
        .arg(repo_root)
        .args(["check-ignore", "-z", "--stdin"])
        .stdin(std::process::Stdio::piped())
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .spawn()
    else {
        return true;
    };
    if let Some(mut stdin) = child.stdin.take() {
        for p in paths {
            let _ = stdin.write_all(p.as_bytes());
            let _ = stdin.write_all(&[0]);
        }
    }
    let Ok(status) = child.wait() else {
        return true;
    };
    // `git check-ignore` exits 0 if at least one path is ignored, 1 if none are ignored,
    // and 128 on fatal error (fail closed -> fall back to in-overlay git add).
    status.code() != Some(1)
}

fn prune_overlay_index_cache(cache_dir: &Path, max_entries: usize, keep_path: &Path) {
    let Ok(rd) = fs::read_dir(cache_dir) else {
        return;
    };
    let mut entries: Vec<(std::time::SystemTime, PathBuf)> = rd
        .flatten()
        .filter_map(|e| {
            let p = e.path();
            if p == keep_path || p.extension().and_then(|s| s.to_str()) != Some("index") {
                return None;
            }
            let mtime = e
                .metadata()
                .ok()
                .and_then(|m| m.modified().ok())
                .unwrap_or(std::time::UNIX_EPOCH);
            Some((mtime, p))
        })
        .collect();
    if entries.len() < max_entries {
        return;
    }
    entries.sort_by_key(|(mtime, _)| *mtime);
    let to_remove = entries.len() + 1 - max_entries;
    for (_, path) in entries.into_iter().take(to_remove) {
        let _ = fs::remove_file(path);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    fn git(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(args)
            .output()
            .expect("git command failed");
        assert!(
            out.status.success(),
            "git {:?} failed: {}",
            args,
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    }

    #[test]
    fn cached_intent_index_reuses_inode_and_invalidates_on_host_index_change() {
        let repo = TempDir::new().unwrap();
        let cache = TempDir::new().unwrap();
        let cache_dir = cache.path().join("index-cache");
        git(repo.path(), &["init"]);
        git(repo.path(), &["config", "user.email", "t@e.com"]);
        git(repo.path(), &["config", "user.name", "t"]);
        fs::write(repo.path().join("tracked.txt"), "hello\n").unwrap();
        git(repo.path(), &["add", "."]);
        git(repo.path(), &["commit", "-m", "init"]);
        let head = git(repo.path(), &["rev-parse", "HEAD"]);

        let proj = LinuxOverlayProjector::new(repo.path().to_path_buf(), head, false, false);

        let upper = TempDir::new().unwrap();
        fs::write(upper.path().join("new-delta.txt"), "delta content\n").unwrap();
        let paths = vec!["new-delta.txt".to_string()];

        let lower1 = TempDir::new().unwrap();
        assert!(proj.prepare_cached_intent_index_in(
            lower1.path(),
            upper.path(),
            &paths,
            &cache_dir
        ));
        let idx1 = lower1.path().join(".git/index");
        assert!(idx1.is_file());

        // Verify git sees `new-delta.txt` as intent-to-add in the generated index.
        let ls = Command::new("git")
            .arg("--git-dir")
            .arg(repo.path().join(".git"))
            .args(["ls-files", "--stage", "--", "new-delta.txt"])
            .env("GIT_INDEX_FILE", &idx1)
            .output()
            .unwrap();
        assert!(ls.status.success());
        let stdout = String::from_utf8_lossy(&ls.stdout);
        assert!(
            stdout.contains("new-delta.txt"),
            "expected intent-to-add entry in cached index, got: {stdout}"
        );

        // Second call with unchanged host index must hard-link the exact same cached inode.
        let lower2 = TempDir::new().unwrap();
        assert!(proj.prepare_cached_intent_index_in(
            lower2.path(),
            upper.path(),
            &paths,
            &cache_dir
        ));
        let idx2 = lower2.path().join(".git/index");
        #[cfg(unix)]
        {
            use std::os::unix::fs::{MetadataExt, PermissionsExt};
            let m1 = fs::metadata(&idx1).unwrap();
            let m2 = fs::metadata(&idx2).unwrap();
            assert_eq!(
                m1.ino(),
                m2.ino(),
                "expected warm cache hit to hard-link same inode"
            );
            assert_eq!(
                m1.permissions().mode() & 0o777,
                0o400,
                "cached index must be 0400"
            );
            let cm = fs::symlink_metadata(&cache_dir).unwrap();
            assert_eq!(
                cm.permissions().mode() & 0o777,
                0o700,
                "cache dir must be 0700"
            );
        }

        // Mutating host `.git/index` must invalidate the cache key and produce a fresh inode.
        fs::write(repo.path().join("second.txt"), "v2\n").unwrap();
        git(repo.path(), &["add", "second.txt"]);
        let lower3 = TempDir::new().unwrap();
        assert!(proj.prepare_cached_intent_index_in(
            lower3.path(),
            upper.path(),
            &paths,
            &cache_dir
        ));
        let idx3 = lower3.path().join(".git/index");
        #[cfg(unix)]
        {
            use std::os::unix::fs::MetadataExt;
            let ino1 = fs::metadata(&idx1).unwrap().ino();
            let ino3 = fs::metadata(&idx3).unwrap().ino();
            assert_ne!(
                ino1, ino3,
                "host index change must invalidate cached overlay index"
            );
        }
    }

    #[test]
    fn cached_intent_index_falls_back_for_gitignored_paths() {
        let repo = TempDir::new().unwrap();
        let cache = TempDir::new().unwrap();
        let cache_dir = cache.path().join("index-cache");
        git(repo.path(), &["init"]);
        git(repo.path(), &["config", "user.email", "t@e.com"]);
        git(repo.path(), &["config", "user.name", "t"]);
        fs::write(repo.path().join(".gitignore"), "*.generated.ts\n").unwrap();
        git(repo.path(), &["add", ".gitignore"]);
        git(repo.path(), &["commit", "-m", "init"]);
        let head = git(repo.path(), &["rev-parse", "HEAD"]);

        let proj = LinuxOverlayProjector::new(repo.path().to_path_buf(), head, false, false);
        let upper = TempDir::new().unwrap();
        fs::write(upper.path().join("schema.generated.ts"), "export {};\n").unwrap();
        let lower = TempDir::new().unwrap();

        assert!(
            !proj.prepare_cached_intent_index_in(
                lower.path(),
                upper.path(),
                &["schema.generated.ts".to_string()],
                &cache_dir
            ),
            "ignored path must fall back instead of populating cached index"
        );
    }
}
