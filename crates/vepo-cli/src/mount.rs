use anyhow::{bail, Context, Result};
use notify::{Event, RecursiveMode, Watcher};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::sync::mpsc;
use std::time::{Duration, Instant};
use vepo_core::{validate_rel_path, Delta, DeltaOp, Provenance, VepoConfig, VepoStore};
use vepo_direct::VirtualView;
#[cfg(unix)]
use vepo_project::reconcile::source::LeafEntry as _;
use vepo_project::{
    MacWarmSkeletonProjector, MountOpts, Projector, ServiceLease, SplitPlaneClassifier,
};

fn safe_mount_name(target: &str) -> String {
    target
        .chars()
        .map(|c| {
            if c.is_ascii_alphanumeric() || c == '-' || c == '_' || c == '.' {
                c
            } else {
                '_'
            }
        })
        .collect()
}

pub(crate) fn group_ops(ops: &[DeltaOp]) -> BTreeMap<String, Vec<DeltaOp>> {
    let mut m: BTreeMap<String, Vec<DeltaOp>> = BTreeMap::new();
    for op in ops {
        m.entry(op.path.clone()).or_default().push(op.clone());
    }
    m
}

fn should_skip_watch_path(rel: &str) -> bool {
    rel.is_empty()
        || vepo_core::is_slot_marker_path(rel.split('/').next().unwrap_or_default())
        || rel.starts_with(".git/")
        || rel == ".git"
        || rel.starts_with(".vepo/")
        || rel == ".vepo"
}

#[cfg(unix)]
use vepo_project::{
    mac_skeleton::SlotOverlays,
    reconcile::{
        self,
        native::{self, Base, Leaf},
        Index, Ownership, PathState,
    },
    slot_head::git_command,
    MountedCheckout,
};

#[cfg(unix)]
type Ops = BTreeMap<String, Vec<DeltaOp>>;

#[cfg(unix)]
fn project(base: &Base<'_>, ops: &Ops, path: &str) -> Result<Leaf> {
    Ok(base.project(path, ops.get(path).map_or(&[], Vec::as_slice))?)
}

#[cfg(unix)]
struct MountSync<'a> {
    repo_root: &'a Path,
    store: &'a VepoStore,
    checkout: &'a MountedCheckout,
    overlays: SlotOverlays,
}

#[cfg(unix)]
impl MountSync<'_> {
    /// Only advance the installed revision once all affected paths have
    /// passed the same preflight and guarded replacements as a leased Slot.
    fn apply(
        &self,
        target: &str,
        cur: &Delta,
        installed: &Ops,
        latest: &Delta,
        touched: &mut BTreeSet<String>,
    ) -> Result<Ops> {
        let root = &self.checkout.mount_path;
        let incoming = group_ops(&latest.ops);
        let base_changed = cur.base.git_oid != latest.base.git_oid;
        let mut paths: BTreeSet<_> = installed
            .keys()
            .chain(incoming.keys())
            .filter(|p| base_changed || installed.get(*p) != incoming.get(*p))
            .cloned()
            .collect();
        let stamp = vepo_project::CaptureStamp::begin(self.checkout, &cur.base.git_oid)
            .map_err(|_| anyhow::anyhow!("Slot HEAD moved before live update"))?;
        let staged = native::staged(root)?;
        if base_changed {
            if !staged.is_empty() {
                bail!("staged changes block switching the mount base");
            }
            let diff = git_command()
                .current_dir(self.repo_root)
                .args([
                    "diff",
                    "--no-ext-diff",
                    "--no-renames",
                    "--name-only",
                    "-z",
                    &cur.base.git_oid,
                    &latest.base.git_oid,
                    "--",
                ])
                .output()?;
            if !diff.status.success() {
                bail!("cannot enumerate changed mount base paths");
            }
            for raw in diff.stdout.split(|b| *b == 0).filter(|r| !r.is_empty()) {
                paths.insert(std::str::from_utf8(raw)?.to_owned());
            }
        }

        let repo = native::open_repo(self.repo_root)?;
        let old = Base::open(&repo, &cur.base.git_oid, self.store.cas())?;
        let new = Base::open(&repo, &latest.base.git_oid, self.store.cas())?;
        let mut states = BTreeMap::new();
        let mut targets = BTreeMap::new();
        native::check_names(root, paths.iter(), &staged)?;
        for path in paths {
            let before = project(&old, installed, &path)?;
            let after = project(&new, &incoming, &path)?;
            states.insert(
                path.clone(),
                PathState {
                    previous: Some(before.entry()),
                    target: Some(after.entry()),
                    working: Some(native::working(root, &path)?),
                    index: if native::overlaps_index(&staged, &path) {
                        Index::Staged
                    } else {
                        Index::Clean
                    },
                    ownership: if self.overlays.matches(&path) || should_skip_watch_path(&path) {
                        Ownership::Protected
                    } else {
                        Ownership::Managed
                    },
                },
            );
            targets.insert(path, after);
        }
        let plan = reconcile::plan(&states, |p| Some(p.to_owned())).map_err(|e| {
            anyhow::anyhow!("cannot update live mount at {}: {:?}", e.path, e.reason)
        })?;
        let journal = native::slot_scratch(root)?.join("mount.transition");
        let intent = if plan.updates.is_empty() {
            None
        } else {
            Some(native::Intent::prepare(
                &journal,
                self.checkout,
                target,
                &cur.id,
                &self.overlays,
                latest,
                &plan,
                &targets,
            )?)
        };
        stamp
            .verify(self.checkout, &cur.base.git_oid)
            .map_err(|_| anyhow::anyhow!("Slot index or HEAD moved during live update"))?;
        if base_changed {
            for args in [
                vec!["read-tree", "--reset", &latest.base.git_oid],
                vec![
                    "update-ref",
                    "--no-deref",
                    "HEAD",
                    &latest.base.git_oid,
                    &cur.base.git_oid,
                ],
            ] {
                if !git_command()
                    .current_dir(root)
                    .args(["--git-dir=.git", "--work-tree=."])
                    .args(args)
                    .status()?
                    .success()
                {
                    bail!("cannot update Slot Git base");
                }
            }
        }
        if let Some(intent) = intent {
            intent.apply(self.checkout, target, latest)?;
            intent.finish(&journal)?;
        }
        for (path, leaf) in targets {
            if native::working(root, &path)? != leaf.entry() {
                bail!("live mount changed while applying {path}");
            }
            touched.insert(path);
        }
        Ok(incoming)
    }
}

