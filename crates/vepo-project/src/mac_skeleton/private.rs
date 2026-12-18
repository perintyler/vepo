//! Install Git and Delta inputs into vacant roots. Jobs own a temporary
//! directory. A live owner retains the numbered lock through release.
use super::*;
use crate::reconcile::native::{working, Base, Leaf};
use crate::RunOutcome;
use vepo_core::{Delta, VepoStore};

type Result<T> = std::result::Result<T, ProjectError>;

#[derive(Clone, Copy, PartialEq, Eq)]
enum Use {
    Diagnostic,
    Build,
    Lease,
}

struct Job<'a> {
    native: &'a MacWarmSkeletonProjector,
    delta: &'a Delta,
    store: &'a VepoStore,
    root: &'a Path,
    purpose: Use,
    // One mount per private job. Keep only the entries installed outside
    // Git + Delta so comparisons can distinguish code from local inputs.
    auxiliary: std::sync::OnceLock<BTreeMap<String, Entry>>,
}

/// A diagnostic has no artifact input or output. Ordinary capture-off builds
/// can still hand generated files to the next build of the named Delta.
pub enum PrivateUse<'a> {
    Diagnostic,
    Build(Option<&'a str>),
}

pub fn run_private_checkout(
    store: &VepoStore,
    repo: &Path,
    delta: &Delta,
    purpose: PrivateUse<'_>,
    program: &str,
    args: &[String],
    opts: &MountOpts,
) -> Result<RunOutcome> {
    if delta.has_conflicts() || !is_full_git_oid(&delta.base.git_oid) {
        return Err(ProjectError::Backend(
            "private execution requires a resolved Git candidate".into(),
        ));
    }
    // Leave room for child Unix sockets inside the owner's temporary directory.
    let prefix = match purpose {
        PrivateUse::Diagnostic => "vj-",
        PrivateUse::Build(_) => "vepo-job-",
    };
    let root = tempfile::Builder::new().prefix(prefix).tempdir()?;
    let job = Job {
        native: &MacWarmSkeletonProjector::new(repo, &delta.base.git_oid),
        delta,
        store,
        root: root.path(),
        auxiliary: Default::default(),
        purpose: match purpose {
            PrivateUse::Diagnostic => Use::Diagnostic,
            PrivateUse::Build(_) => Use::Build,
        },
    };
    let mut opts = opts.clone();
    let name = match purpose {
        PrivateUse::Diagnostic => {
            // Keep private diagnostics self-contained even after an owner crash.
            opts.manifest_path
                .get_or_insert_with(|| job.root.join("manifest.json"));
            opts.keep_artifacts = false;
            opts.artifact_overlay_dir = None;
            None
        }
        PrivateUse::Build(name) => name,
    };
    let mut env = BTreeMap::new();
    if job.purpose == Use::Diagnostic {
        // Scratch files must not outlive this check or enter its source tree.
        let scratch = job.root.join("t");
        fs::create_dir(&scratch)?;
        for key in ["TMPDIR", "TMP", "TEMP"] {
            env.insert(key.into(), scratch.display().to_string());
        }
        for key in [
            "CARGO_TARGET_DIR",
            "GOCACHE",
            "CCACHE_DIR",
            "GRADLE_USER_HOME",
            "PYTHONPYCACHEPREFIX",
        ] {
            env.insert(key.into(), job.root.join(key).display().to_string());
        }
    }
    let outcome = crate::run_in_virtual_checkout(
        &job, store, repo, delta, name, program, args, &env, &opts, false,
    );
    let path = job.root.display().to_string();
    if let Err(e) = root.close() {
        return Err(ProjectError::Backend(format!(
            "private checkout cleanup failed at {path}: {e}"
        )));
    }
    outcome
}

fn git(root: &Path, args: &[&str]) -> Result<Vec<u8>> {
    let out = crate::slot_head::git_command()
        .current_dir(root)
        .env("GIT_NO_REPLACE_OBJECTS", "1")
        .env("GIT_LITERAL_PATHSPECS", "1")
        .args(args)
        .output()?;
    if !out.status.success() {
        return Err(ProjectError::Backend(format!(
            "private Git {}: {}",
            args[0],
            String::from_utf8_lossy(&out.stderr)
        )));
    }
    Ok(out.stdout)
}

