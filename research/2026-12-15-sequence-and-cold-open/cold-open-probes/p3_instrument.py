#!/usr/bin/env python3
"""Probe 3: add timing output to the BOX's copy of main (/work/vepo-main). Never pushed."""
import sys, pathlib
root = pathlib.Path(sys.argv[1])
def patch(rel, pairs):
    p = root / rel; s = p.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (rel, old[:60], s.count(old))
        s = s.replace(old, new)
    p.write_text(s)

patch("crates/vepo-project/src/lib.rs", [(
"pub trait Projector {",
'''/// PROBE: opt-in timings to the lease stderr log. `at` is wall-clock microseconds since the epoch.
pub fn trace_slot_phase(name: &str, start: std::time::Instant) {
    if std::env::var("VEPO_SLOT_TRACE").as_deref() == Ok("1") {
        let at = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_micros())
            .unwrap_or(0);
        eprintln!("vepo-slot-phase {name} {} at={at}", start.elapsed().as_micros());
    }
}

pub trait Projector {''')])

T = "vepo_project::trace_slot_phase"
patch("crates/vepo-cli/src/lease.rs", [
("""    let mut child = Command::new(exe)
        .arg("-C")
        .arg(repo_root)
        .args(["lease", "start", target, "--foreground"])""",
"""    let probe_spawn = Instant::now();
    %s("client_before_spawn", probe_spawn);
    let mut child = Command::new(exe)
        .arg("-C")
        .arg(repo_root)
        .args(["lease", "start", target, "--foreground"])""" % T),
("""            let meta_raw = fs::read_to_string(lease_meta_path(repo_root, target))?;
            let meta: LeaseMeta = serde_json::from_str(&meta_raw)?;
            return Ok((meta, false));""",
"""            let meta_raw = fs::read_to_string(lease_meta_path(repo_root, target))?;
            let meta: LeaseMeta = serde_json::from_str(&meta_raw)?;
            %s("client_spawn_to_ready", probe_spawn);
            return Ok((meta, false));""" % T),
("""    let store = VepoStore::open(repo_root)?;
    let cfg = VepoConfig::load(repo_root);
    let mut cur = store.resolve(target)?;
    let projector = MacWarmSkeletonProjector::new(repo_root, &cur.base.git_oid);""",
"""    let probe_t0 = Instant::now();
    %s("daemon_entry", probe_t0);
    let store = VepoStore::open(repo_root)?;
    let cfg = VepoConfig::load(repo_root);
    let mut cur = store.resolve(target)?;
    %s("store_resolve", probe_t0);
    let projector = MacWarmSkeletonProjector::new(repo_root, &cur.base.git_oid);""" % (T, T)),
("""    let lazy = vepo_project::lazy_slot::LazySlot::try_mount(&projector, &view, &opts)?;
    let checkout = match &lazy {
        Some(slot) => slot.checkout.clone(),
        None => projector.mount(&view, &opts)?,
    };
    let service_lease = ServiceLease::start(repo_root, checkout.slot_index, &cfg.services)?;""",
"""    let probe_p = Instant::now();
    let lazy = vepo_project::lazy_slot::LazySlot::try_mount(&projector, &view, &opts)?;
    let checkout = match &lazy {
        Some(slot) => slot.checkout.clone(),
        None => projector.mount(&view, &opts)?,
    };
    %s("projection", probe_p);
    let probe_p = Instant::now();
    let service_lease = ServiceLease::start(repo_root, checkout.slot_index, &cfg.services)?;
    %s("service_lease", probe_p);""" % (T, T)),
("""    if lazy.is_none() {
        watcher.watch(&canonical_mount, RecursiveMode::Recursive)?;
    }
""",
"""    let probe_p = Instant::now();
    if lazy.is_none() {
        watcher.watch(&canonical_mount, RecursiveMode::Recursive)?;
    }
    %s("watcher", probe_p);
""" % T),
("""    let listener = UnixListener::bind(&sock_path)?;
""",
"""    let listener = UnixListener::bind(&sock_path)?;
    %s("cum_socket_bound", probe_t0);
    let probe_p = Instant::now();
""" % T),
("""    let classifier = SplitPlaneClassifier::for_repo(repo_root);
    let mut cur_ops_by_path = group_ops(&cur.ops);
""",
"""    %s("slot_meta_cargo_prewarm_spawn", probe_p);
    let probe_p = Instant::now();
    let classifier = SplitPlaneClassifier::for_repo(repo_root);
    %s("classifier", probe_p);
    let mut cur_ops_by_path = group_ops(&cur.ops);
""" % (T, T)),
("""    let installed_inputs = MacWarmSkeletonProjector::compute_dep_env_key_from_view(&view);
""",
"""    let probe_p = Instant::now();
    let installed_inputs = MacWarmSkeletonProjector::compute_dep_env_key_from_view(&view);
    %s("dep_env_key", probe_p);
""" % T),
("""    let mut last_warmed_head = vepo_git::current_head(repo_root).ok();
    let listener_fd = listener.as_raw_fd();
""",
"""    let probe_p = Instant::now();
    let mut last_warmed_head = vepo_git::current_head(repo_root).ok();
    %s("current_head", probe_p);
    %s("cum_before_serve_setup_done", probe_t0);
    let mut probe_first = true;
    let listener_fd = listener.as_raw_fd();
""" % (T, T)),
("""        let Ok((mut stream, _)) = listener.accept() else {
            continue;
        };
""",
"""        let Ok((mut stream, _)) = listener.accept() else {
            continue;
        };
        if probe_first {
            probe_first = false;
            %s("cum_first_accept", probe_t0);
        }
""" % T),
])

patch("crates/vepo-project/src/mac_skeleton.rs", [(
"""        Self::check_external_deps(view)?;
        let delta_touched: std::collections::HashSet<String> =
            view.touched_paths().into_iter().collect();
        let (slot_index, slot_dir, slot_lock) = self.acquire_slot(&delta_touched)?;
        let (is_cold_rebuild, cold_ms, mut pending_index_child) =
            self.ensure_slot_warm(&slot_dir)?;
        let t0 = Instant::now();
""",
"""        let probe_p = Instant::now();
        Self::check_external_deps(view)?;
        let delta_touched: std::collections::HashSet<String> =
            view.touched_paths().into_iter().collect();
        crate::trace_slot_phase("mount_check_deps", probe_p);
        let probe_p = Instant::now();
        let (slot_index, slot_dir, slot_lock) = self.acquire_slot(&delta_touched)?;
        crate::trace_slot_phase("mount_acquire_slot", probe_p);
        let probe_p = Instant::now();
        let (is_cold_rebuild, cold_ms, mut pending_index_child) =
            self.ensure_slot_warm(&slot_dir)?;
        crate::trace_slot_phase("mount_ensure_slot_warm", probe_p);
        let t0 = Instant::now();
""")])
print("patched")