#[cfg(not(unix))]
pub fn cmd_mount(_: &Path, _: &str, _: Option<PathBuf>, _: u64, _: &str) -> Result<()> {
    bail!("live mount requires native Unix file updates")
}

fn require_live_backend(backend: &str) -> Result<()> {
    match backend {
        "mac-fskit" => bail!("live mount cannot preserve unsaved writes or conditionally replace files on mac-fskit. Use --backend auto"),
        "auto" | "mac-skeleton" => Ok(()),
        other => bail!("unknown mount backend `{other}` (expected auto or mac-skeleton)"),
    }
}

#[cfg(unix)]
/// Pin a bidirectional live mount for `target` so VS Code, Cursor, Zed, JetBrains, or Neovim
/// can edit a Delta at native filesystem speed while agents concurrently run `vepo edit`/`run`.
pub fn cmd_mount(
    repo_root: &Path,
    target: &str,
    custom_path: Option<PathBuf>,
    poll_ms: u64,
    backend: &str,
) -> Result<()> {
    require_live_backend(backend)?;
    let store = VepoStore::open(repo_root)?;
    let cfg = VepoConfig::load(repo_root);
    let mut cur = store.resolve(target)?;
    let projector = MacWarmSkeletonProjector::new(repo_root, &cur.base.git_oid);
    let view = VirtualView::for_delta(repo_root, &cur, store.cas());
    let mut opts = MountOpts {
        capture_writes: true,
        delta_name: Some(target.to_string()),
        env_templates: cfg.env.clone(),
        sync_files: cfg.sync_files.clone(),
        setup_cmd: cfg.setup_cmd.clone(),
        readonly_paths: cfg.readonly_paths.clone(),
        ..Default::default()
    };
    opts.artifact_overlay_dir = vepo_project::find_artifact_cache_dir(&store, &cur);
    let mounts_dir = store.vepo_dir().join("mounts");
    fs::create_dir_all(&mounts_dir)?;
    let safe_name = safe_mount_name(target);
    let link_path = custom_path.unwrap_or_else(|| mounts_dir.join(&safe_name));
    let pid_file = mounts_dir.join(format!("{safe_name}.pid"));
    // Serialize startup through teardown. A second mount must not remove an
    // existing owner's markers while another caller waits for its result.
    let owner = fs::File::options()
        .create(true)
        .truncate(false)
        .read(true)
        .write(true)
        .open(mounts_dir.join(format!("{safe_name}.owner")))?;
    owner
        .try_lock()
        .context("mount already starting, active or closing")?;
    ensure_mount_available(&pid_file)?;
    // Refuse an occupied `--path` before a Slot is prepared for it.
    check_control_path(&mounts_dir, &link_path)?;
    inspect_link_path(&link_path)?;
    let checkout = projector.mount(&view, &opts)?;
    let _services = ServiceLease::start(repo_root, checkout.slot_index, &cfg.services)?;
    let stop_file = mounts_dir.join(format!("{safe_name}.stop"));
    let switch_file = mounts_dir.join(format!("{safe_name}.switch"));
    let _ = fs::remove_file(mounts_dir.join(format!("{safe_name}.recovery")));
    let _ = fs::remove_file(&stop_file);
    let _ = fs::remove_file(&switch_file);
    if let Some(parent) = link_path.parent() {
        fs::create_dir_all(parent)?;
    }

    let canonical_mount =
        fs::canonicalize(&checkout.mount_path).unwrap_or_else(|_| checkout.mount_path.clone());
    let (tx, rx) = mpsc::channel::<notify::Result<Event>>();
    let mut watcher = notify::RecommendedWatcher::new(
        move |res| {
            let _ = tx.send(res);
        },
        notify::Config::default().with_follow_symlinks(false),
    )?;
    watcher.watch(&canonical_mount, RecursiveMode::Recursive)?;

    let link_pin = publish_link(&link_path, &checkout.mount_path)?;
    fs::write(&pid_file, format!("{}\n", std::process::id()))?;

    println!(
        "Mounted `{target}` ({}) at {} (slot={})",
        cur.id.short(),
        link_path.display(),
        checkout.slot_index
    );
    println!(
        "Open in your editor (e.g. `code {}`) — run `vepo unmount {target}` to release.",
        link_path.display()
    );
    let _ = std::io::stdout().flush();

    let classifier = SplitPlaneClassifier::for_checkout(&checkout.mount_path, repo_root);
    let mut active_target = target.to_string();
    let mut cur_ops_by_path = group_ops(&cur.ops);
    let sync = MountSync {
        repo_root,
        store: &store,
        checkout: &checkout,
        overlays: projector.protected_sync_paths(&cfg.sync_files, &checkout.applied_paths),
    };
    let mut touched = BTreeSet::new();
    let poll_dur = Duration::from_millis(poll_ms);

    let loop_res: Result<()> = (|| {
        // Saves held back while Git HEAD in the Slot is off the Delta's base.
        let mut held_while_head_moved: BTreeSet<String> = BTreeSet::new();
        let mut head_warned = false;
        let mut retry = None;
        let mut retries = 0;
        'poll: loop {
            let retrying = retry.is_some();
            let (mut dirty_disk_paths, mut rescan): (BTreeSet<String>, bool) =
                retry.take().unwrap_or_default();
            // Tracked leaves remain source even inside a build directory.
            // Skip unrelated events there before opening dependency links.
            let skip = |rel: &str| {
                should_skip_watch_path(rel)
                    || sync.overlays.matches(rel)
                    || matches!(rel.split('/').next(), Some("node_modules" | "target"))
                        && !checkout.pre_snapshot.contains_key(rel)
                        && !cur_ops_by_path.contains_key(rel)
                        && !touched.contains(rel)
            };
            let mut collect_event = |ev: notify::Result<Event>| -> Result<()> {
                let ev = ev?;
                rescan |= ev.need_rescan();
                if ev.kind.is_access() {
                    return Ok(());
                }
                for p in ev.paths {
                    if let Ok(rel) = p
                        .strip_prefix(&canonical_mount)
                        .or_else(|_| p.strip_prefix(&checkout.mount_path))
                    {
                        let rel = rel.to_str().context("non-UTF-8 live mount path")?;
                        if !skip(rel) {
                            dirty_disk_paths.insert(rel.to_owned());
                        }
                    }
                }
                Ok(())
            };
            if retrying {
                // Wait outside the publication lock. Re-open the Git stamp
                // and recheck stop/switch requests before retrying the batch.
                std::thread::sleep(Duration::from_millis(15));
            } else if !stop_file.try_exists()? {
                match rx.recv_timeout(poll_dur) {
                    Ok(ev) => {
                        collect_event(ev)?;
                        let until = Instant::now() + Duration::from_millis(15);
                        while Instant::now() < until {
                            let Ok(ev) = rx.try_recv() else { break };
                            collect_event(ev)?;
                        }
                    }
                    Err(mpsc::RecvTimeoutError::Disconnected) => {
                        bail!("live mount watcher disconnected")
                    }
                    Err(mpsc::RecvTimeoutError::Timeout) => (),
                }
            }
            let stopping = stop_file.try_exists()?;
            let switching = !stopping && switch_file.try_exists()?;
            let mut pending_sync = false;
            let stamp = match vepo_project::CaptureStamp::begin(&checkout, &cur.base.git_oid) {
                Ok(stamp) => {
                    if head_warned && store.get_ref_id(&active_target)?.as_ref() != Some(&cur.id) {
                        bail!("Delta changed while Slot edits were held");
                    }
                    dirty_disk_paths.append(&mut held_while_head_moved);
                    head_warned = false;
                    stamp
                }
                Err(moved) => {
                    if stopping {
                        bail!("Stopped with unsaved Slot changes");
                    }
                    if !head_warned {
                        eprintln!(
                            "vepo: {} Edits are held until HEAD is back.",
                            moved.message(&checkout.mount_path, target)
                        );
                        head_warned = true;
                    }
                    held_while_head_moved.append(&mut dirty_disk_paths);
                    // Never overwrite held edits with incoming Delta changes.
                    continue;
                }
            };

            // Watcher events are hints. At ownership boundaries compare an
            // authoritative inventory even when no event has been delivered.
            // Include paths changed since mount that now match the opening
            // snapshot; those reversions are absent from capture_writes.
            if stopping || switching || rescan {
                let raw = match projector.capture_writes(&checkout) {
                    Err(vepo_project::ProjectError::ObservationChanged(_)) if retries < 4 => {
                        retry = Some((dirty_disk_paths, true));
                        retries += 1;
                        continue 'poll;
                    }
                    result => result?,
                };
                dirty_disk_paths.extend(raw.writes.into_iter().map(|w| w.path));
                dirty_disk_paths.extend(touched.iter().cloned());
            }

            // --- Phase A: Disk -> Delta (auto-lift human editor saves) ---
            // Note: Do NOT silently advance `cur = latest` here without syncing Phase B first,
            // or a delayed inotify/FSEvents event would swallow external agent edits before Phase B writes them!
            if !dirty_disk_paths.is_empty() {
                // Shared publication lock, held from the first blob `lift_file` writes until
                // the ref points at the new Delta, so a concurrent `vepo gc` cannot sweep the
                // blobs in between. Dropped at the end of this block, before the next wait.
                let mut pub_guard = None;
                let mut next_ops = cur.ops.clone();
                let mut lifted_paths = Vec::new();
                let repo = native::open_repo(repo_root)?;
                let base = Base::open(&repo, &cur.base.git_oid, store.cas())?;
                for rel in &dirty_disk_paths {
                    if skip(rel) {
                        continue;
                    }
                    let clean = validate_rel_path(rel)?;
                    let Some(observed) = native::watch_entry(&checkout.mount_path, &clean)? else {
                        if cur_ops_by_path.contains_key(&clean)
                            || checkout.pre_snapshot.contains_key(&clean)
                        {
                            bail!("directory replaced a managed file at {clean}");
                        }
                        continue;
                    };
                    let original = base.project(&clean, &[])?;
                    if classifier.is_artifact(&clean, false)
                        && original == Leaf::Absent
                        && !cur_ops_by_path.contains_key(&clean)
                    {
                        continue;
                    }
                    if project(&base, &cur_ops_by_path, &clean)?.entry() == observed {
                        continue;
                    }

                    if pub_guard.is_none() {
                        pub_guard = Some(store.acquire_pub_lock()?);
                    }
                    #[cfg(debug_assertions)]
                    if std::env::var_os("VEPO_TEST_PUBLISH_BARRIER")
                        .is_some_and(|dir| Path::new(&dir).join("mount-observed.armed").exists())
                    {
                        crate::test_publish_barrier("mount-observed");
                    }
                    let disk = match native::read_captured(&checkout.mount_path, &clean, observed) {
                        Err(vepo_project::ProjectError::ObservationChanged(_)) if retries < 4 => {
                            // Truncate + write or a second save raced the observation.
                            // Nothing has been published. Keep every hint, including
                            // earlier paths, even if the watcher emits no more events.
                            retry = Some((dirty_disk_paths, rescan));
                            retries += 1;
                            continue 'poll;
                        }
                        result => result?,
                    };
                    let lifted = disk.lift_from(&clean, &original, &store)?;
                    if base.project(&clean, &lifted)?.entry() != observed {
                        bail!("cannot exactly represent live edit at {clean}");
                    }
                    next_ops.retain(|op| op.path != clean);
                    next_ops.extend(lifted);
                    lifted_paths.push(clean);
                }
                if stamp.verify(&checkout, &cur.base.git_oid).is_err() {
                    held_while_head_moved.append(&mut dirty_disk_paths);
                    head_warned = true;
                    continue;
                }

                if !lifted_paths.is_empty() {
                    crate::test_publish_barrier("mount");
                    let lifted_set: BTreeSet<String> = lifted_paths.iter().cloned().collect();
                    let lifted_only: Vec<DeltaOp> = next_ops
                        .iter()
                        .filter(|op| lifted_set.contains(&op.path))
                        .cloned()
                        .collect();
                    let mut published = false;
                    let mut attempt_cur = cur.clone();
                    let installed = group_ops(&next_ops);
                    let mut attempt_ops = next_ops;
                    for _ in 0..4 {
                        let next_delta = Delta::new(
                            vec![attempt_cur.id.clone()],
                            attempt_cur.base.clone(),
                            attempt_ops.clone(),
                            attempt_cur.conflicts.clone(),
                            Provenance::new(
                                "vepo-mount",
                                format!("live edit: {}", lifted_paths.join(", ")),
                            ),
                        );
                        // A writer that won the race can add a child of a
                        // lifted leaf without changing that exact path.
                        vepo_direct::validate_namespace(repo_root, &next_delta)?;
                        match store.put_delta_and_cas_ref(
                            &next_delta,
                            &active_target,
                            &attempt_cur.id,
                        ) {
                            Ok(_) => {
                                eprintln!(
                                    "[vepo mount] lifted {} file(s) -> `{active_target}` ({})",
                                    lifted_paths.len(),
                                    next_delta.id.short()
                                );
                                touched.extend(lifted_paths.iter().cloned());
                                pending_sync = attempt_cur.id != cur.id;
                                cur_ops_by_path = installed;
                                cur = next_delta;
                                published = true;
                                break;
                            }
                            Err(_) => {
                                let Ok(Some(latest_id)) = store.get_ref_id(&active_target) else {
                                    break;
                                };
                                let Ok(latest) = store.get_delta(&latest_id) else {
                                    break;
                                };
                                if latest.base.git_oid != attempt_cur.base.git_oid {
                                    break;
                                }
                                let latest_grouped = group_ops(&latest.ops);
                                let old_grouped = group_ops(&attempt_cur.ops);
                                let overlap = lifted_set
                                    .iter()
                                    .any(|p| latest_grouped.get(p) != old_grouped.get(p));
                                if overlap {
                                    break;
                                }
                                let mut merged = latest.ops.clone();
                                merged.retain(|op| !lifted_set.contains(&op.path));
                                merged.extend(lifted_only.clone());
                                attempt_cur = latest;
                                attempt_ops = merged;
                            }
                        }
                    }
                    if !published {
                        bail!(
                            "Concurrent conflicting edit of {} on `{active_target}`",
                            lifted_paths.join(", ")
                        );
                    }
                }
                drop(pub_guard);
            }

            retries = 0;
            if stopping {
                break;
            }

            // Phase B: the ref winner after a disjoint retry is not necessarily
            // installed. Compare against what was actually present on disk.
            let mut request = if switching {
                Some(
                    fs::OpenOptions::new()
                        .read(true)
                        .append(true)
                        .open(&switch_file)?,
                )
            } else {
                None
            };
            let mut body = String::new();
            let (destination, expected) = match request.as_mut() {
                Some(file) => {
                    file.read_to_string(&mut body)?;
                    let (name, revision) = body
                        .trim_end()
                        .split_once('\n')
                        .context("invalid live mount switch request")?;
                    (name, Some(revision))
                }
                None => (active_target.as_str(), None),
            };
            let latest_id = store
                .get_ref_id(destination)?
                .context("live mount target disappeared")?;
            if expected.is_some_and(|id| id != latest_id.0) {
                bail!("requested Delta changed before mount switch");
            }
            if latest_id != cur.id || pending_sync {
                let latest = store.get_delta(&latest_id)?;
                cur_ops_by_path =
                    sync.apply(destination, &cur, &cur_ops_by_path, &latest, &mut touched)?;
                cur = latest;
                eprintln!("[vepo mount] synced `{destination}` -> {}", cur.id.short());
            }
            if let Some(mut receipt) = request {
                if store.get_ref_id(destination)?.as_ref() != Some(&cur.id) {
                    bail!("requested Delta changed during mount switch");
                }
                vepo_project::check_checkout_head(&checkout, &cur.base.git_oid)
                    .map_err(|_| anyhow::anyhow!("Slot HEAD moved during mount switch"))?;
                active_target = destination.to_owned();
                receipt.write_all(b"applied\n")?;
                fs::remove_file(&switch_file)?;
            }
        }
        if !held_while_head_moved.is_empty()
            || vepo_project::check_checkout_head(&checkout, &cur.base.git_oid).is_err()
        {
            bail!("Stopped with unsaved Slot changes");
        }
        Ok(())
    })();

    drop(watcher);
    let cleanup = retire_link(&link_path, &checkout.mount_path, &link_pin);
    drop(link_pin);
    let loop_res = match (loop_res, cleanup) {
        (Err(error), Err(cleanup)) => Err(error.context(format!("{cleanup:#}"))),
        (result, cleanup) => result.and(cleanup),
    };
    let _ = fs::remove_file(&switch_file);
    let slot = checkout.mount_path.clone();
    let result = match loop_res {
        Ok(()) => projector
            .unmount(checkout)
            .with_context(|| format!("could not release Slot at {}", slot.display())),
        // The journal binds the original directory and its exchange stage.
        // Moving either would make the preserved pair impossible to verify.
        Err(error) if native::mount_transition_pending(&slot) => Err(anyhow::anyhow!(
            "{error}. Interrupted mount transition retained at {}",
            slot.display()
        )),
        Err(error) => match vepo_project::slot_head::preserve_slot(&checkout) {
            Ok(saved) => Err(anyhow::anyhow!(
                "{error}. Unsaved files preserved at {}",
                saved.display()
            )),
            Err(e) => Err(anyhow::anyhow!(
                "{error}. Could not move Slot at {} to recovery: {e}",
                slot.display()
            )),
        },
    };
    // Removing the pid acknowledges completion. If the error cannot be
    // recorded, leave the markers intact so callers cannot infer success.
    if let Err(error) = &result {
        fs::write(
            mounts_dir.join(format!("{safe_name}.recovery")),
            format!("{error:#}"),
        )
        .with_context(|| format!("could not record recovery error: {error:#}"))?;
    }
    let _ = fs::remove_file(&stop_file);
    fs::remove_file(&pid_file)?;
    result
}