// Create ancestors one component at a time. A link or file in the way
// cannot redirect writes through it, including a case-folded alias.
pub(crate) fn destination(root: &Path, rel: &str) -> Result<PathBuf> {
    let path = validate_rel_path(rel)?;
    if path != rel || vepo_core::is_slot_marker_path(&path) {
        return Err(ProjectError::Backend(format!(
            "invalid private path {rel:?}"
        )));
    }
    let mut dir = root.to_owned();
    for part in Path::new(rel).parent().unwrap().components() {
        dir.push(part);
        match fs::create_dir(&dir) {
            Ok(()) => (),
            Err(e)
                if e.kind() == std::io::ErrorKind::AlreadyExists
                    && dir.symlink_metadata()?.is_dir() => {}
            Err(e) => return Err(e.into()),
        }
    }
    Ok(root.join(rel))
}

impl Job<'_> {
    fn project(&self, root: &Path, opts: &MountOpts) -> Result<BTreeMap<String, Entry>> {
        let oid = &self.delta.base.git_oid;
        let repo = gix::open_opts(&self.native.repo_root, gix::open::Options::isolated())
            .map_err(|e| ProjectError::Backend(e.to_string()))?;
        let base = Base::open(&repo, oid, self.store.cas())?;
        crate::git_lower::init_detached_git(
            &root.join(".git"),
            &repo.common_dir().join("objects"),
            oid,
        )?;
        if self.purpose == Use::Lease {
            // Keep local authorship without importing host worktree paths,
            // filters, hooks or index settings into the private repository.
            for key in ["user.name", "user.email"] {
                let value = crate::slot_head::git_command()
                    .current_dir(&self.native.repo_root)
                    .args(["config", "--local", "--get", key])
                    .output()?;
                if value.status.success() {
                    let text = std::str::from_utf8(&value.stdout)
                        .map_err(|_| ProjectError::Backend(format!("non-UTF-8 Git {key}")))?;
                    git(
                        root,
                        &["config", "--local", key, text.trim_end_matches('\n')],
                    )?;
                } else if value.status.code() != Some(1) {
                    return Err(ProjectError::Backend(format!("cannot read Git {key}")));
                }
            }
        }
        git(root, &["read-tree", "HEAD"])?;
        // Enumerate the commit, independent of index stat or sparse-checkout state.
        let listed = git(root, &["ls-tree", "-r", "-z", oid])?;
        let mut paths = BTreeMap::<String, Vec<_>>::new();
        for raw in listed.split(|b| *b == 0).filter(|s| !s.is_empty()) {
            let row = std::str::from_utf8(raw)
                .map_err(|_| ProjectError::Backend("non-UTF-8 Git path".into()))?;
            let (metadata, name) = row
                .split_once('\t')
                .ok_or_else(|| ProjectError::Backend("invalid Git tree record".into()))?;
            // Like an uninitialized Git checkout, a build retains the gitlink
            // in its index with an empty directory. Never copy a host submodule.
            if metadata.starts_with("160000 ") {
                if self.purpose == Use::Diagnostic
                    || self
                        .delta
                        .ops
                        .iter()
                        .any(|op| Path::new(&op.path).starts_with(name))
                {
                    return Err(ProjectError::Backend(format!(
                        "PRIVATE_EXECUTION_UNAVAILABLE: unresolved submodule {name}"
                    )));
                }
                fs::create_dir(destination(root, name)?)?;
                continue;
            }
            paths.insert(name.to_owned(), Vec::new());
        }
        let mut added = BTreeSet::new();
        for op in &self.delta.ops {
            if !paths.contains_key(&op.path) {
                added.insert(op.path.clone());
            }
            paths.entry(op.path.clone()).or_default().push(op.clone());
        }
        let mut expected = BTreeMap::new();
        let progress = crate::StartupProgress::new(opts.startup_progress_path.clone());
        let gate = copy_gate();
        let total = paths.len() as u64;
        progress.phase("project-source");
        for (i, (path, ops)) in paths.into_iter().enumerate() {
            if let Some(gate) = &gate {
                wait_for_copy(gate, i as u64 + 1);
            }
            progress.tick("project-source", i as u64, total);
            let leaf = base.project(&path, &ops)?;
            if !matches!(leaf, Leaf::Absent) {
                crate::reconcile::native::create(&leaf, &destination(root, &path)?, false)?;
            } else {
                added.remove(&path);
            }
            expected.insert(path, leaf.entry());
        }
        for batch in added
            .iter()
            .map(String::as_str)
            .collect::<Vec<_>>()
            .chunks(128)
        {
            let mut args = vec!["add", "--intent-to-add", "--force", "--"];
            args.extend_from_slice(batch);
            git(root, &args)?;
        }
        if !added.is_empty() && self.purpose == Use::Lease {
            fs::write(
                root.join(".vepo-slot-intent-added"),
                added.into_iter().collect::<Vec<_>>().join("\n"),
            )?;
        }
        Ok(expected)
    }

    fn prepare(
        &self,
        root: &Path,
        view: &VirtualView<'_>,
        opts: &MountOpts,
        index: usize,
        expected: &mut BTreeMap<String, Entry>,
    ) -> Result<()> {
        let source = |rel: &str| {
            expected.contains_key(rel)
                || Path::new(rel)
                    .ancestors()
                    .skip(1)
                    .any(|p| expected.contains_key(p.to_str().unwrap()))
                || expected
                    .range(format!("{rel}/")..)
                    .next()
                    .is_some_and(|(p, _)| p.starts_with(&format!("{rel}/")))
        };
        let mut extras = BTreeMap::new();
        let touched = view.touched_paths().into_iter().collect();
        let sync = if self.purpose == Use::Diagnostic && opts.sync_files.is_empty() {
            Vec::new()
        } else {
            self.native.sync_paths(&opts.sync_files, &touched)
        };
        let mut overrides = BTreeSet::new();
        for path in sync {
            // Explicit live Slot overlays belong to the owner. They never
            // override a Delta edit or deletion, or a diagnostic input.
            if self.purpose == Use::Lease
                && !opts.sync_files.is_empty()
                && !touched.contains(&path)
                && matches!(expected.get(&path), Some(Entry::File { .. }))
                && self.native.repo_root.join(&path).is_file()
            {
                overrides.insert(path.clone());
                extras.insert(path.clone(), self.native.repo_root.join(path));
                continue;
            }
            if !source(&path) && self.native.repo_root.join(&path).is_file() {
                extras.insert(path.clone(), self.native.repo_root.join(path));
            }
        }
        if let Some(art) = &opts.artifact_overlay_dir {
            for entry in WalkDir::new(art) {
                let entry = entry.map_err(std::io::Error::from)?;
                if !entry.file_type().is_file() {
                    continue;
                }
                let Some(path) = entry.path().strip_prefix(art).unwrap().to_str() else {
                    continue;
                };
                if !source(path) {
                    extras
                        .entry(path.to_owned())
                        .or_insert_with(|| entry.into_path());
                }
            }
        }
        let rendered = opts.virtual_env_file.clone().or_else(|| {
            vepo_core::VepoConfig::render_env_map(
                &opts.env_templates,
                index,
                opts.delta_name.as_deref().unwrap_or("delta"),
            )
        });
        let env_free = !source(".env");
        crate::python_venv::isolate_slot_venvs_filtered(&self.native.repo_root, root, source)?;
        let mut auxiliary = BTreeMap::new();
        for (path, from) in extras {
            let dst = destination(root, &path)?;
            let bytes = fs::read(from)?;
            if overrides.contains(&path) {
                fs::remove_file(&dst)?;
            }
            let leaf = Leaf::File(bytes, false);
            crate::reconcile::native::create(&leaf, &dst, false)?;
            auxiliary.insert(path, leaf.entry());
        }
        if let Some(rendered) = rendered.filter(|_| env_free) {
            let path = root.join(".env");
            let merged = if auxiliary.contains_key(".env") {
                merge_env_content(&fs::read_to_string(&path)?, &rendered)
            } else {
                rendered
            };
            fs::write(path, &merged)?;
            auxiliary.insert(
                ".env".into(),
                Leaf::File(merged.into_bytes(), false).entry(),
            );
        }
        if self.purpose == Use::Diagnostic {
            let _ = self.auxiliary.set(auxiliary.clone());
        }
        expected.extend(auxiliary);
        let mut deps = opts.clone();
        // Even a diagnostic child can write packages. Never use a host-linked
        // pnpm projection as a substitute for an owned dependency directory.
        deps.writable_deps = true;
        deps.install_diverged_deps = opts.install_diverged_deps || !opts.writable_deps;
        self.native.sync_slot_deps(root, view, &deps)?;
        Ok(())
    }
}

