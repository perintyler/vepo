use anyhow::{bail, Context, Result};
use notify::{Event, RecursiveMode, Watcher};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::mpsc;
use std::time::{Duration, Instant};
use vepo_core::{validate_rel_path, Delta, DeltaOp, Provenance, VepoConfig, VepoStore};
use vepo_direct::VirtualView;
use vepo_project::{
    MacFSKitProjector, MacWarmSkeletonProjector, MountOpts, Projector, ServiceLease,
    SplitPlaneClassifier,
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
        || rel == ".vepo-skeleton-ready"
        || rel == ".vepo-slot-dirty"
        || rel == ".vepo-slot-meta"
        || rel == ".vepo-slot-intent-added"
        || rel == ".vepo-slot-btrfs"
        || rel.starts_with(".git/")
        || rel == ".git"
        || rel.starts_with(".vepo/")
        || rel == ".vepo"
        || rel.starts_with("node_modules/")
        || rel == "node_modules"
        || rel.starts_with("target/")
        || rel == "target"
}

fn is_executable(path: &Path) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::metadata(path)
            .map(|m| m.permissions().mode() & 0o111 != 0)
            .unwrap_or(false)
    }
    #[cfg(not(unix))]
    {
        let _ = path;
        false
    }
}

/// Pin a bidirectional live mount for `target` so VS Code, Cursor, Zed, JetBrains, or Neovim
/// can edit a Delta at native filesystem speed while agents concurrently run `vepo edit`/`run`.
pub fn cmd_mount(
    repo_root: &Path,
    target: &str,
    custom_path: Option<PathBuf>,
    poll_ms: u64,
    backend: &str,
) -> Result<()> {
    let store = VepoStore::open(repo_root)?;
    let cfg = VepoConfig::load(repo_root);
    let mut cur = store.resolve(target)?;
    let projector: Box<dyn Projector> = match backend {
        "mac-fskit" => Box::new(MacFSKitProjector::new(repo_root)),
        "auto" | "mac-skeleton" => {
            Box::new(MacWarmSkeletonProjector::new(repo_root, &cur.base.git_oid))
        }
        other => {
            bail!("unknown mount backend `{other}` (expected auto, mac-skeleton, or mac-fskit)")
        }
    };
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
    let checkout = projector.mount(&view, &opts)?;
    let _services = ServiceLease::start(repo_root, checkout.slot_index, &cfg.services)?;

    let mounts_dir = store.vepo_dir().join("mounts");
    fs::create_dir_all(&mounts_dir)?;
    let safe_name = safe_mount_name(target);
    let link_path = custom_path.unwrap_or_else(|| mounts_dir.join(&safe_name));
    let pid_file = mounts_dir.join(format!("{safe_name}.pid"));
    let stop_file = mounts_dir.join(format!("{safe_name}.stop"));
    let switch_file = mounts_dir.join(format!("{safe_name}.switch"));
    let _ = fs::remove_file(mounts_dir.join(format!("{safe_name}.recovery")));
    let _ = fs::remove_file(&stop_file);
    let _ = fs::remove_file(&switch_file);
    let _ = fs::remove_file(&link_path);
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

    #[cfg(unix)]
    std::os::unix::fs::symlink(&checkout.mount_path, &link_path)
        .with_context(|| format!("failed to symlink mount at {}", link_path.display()))?;
    #[cfg(not(unix))]
    fs::write(&link_path, checkout.mount_path.to_string_lossy().as_bytes())?;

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

    let classifier = SplitPlaneClassifier::for_repo(repo_root);
    let mut active_target = target.to_string();
    let mut cur_ops_by_path = group_ops(&cur.ops);
    let mut last_written_hash: HashMap<String, Option<[u8; 32]>> = HashMap::new();
    let poll_dur = Duration::from_millis(poll_ms);

    let loop_res: Result<()> = (|| {
        // Saves held back while Git HEAD in the Slot is off the Delta's base.
        let mut held_while_head_moved: BTreeSet<String> = BTreeSet::new();
        let mut head_warned = false;
        loop {
            if stop_file.exists() {
                break;
            }
            // Wait for either an FSEvents/inotify write OR the Delta-poll timeout.
            let mut dirty_disk_paths: BTreeSet<String> = BTreeSet::new();
            let first = rx.recv_timeout(poll_dur);
            let mut collect_event = |ev: Event| {
                for p in ev.paths {
                    let rel_opt = p
                        .strip_prefix(&canonical_mount)
                        .or_else(|_| p.strip_prefix(&checkout.mount_path))
                        .ok();
                    if let Some(rel_p) = rel_opt {
                        let rel = rel_p.to_string_lossy().replace('\\', "/");
                        if !should_skip_watch_path(&rel) {
                            dirty_disk_paths.insert(rel);
                        }
                    }
                }
            };
            if let Ok(Ok(ev)) = first {
                collect_event(ev);
                // Small coalesce window (15ms) so editor atomic-save (temp + rename) settles cleanly.
                let coalesce_end = Instant::now() + Duration::from_millis(15);
                while Instant::now() < coalesce_end {
                    match rx.try_recv() {
                        Ok(Ok(ev2)) => collect_event(ev2),
                        _ => break,
                    }
                }
            }

            if stop_file.exists() {
                break;
            }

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
                let mut pending_hashes = HashMap::new();

                for rel in &dirty_disk_paths {
                    let Ok(clean) = validate_rel_path(rel) else {
                        continue;
                    };
                    if classifier.is_artifact(&clean, false) {
                        continue;
                    }
                    let full = checkout.mount_path.join(&clean);
                    if full.is_dir() {
                        continue;
                    }
                    let (disk_bytes, exec) = if full.is_file() {
                        match fs::read(&full) {
                            Ok(b) => (Some(b), is_executable(&full)),
                            Err(_) => continue,
                        }
                    } else {
                        (None, false)
                    };
                    let cur_hash = disk_bytes.as_ref().map(|b| *blake3::hash(b).as_bytes());
                    if last_written_hash.get(&clean) == Some(&cur_hash) {
                        continue;
                    }

                    let base_entry =
                        vepo_direct::read_base_file(repo_root, Some(&cur.base.git_oid), &clean)?;
                    let base_bytes = base_entry.map(|(b, _)| b);

                    // Skip no-op touches where disk content already matches projected Delta content.
                    let cur_view = VirtualView::for_delta(repo_root, &cur, store.cas());
                    let existing_bytes = cur_view.read_file(&clean).ok().flatten().map(|(b, _)| b);
                    if existing_bytes == disk_bytes {
                        pending_hashes.insert(clean, cur_hash);
                        continue;
                    }

                    if pub_guard.is_none() {
                        pub_guard = Some(store.acquire_pub_lock()?);
                    }
                    let lifted = vepo_lift::lift_file(
                        &clean,
                        base_bytes.as_deref(),
                        disk_bytes.as_deref(),
                        exec,
                        store.cas(),
                    )?;
                    next_ops.retain(|op| op.path != clean);
                    next_ops.extend(lifted);
                    pending_hashes.insert(clean.clone(), cur_hash);
                    lifted_paths.push(clean);
                }

                if stamp.verify(&checkout, &cur.base.git_oid).is_err() {
                    held_while_head_moved.append(&mut dirty_disk_paths);
                    head_warned = true;
                    continue;
                }
                last_written_hash.extend(pending_hashes);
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
                                cur_ops_by_path = group_ops(&next_delta.ops);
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

            if vepo_project::check_checkout_head(&checkout, &cur.base.git_oid).is_err() {
                continue;
            }
            if switch_file.exists() {
                if let Ok(raw_next) = fs::read_to_string(&switch_file) {
                    let next_name = raw_next.trim().to_string();
                    let _ = fs::remove_file(&switch_file);
                    if !next_name.is_empty()
                        && store.get_ref_id(&next_name).ok().flatten().is_some()
                    {
                        eprintln!(
                            "[vepo mount] switching `{active_target}` -> `{next_name}` in-place"
                        );
                        active_target = next_name;
                    }
                } else {
                    let _ = fs::remove_file(&switch_file);
                }
            }

            // --- Phase B: Delta -> Disk (incremental sync of external agent edits & switches) ---
            let latest_id = match store.get_ref_id(&active_target) {
                Ok(Some(id)) => id,
                _ => continue,
            };
            if latest_id != cur.id {
                if let Ok(latest) = store.get_delta(&latest_id) {
                    let t_sync = Instant::now();
                    let latest_view = VirtualView::for_delta(repo_root, &latest, store.cas());
                    let new_ops_by_path = group_ops(&latest.ops);
                    let base_changed = latest.base.git_oid != cur.base.git_oid;

                    let mut to_sync: BTreeSet<String> = BTreeSet::new();
                    let mut to_revert: BTreeSet<String> = BTreeSet::new();

                    if base_changed {
                        // Move only the Slot-owned Git metadata. Phase B applies
                        // the new base and Delta contents to the worktree below.
                        if checkout.mount_path.join(".git").is_dir() {
                            for args in [
                                vec!["read-tree", "--reset", &latest.base.git_oid],
                                vec!["update-ref", "--no-deref", "HEAD", &latest.base.git_oid],
                            ] {
                                let status = std::process::Command::new("git")
                                    .arg("-C")
                                    .arg(&checkout.mount_path)
                                    .args(args)
                                    .status()?;
                                if !status.success() {
                                    bail!("Could not update Slot Git base");
                                }
                            }
                        }
                        if let Ok(out) = std::process::Command::new("git")
                            .arg("-C")
                            .arg(repo_root)
                            .args([
                                "diff",
                                "--name-only",
                                &cur.base.git_oid,
                                &latest.base.git_oid,
                            ])
                            .output()
                        {
                            if out.status.success() {
                                for line in String::from_utf8_lossy(&out.stdout).lines() {
                                    let p = line.trim();
                                    if !p.is_empty() {
                                        to_sync.insert(p.to_string());
                                    }
                                }
                            }
                        }
                        for p in cur_ops_by_path.keys() {
                            if !new_ops_by_path.contains_key(p) {
                                to_revert.insert(p.clone());
                            }
                        }
                        for p in new_ops_by_path.keys() {
                            to_sync.insert(p.clone());
                        }
                    } else {
                        for (p, old_ops) in &cur_ops_by_path {
                            match new_ops_by_path.get(p) {
                                None => {
                                    to_revert.insert(p.clone());
                                }
                                Some(new_ops) if new_ops != old_ops => {
                                    to_sync.insert(p.clone());
                                }
                                Some(_) => {}
                            }
                        }
                        for p in new_ops_by_path.keys() {
                            if !cur_ops_by_path.contains_key(p) {
                                to_sync.insert(p.clone());
                            }
                        }
                    }

                    for old_p in &to_revert {
                        if let Ok(clean) = validate_rel_path(old_p) {
                            let dst = checkout.mount_path.join(&clean);
                            let _ = fs::remove_file(&dst);
                            if let Ok(Some((base_b, _))) = vepo_direct::read_base_file(
                                repo_root,
                                Some(&latest.base.git_oid),
                                &clean,
                            ) {
                                if let Some(parent) = dst.parent() {
                                    let _ = fs::create_dir_all(parent);
                                }
                                let _ = fs::write(&dst, &base_b);
                                last_written_hash
                                    .insert(clean, Some(*blake3::hash(&base_b).as_bytes()));
                            } else {
                                last_written_hash.insert(clean, None);
                            }
                        }
                    }

                    for rel in &to_sync {
                        if let Ok(clean) = validate_rel_path(rel) {
                            let dst = checkout.mount_path.join(&clean);
                            if let Ok(Some((bytes, _))) = latest_view.read_file(&clean) {
                                if let Some(parent) = dst.parent() {
                                    let _ = fs::create_dir_all(parent);
                                }
                                let _ = fs::write(&dst, &bytes);
                                last_written_hash
                                    .insert(clean, Some(*blake3::hash(&bytes).as_bytes()));
                            } else {
                                let _ = fs::remove_file(&dst);
                                last_written_hash.insert(clean, None);
                            }
                        }
                    }

                    let synced = to_sync.len() + to_revert.len();
                    eprintln!(
                        "[vepo mount] synced `{active_target}` -> {} ({} file(s)) in {}ms",
                        latest.id.short(),
                        synced,
                        t_sync.elapsed().as_millis()
                    );
                    cur = latest;
                    cur_ops_by_path = new_ops_by_path;
                }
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
    let _ = fs::remove_file(&link_path);
    let _ = fs::remove_file(&stop_file);
    let _ = fs::remove_file(&switch_file);
    if let Err(error) = &loop_res {
        if checkout.slot_lock.is_some() {
            let saved = vepo_project::slot_head::preserve_slot(&checkout)?;
            let message = format!("{error}. Unsaved files preserved at {}", saved.display());
            let _ = fs::write(mounts_dir.join(format!("{safe_name}.recovery")), &message);
            let _ = fs::remove_file(&pid_file);
            bail!("{message}");
        }
    }
    let _ = fs::remove_file(&pid_file);
    projector.unmount(checkout)?;
    loop_res
}

/// Spawn `vepo mount <target>` as a detached background daemon and return once the mount symlink is live.
pub fn cmd_mount_daemon(
    repo_root: &Path,
    target: &str,
    custom_path: Option<PathBuf>,
    poll_ms: u64,
    backend: &str,
) -> Result<()> {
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
    let _ = fs::remove_file(&pid_file);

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
        if pid_file.exists() && link_path.exists() {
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

    // The daemon polls for existence. Publish the complete request atomically
    // so it cannot read an empty file and acknowledge a switch it never made.
    let pending = switch_file.with_extension(format!("switch.{}.tmp", std::process::id()));
    fs::write(&pending, format!("{new_target}\n"))?;
    // A hard link provides create-if-absent semantics for racing callers.
    let published = fs::hard_link(&pending, &switch_file);
    let _ = fs::remove_file(&pending);
    published.context("could not publish mount switch request")?;
    let deadline = Instant::now() + Duration::from_secs(5);
    while switch_file.exists() && Instant::now() < deadline {
        std::thread::sleep(Duration::from_millis(25));
    }
    if switch_file.exists() {
        let _ = fs::remove_file(&switch_file);
        bail!("timed out waiting for mount `{mount_name}` to switch to `{new_target}`");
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
    let mounts_dir = store.vepo_dir().join("mounts");
    let safe_name = safe_mount_name(target);
    let pid_file = mounts_dir.join(format!("{safe_name}.pid"));
    let stop_file = mounts_dir.join(format!("{safe_name}.stop"));
    let link_path = mounts_dir.join(&safe_name);

    if !pid_file.exists() && !link_path.exists() {
        bail!("no active mount found for `{target}`");
    }

    fs::create_dir_all(&mounts_dir)?;
    fs::write(&stop_file, b"stop\n")?;

    let deadline = Instant::now() + Duration::from_secs(5);
    while pid_file.exists() && Instant::now() < deadline {
        std::thread::sleep(Duration::from_millis(25));
    }

    if pid_file.exists() {
        // Stale pid file from a dead process — clean up markers.
        let _ = fs::remove_file(&pid_file);
        let _ = fs::remove_file(&stop_file);
        let _ = fs::remove_file(&link_path);
    }

    if let Ok(message) = fs::read_to_string(mounts_dir.join(format!("{safe_name}.recovery"))) {
        bail!("{message}");
    }
    println!("Unmounted `{target}`.");
    Ok(())
}