// The default link lives beside the daemon control files. A separate
// target (for example "alpha.stop") must never occupy a control path.
fn check_control_path(mounts: &Path, path: &Path) -> Result<()> {
    let Some(name) = path.file_name().and_then(|s| s.to_str()) else {
        return Ok(());
    };
    let Some((_, suffix)) = name.rsplit_once('.') else {
        return Ok(());
    };
    if matches!(
        suffix.to_ascii_lowercase().as_str(),
        "stop" | "switch" | "recovery" | "owner" | "log" | "pid"
    ) {
        let parent = path
            .parent()
            .filter(|p| !p.as_os_str().is_empty())
            .unwrap_or(Path::new("."));
        if parent.try_exists()? && parent.canonicalize()? == mounts.canonicalize()? {
            bail!(
                "reserved mount control path {}. Choose another --path",
                path.display()
            );
        }
    }
    Ok(())
}

/// A Slot marker does not prove the owner of a symlink is gone. Even a
/// dangling symlink may belong to the user. Creation itself is no-clobber.
fn inspect_link_path(link_path: &Path) -> Result<()> {
    let meta = match fs::symlink_metadata(link_path) {
        Ok(meta) => meta,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(()),
        Err(e) => return Err(e).with_context(|| format!("cannot inspect {}", link_path.display())),
    };
    let kind = if meta.is_symlink() {
        "symlink"
    } else if meta.is_dir() {
        "directory"
    } else {
        "file"
    };
    bail!(
        "refusing to replace {}: existing {kind}. Inspect the path or choose another --path",
        link_path.display()
    )
}