impl MacWarmSkeletonProjector {
    /// Preserve the numbered lock and journal layout. Never adopt an existing
    /// directory, even if its previous daemon reported a successful close.
    pub fn mount_fresh_lease(
        &self,
        store: &VepoStore,
        delta: &Delta,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout> {
        if delta.has_conflicts() || !is_full_git_oid(&delta.base.git_oid) {
            return Err(ProjectError::Backend(
                "Slot needs a resolved Git candidate".into(),
            ));
        }
        Self::check_external_deps(view)?;
        self.prepare_pool()?;
        for index in 0..64 {
            let root = self.pool_root.join(format!("slot-{index}"));
            let lock = Arc::new(
                OpenOptions::new()
                    .create(true)
                    .read(true)
                    .write(true)
                    .truncate(false)
                    .open(root.with_extension("lock"))?,
            );
            if !try_flock_exclusive(&lock) || root.try_exists()? || !slot_available(&root) {
                continue;
            }
            fs::create_dir(&root)?;
            let job = Job {
                native: self,
                store,
                delta,
                root: &root,
                auxiliary: Default::default(),
                purpose: Use::Lease,
            };
            let result = (|| {
                fs::write(root.join(".vepo-slot-dirty"), b"lease")?;
                let checkout = job.install(
                    root.clone(),
                    index,
                    lock.clone(),
                    view,
                    opts,
                    Instant::now(),
                )?;
                fs::write(root.join(".vepo-skeleton-ready"), &delta.base.git_oid)?;
                fs::create_dir(root.join(".git/vepo-cache"))?;
                Ok(checkout)
            })();
            if result.is_err() {
                // No client has been given this path yet.
                remove_dir_all_one_fs(&root)?;
            }
            return result;
        }
        Err(ProjectError::Backend(
            "no vacant Slot in pool. Inspect held directories before freeing space".into(),
        ))
    }
}

impl Job<'_> {
    fn install(
        &self,
        root: PathBuf,
        index: usize,
        lock: Arc<File>,
        view: &VirtualView<'_>,
        opts: &MountOpts,
        start: Instant,
    ) -> Result<MountedCheckout> {
        let mut expected = self.project(&root, opts)?;
        self.prepare(&root, view, opts, index, &mut expected)?;
        if self.purpose == Use::Lease {
            pool::verify(&root, &expected)?;
            expected.clear();
        } else if self.purpose != Use::Diagnostic {
            self.native.seed_cargo_target_dir(index);
        }
        Ok(MountedCheckout {
            mount_path: root,
            canonical_path: self.native.repo_root.clone(),
            applied_paths: view.touched_paths(),
            deleted_paths: Vec::new(),
            pre_snapshot: expected,
            upper_dir: None,
            work_dir: None,
            cold_ms: 0,
            mount_ms: start.elapsed().as_millis(),
            warmth: vepo_core::events::RunWarmth::Cold,
            slot_index: index,
            readonly_slot: false,
            slot_lock: Some(lock),
            captured_changed_paths: Default::default(),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
            no_sandbox: opts.no_sandbox,
            direct_seatbelt: opts.direct_seatbelt,
        })
    }
}