/// Open the symlink itself before publishing it without replacement.
/// The descriptor prevents inode reuse until teardown, even if an editor
/// recreates an identical symlink at the public path.
#[cfg(unix)]
fn publish_link(path: &Path, target: &Path) -> Result<fs::File> {
    use std::os::unix::fs::{symlink, OpenOptionsExt, PermissionsExt};
    let parent = path.parent().context("mount path has no parent")?;
    let pin = tempfile::Builder::new()
        .prefix(".vepo-link-")
        .permissions(fs::Permissions::from_mode(0o700))
        .tempdir_in(parent)?;
    let private = pin.path().join("original");
    symlink(target, &private)?;
    #[cfg(target_os = "macos")]
    let flags = libc::O_SYMLINK;
    #[cfg(target_os = "linux")]
    let flags = libc::O_PATH | libc::O_NOFOLLOW;
    let handle = fs::File::options()
        .read(true)
        .custom_flags(flags)
        .open(&private)?;
    fs::hard_link(&private, path)
        .with_context(|| format!("failed to publish mount link at {}", path.display()))?;
    Ok(handle)
}

/// Never unlink the public pathname after a check. Move our link out of
/// the namespace and check again in private before removing it.
#[cfg(unix)]
fn retire_link(path: &Path, target: &Path, pin: &fs::File) -> Result<()> {
    use std::os::unix::fs::{MetadataExt, PermissionsExt};
    let identity = pin.metadata()?;
    let owned = |candidate: &Path| -> Result<bool> {
        let meta = match fs::symlink_metadata(candidate) {
            Ok(meta) => meta,
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(false),
            Err(e) => return Err(e.into()),
        };
        Ok(meta.is_symlink()
            && meta.dev() == identity.dev()
            && meta.ino() == identity.ino()
            && fs::read_link(candidate)? == target)
    };
    if !owned(path)? {
        return Ok(());
    }
    let parent = path.parent().context("mount path has no parent")?;
    // Disable recursive cleanup before moving anything into the directory.
    let dir = tempfile::Builder::new()
        .prefix(".vepo-unmount-")
        .permissions(fs::Permissions::from_mode(0o700))
        .tempdir_in(parent)?
        .keep();
    let held = dir.join("link");
    let result = (|| -> Result<()> {
        fs::rename(path, &held)?;
        if !owned(&held)? {
            bail!("mount path changed during teardown");
        }
        fs::remove_file(&held)?;
        Ok(())
    })();
    let _ = fs::remove_dir(&dir);
    result.with_context(|| {
        format!(
            "mount cleanup failed, inspect {} and {}",
            path.display(),
            held.display()
        )
    })
}

fn ensure_mount_available(pid_file: &Path) -> Result<()> {
    if pid_file.try_exists()? {
        bail!(
            "mount active or interrupted. Inspect {} and any unsaved work before restarting",
            pid_file.display()
        );
    }
    Ok(())
}

/// Spawn `vepo mount <target>` as a detached background daemon and return once the mount symlink is live.
pub fn cmd_mount_daemon(
    repo_root: &Path,
    target: &str,
    custom_path: Option<PathBuf>,
    poll_ms: u64,
    backend: &str,
) -> Result<()> {
    require_live_backend(backend)?;
    let store = VepoStore::open(repo_root)?;
    let _ = store.resolve(target)?;
    let mounts_dir = store.vepo_dir().join("mounts");
    fs::create_dir_all(&mounts_dir)?;
    let safe_name = safe_mount_name(target);
    let link_path = custom_path
        .clone()
        .unwrap_or_else(|| mounts_dir.join(&safe_name));
    let pid_file = mounts_dir.join(format!("{safe_name}.pid"));
    let log_file = mounts_dir.join(format!("{safe_name}.log"));
    ensure_mount_available(&pid_file)?;
    check_control_path(&mounts_dir, &link_path)?;
    inspect_link_path(&link_path)?;

    let exe = std::env::current_exe()?;
    let mut cmd = std::process::Command::new(exe);
    cmd.arg("-C")
        .arg(repo_root)
        .arg("mount")
        .arg(target)
        .arg("--poll-ms")
        .arg(poll_ms.to_string())
        .arg("--backend")
        .arg(backend);
    if let Some(ref p) = custom_path {
        cmd.arg("--path").arg(p);
    }
    let log_out = fs::File::create(&log_file)?;
    let log_err = log_out.try_clone()?;
    cmd.stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::from(log_out))
        .stderr(std::process::Stdio::from(log_err));

    let mut child = cmd
        .spawn()
        .context("failed to spawn background mount daemon")?;
    let deadline = Instant::now() + Duration::from_secs(10);
    while Instant::now() < deadline {
        if fs::read_to_string(&pid_file).is_ok_and(|s| s.trim() == child.id().to_string())
            && link_path.exists()
        {
            println!(
                "Mounted `{target}` in background at {} (pid={}, log={})",
                link_path.display(),
                child.id(),
                log_file.display()
            );
            return Ok(());
        }
        if let Ok(Some(status)) = child.try_wait() {
            let err_txt = fs::read_to_string(&log_file).unwrap_or_default();
            bail!(
                "background mount exited early ({status}): {}",
                err_txt.trim()
            );
        }
        std::thread::sleep(Duration::from_millis(25));
    }
    bail!(
        "timed out waiting for background mount `{target}` (see {})",
        log_file.display()
    );
}