impl Projector for Job<'_> {
    fn execution_site(&self) -> crate::execution::ExecutionSite {
        crate::execution::ExecutionSite::NativeDirectory
    }

    fn mount(&self, view: &VirtualView<'_>, opts: &MountOpts) -> Result<MountedCheckout> {
        let start = Instant::now();
        MacWarmSkeletonProjector::check_external_deps(view)?;
        let (index, _, lock) = self.native.acquire_slot(&Default::default())?;
        let root = self.root.join("tree");
        fs::create_dir(&root)?;
        self.install(root, index, lock, view, opts, start)
    }

    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        env: &BTreeMap<String, String>,
        readonly: &[String],
    ) -> Result<ExecReport> {
        // After setup, services and hooks, in the actual native command directory.
        let mut actual = MacWarmSkeletonProjector::snapshot_source_tree(&checkout.mount_path)?;
        for (path, expected) in &checkout.pre_snapshot {
            let found = match actual.remove(path) {
                Some(entry) => entry,
                None => working(&checkout.mount_path, path)?,
            };
            if found != *expected {
                return Err(ProjectError::Backend(format!(
                    "SOURCE_MISMATCH after setup: {path}"
                )));
            }
        }
        if self.purpose == Use::Diagnostic {
            if let Some(path) = actual.keys().next() {
                return Err(ProjectError::Backend(format!(
                    "SOURCE_MISMATCH unexpected file after setup: {path}"
                )));
            }
        }
        self.native.exec(checkout, program, args, env, readonly)
    }

    fn auxiliary_files(&self) -> Option<&BTreeMap<String, Entry>> {
        self.auxiliary.get()
    }

    fn inputs_changed(&self, checkout: &MountedCheckout) -> Result<Option<bool>> {
        if self.purpose != Use::Diagnostic {
            return Ok(None);
        }
        for (path, expected) in &checkout.pre_snapshot {
            if working(&checkout.mount_path, path)? != *expected {
                return Ok(Some(true));
            }
        }
        Ok(Some(false))
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet> {
        self.native.capture_writes(checkout)
    }

    fn unmount(&self, _: MountedCheckout) -> Result<()> {
        // The owning TempDir is closed by run_private_checkout on every path.
        Ok(())
    }
}