/// Switch a running `vepo mount <mount_name>` in-place to `new_target` without reopening IDE windows.
pub fn cmd_mount_switch(repo_root: &Path, mount_name: &str, new_target: &str) -> Result<()> {
    let store = VepoStore::open(repo_root)?;
    let next_delta = store.resolve(new_target)?;
    let mounts_dir = store.vepo_dir().join("mounts");
    let safe_name = safe_mount_name(mount_name);
    let pid_file = mounts_dir.join(format!("{safe_name}.pid"));
    let switch_file = mounts_dir.join(format!("{safe_name}.switch"));

    if !pid_file.exists() {
        bail!("no active mount found for `{mount_name}`");
    }

    // The open descriptor identifies this request even if a later caller
    // reuses the switch pathname. Cleanup on failure never writes a receipt.
    let pending =
        switch_file.with_extension(format!("switch.{}.tmp", vepo_core::events::new_op_id()));
    let mut request = fs::OpenOptions::new()
        .create_new(true)
        .read(true)
        .write(true)
        .open(&pending)?;
    let published = (|| -> std::io::Result<()> {
        writeln!(request, "{new_target}\n{}", next_delta.id.0)?;
        fs::hard_link(&pending, &switch_file)
    })();
    let _ = fs::remove_file(&pending);
    published.context("could not publish mount switch request")?;
    let deadline = Instant::now() + Duration::from_secs(5);
    let mut receipt = String::new();
    loop {
        // The daemon appends to the same inode only after verified application.
        let pending = switch_file.try_exists()?;
        request.read_to_string(&mut receipt)?;
        if receipt == "applied\n" {
            break;
        }
        if !pending || !pid_file.try_exists()? {
            bail!("mount switch failed before applying `{new_target}`");
        }
        if Instant::now() >= deadline {
            bail!("timed out waiting for mount `{mount_name}` to switch to `{new_target}`; outcome unknown");
        }
        std::thread::sleep(Duration::from_millis(25));
    }
    println!(
        "Switched mount `{mount_name}` in-place -> `{new_target}` ({})",
        next_delta.id.short()
    );
    Ok(())
}

/// Signal a running `vepo mount <target>` process to cleanly unmount and release its slot.
pub fn cmd_unmount(repo_root: &Path, target: &str) -> Result<()> {
    let store = VepoStore::open(repo_root)?;
    stop_mount(
        &store.vepo_dir().join("mounts"),
        target,
        Duration::from_secs(5),
    )?;
    println!("Unmounted `{target}`.");
    Ok(())
}

fn stop_mount(mounts_dir: &Path, target: &str, timeout: Duration) -> Result<()> {
    let safe_name = safe_mount_name(target);
    let pid_file = mounts_dir.join(format!("{safe_name}.pid"));
    let stop_file = mounts_dir.join(format!("{safe_name}.stop"));
    if !pid_file.try_exists()? {
        bail!("no active mount found for `{target}`");
    }

    fs::write(&stop_file, b"stop\n")?;

    let deadline = Instant::now() + timeout;
    while pid_file.try_exists()? {
        if Instant::now() >= deadline {
            bail!(
                "timed out waiting for mount `{target}` to stop. Stop request left in place at {}",
                stop_file.display()
            );
        }
        std::thread::sleep(Duration::from_millis(25));
    }
    match fs::read_to_string(mounts_dir.join(format!("{safe_name}.recovery"))) {
        Ok(message) => bail!("{message}"),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(()),
        Err(e) => Err(e.into()),
    }
}

#[test]
fn mount_stop_timeout_cannot_retire_an_owner() {
    let dir = tempfile::tempdir().unwrap();
    let root = dir.path();
    let pid = root.join("work.pid");
    fs::write(&pid, "123").unwrap();
    fs::write(root.join("work"), "mount").unwrap();
    let err = stop_mount(root, "work", Duration::ZERO).unwrap_err();
    assert!(err.to_string().contains("timed out"));
    assert_eq!(fs::read_to_string(&pid).unwrap(), "123");
    assert_eq!(fs::read_to_string(root.join("work")).unwrap(), "mount");
    assert!(root.join("work.stop").exists());
    assert!(ensure_mount_available(&pid).is_err());
}

#[cfg(unix)]
#[test]
fn mount_refuses_fskit_before_opening_a_store_or_starting_a_daemon() {
    let dir = tempfile::tempdir().unwrap();
    for mount in [cmd_mount, cmd_mount_daemon] {
        let err = mount(dir.path(), "work", None, 150, "mac-fskit").unwrap_err();
        assert!(err.to_string().contains("Use --backend auto"), "{err}");
    }
    assert!(fs::read_dir(dir.path()).unwrap().next().is_none());
}

#[cfg(unix)]
#[test]
fn mount_preserves_identical_recreated_link() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("live");
    let target = dir.path().join("slot");
    let pin = publish_link(&path, &target).unwrap();
    fs::remove_file(&path).unwrap();
    std::os::unix::fs::symlink(&target, &path).unwrap();
    retire_link(&path, &target, &pin).unwrap();
    assert_eq!(fs::read_link(&path).unwrap(), target);
}

#[test]
fn mount_link_cannot_alias_control_markers() {
    let dir = tempfile::tempdir().unwrap();
    let mounts = dir.path().join("mounts");
    fs::create_dir(&mounts).unwrap();
    for suffix in ["stop", "SWITCH", "recovery", "owner", "log", "pid"] {
        let name = format!("alpha.{suffix}");
        assert!(check_control_path(&mounts, &mounts.join(&name)).is_err());
        check_control_path(&mounts, &dir.path().join(&name)).unwrap();
    }
}

#[cfg(unix)]
#[test]
fn mount_link_path_requires_an_unoccupied_name() {
    use std::os::unix::fs::symlink;
    let dir = tempfile::tempdir().unwrap();
    let root = dir.path();
    let slot = root.join("slot-3");
    let other = root.join("not-a-slot");
    fs::create_dir_all(&slot).unwrap();
    fs::create_dir_all(&other).unwrap();
    fs::write(slot.join(".vepo-slot-meta"), "{}").unwrap();
    fs::write(other.join("notes.txt"), "mine").unwrap();

    inspect_link_path(&root.join("absent")).unwrap();

    symlink(&slot, root.join("to-slot")).unwrap();
    symlink("slot-3", root.join("to-slot-relative")).unwrap();
    symlink(root.join("slot-9-removed"), root.join("dangling")).unwrap();
    fs::write(root.join("file.txt"), "mine").unwrap();
    fs::create_dir(root.join("empty-dir")).unwrap();
    symlink(&other, root.join("to-dir")).unwrap();
    symlink(other.join("notes.txt"), root.join("to-file")).unwrap();
    for (kept, why) in [
        ("file.txt", "existing file"),
        ("empty-dir", "existing directory"),
        ("not-a-slot", "existing directory"),
        ("to-slot", "existing symlink"),
        ("to-slot-relative", "existing symlink"),
        ("dangling", "existing symlink"),
        ("to-dir", "existing symlink"),
        ("to-file", "existing symlink"),
    ] {
        let err = inspect_link_path(&root.join(kept)).unwrap_err().to_string();
        assert!(err.contains("refusing to replace"), "{kept}: {err}");
        assert!(err.contains(why), "{kept}: {err}");
    }
}

/// `vepo mount --path <file>` used to delete the file. It must fail before touching it, and
/// before preparing a Slot or starting a daemon.
#[cfg(unix)]
#[test]
fn mount_refuses_a_path_holding_a_user_file() {
    let dir = tempfile::tempdir().unwrap();
    let repo = dir.path().join("repo");
    fs::create_dir_all(&repo).unwrap();
    let git = |args: &[&str]| {
        let out = std::process::Command::new("git")
            .arg("-C")
            .arg(&repo)
            .args(["-c", "user.name=t", "-c", "user.email=t@example.invalid"])
            .args(args)
            .output()
            .unwrap();
        assert!(out.status.success(), "git {args:?}");
    };
    git(&["init", "-q", "-b", "main"]);
    fs::write(repo.join("a.txt"), "a\n").unwrap();
    git(&["add", "."]);
    git(&["commit", "-q", "-m", "init"]);
    let store = VepoStore::init(&repo).unwrap();
    store
        .create_delta(
            Some("work"),
            vec![],
            vepo_core::BaseRef {
                repo_root: repo.display().to_string(),
                // No such commit: were the path check ever skipped, preparing the Slot fails
                // and this test fails, instead of mounting for real and never returning.
                git_oid: "0".repeat(40),
            },
            vec![],
            Provenance::new("t", "work"),
        )
        .unwrap();
    drop(store);

    let precious = dir.path().join("precious.txt");
    fs::write(&precious, "do not delete").unwrap();
    for mount in [cmd_mount, cmd_mount_daemon] {
        let err = mount(&repo, "work", Some(precious.clone()), 150, "auto").unwrap_err();
        assert!(err.to_string().contains("refusing to replace"), "{err}");
        assert_eq!(fs::read_to_string(&precious).unwrap(), "do not delete");
    }
    assert!(!repo.join(".vepo/mounts/work.pid").exists());
}
