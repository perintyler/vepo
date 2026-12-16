//! Lightweight recursive Linux inotify watcher for lease daemons.
//!
//! `notify` 8.2 hardcodes `IN_OPEN` in its watch mask on every directory, which
//! forces the kernel to emit an inotify event on every `opendir()` / `open()`
//! during read-only traversals like `git status`. The lease daemon only needs
//! mutation events (`CREATE`, `MODIFY`, `CLOSE_WRITE`, `ATTRIB`, `DELETE`,
//! `MOVED_FROM`, `MOVED_TO`), so on Linux we register watches directly with
//! `inotify_add_watch` without `IN_OPEN`.

use std::collections::HashMap;
use std::ffi::{CString, OsStr};
use std::os::fd::{AsRawFd, FromRawFd, OwnedFd, RawFd};
use std::os::unix::ffi::OsStrExt;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use crate::lease::{should_skip_watch_path, DirtyJournal};

const WATCH_MASK: u32 = libc::IN_ATTRIB
    | libc::IN_CREATE
    | libc::IN_DELETE
    | libc::IN_CLOSE_WRITE
    | libc::IN_MODIFY
    | libc::IN_MOVED_FROM
    | libc::IN_MOVED_TO
    | libc::IN_DONT_FOLLOW
    | libc::IN_ONLYDIR;

const MUTATION_MASK: u32 = libc::IN_ATTRIB
    | libc::IN_CREATE
    | libc::IN_DELETE
    | libc::IN_CLOSE_WRITE
    | libc::IN_MODIFY
    | libc::IN_MOVED_FROM
    | libc::IN_MOVED_TO;

/// Handle that keeps the background inotify watcher thread alive and signals
/// clean shutdown when dropped.
pub struct LinuxInotifyWatcher {
    stopped: Arc<AtomicBool>,
    wake_fd: Arc<OwnedFd>,
    join: Option<std::thread::JoinHandle<()>>,
}

impl LinuxInotifyWatcher {
    /// Start a background thread that recursively registers inotify watches on
    /// `root` (without `IN_OPEN`) and streams mutation events into `journal`.
    pub fn spawn(
        root: PathBuf,
        journal: Arc<Mutex<DirtyJournal>>,
        cookie_tx: std::sync::mpsc::Sender<()>,
    ) -> std::io::Result<Self> {
        // SAFETY: standard Linux syscall with valid flags; wrapped immediately in `OwnedFd`.
        let raw_inotify = unsafe { libc::inotify_init1(libc::IN_NONBLOCK | libc::IN_CLOEXEC) };
        if raw_inotify < 0 {
            return Err(std::io::Error::last_os_error());
        }
        // SAFETY: `raw_inotify` is a newly created, open file descriptor.
        let inotify_fd = unsafe { OwnedFd::from_raw_fd(raw_inotify) };

        // SAFETY: standard Linux syscall with valid flags; wrapped immediately in `OwnedFd`.
        let raw_wake = unsafe { libc::eventfd(0, libc::EFD_NONBLOCK | libc::EFD_CLOEXEC) };
        if raw_wake < 0 {
            return Err(std::io::Error::last_os_error());
        }
        // SAFETY: `raw_wake` is a newly created, open file descriptor.
        let wake_fd = Arc::new(unsafe { OwnedFd::from_raw_fd(raw_wake) });

        let stopped = Arc::new(AtomicBool::new(false));
        let bg_stopped = Arc::clone(&stopped);
        let bg_wake_fd = Arc::clone(&wake_fd);
        let handle = std::thread::Builder::new()
            .name("vepo-inotify".to_string())
            .spawn(move || {
                run_watcher_loop(inotify_fd, bg_wake_fd, root, journal, cookie_tx, bg_stopped);
            })?;

        Ok(Self {
            stopped,
            wake_fd,
            join: Some(handle),
        })
    }
}

impl Drop for LinuxInotifyWatcher {
    fn drop(&mut self) {
        self.stopped.store(true, Ordering::Release);
        let one: u64 = 1;
        // SAFETY: `self.wake_fd` is an open eventfd owned by `Arc<OwnedFd>`.
        unsafe {
            let _ = libc::write(
                self.wake_fd.as_raw_fd(),
                (&one as *const u64).cast::<libc::c_void>(),
                std::mem::size_of::<u64>(),
            );
        }
        if let Some(handle) = self.join.take() {
            let _ = handle.join();
        }
    }
}

fn mark_watcher_dead(journal: &Arc<Mutex<DirtyJournal>>) {
    if let Ok(mut j) = journal.lock() {
        j.watcher_dead = true;
        j.needs_rescan = true;
        j.rescan_gen = j.rescan_gen.wrapping_add(1);
        j.had_incomplete_scan = true;
    }
}

fn add_dir_watch(
    inotify_fd: RawFd,
    dir_path: &Path,
    rel: String,
    wd_to_rel: &mut HashMap<libc::c_int, String>,
) -> std::io::Result<()> {
    let c_path = CString::new(dir_path.as_os_str().as_bytes())
        .map_err(|_| std::io::Error::new(std::io::ErrorKind::InvalidInput, "interior NUL"))?;
    // SAFETY: `inotify_fd` is valid and `c_path` is a valid NUL-terminated string.
    let wd = unsafe { libc::inotify_add_watch(inotify_fd, c_path.as_ptr(), WATCH_MASK) };
    if wd < 0 {
        let err = std::io::Error::last_os_error();
        // Vanished or replaced directories during walk are harmless.
        if err.kind() == std::io::ErrorKind::NotFound || err.raw_os_error() == Some(libc::ENOTDIR) {
            return Ok(());
        }
        return Err(err);
    }
    wd_to_rel.insert(wd, rel);
    Ok(())
}

fn watch_tree_recursive(
    inotify_fd: RawFd,
    root: &Path,
    start_dir: &Path,
    wd_to_rel: &mut HashMap<libc::c_int, String>,
    stopped: &AtomicBool,
    record_entries: Option<&Arc<Mutex<DirtyJournal>>>,
) -> std::io::Result<()> {
    let start_rel = start_dir
        .strip_prefix(root)
        .map(|p| p.to_string_lossy().replace('\\', "/"))
        .unwrap_or_default();
    if !start_rel.is_empty() && should_skip_watch_path(&start_rel) {
        return Ok(());
    }
    let mut stack: Vec<(PathBuf, String)> = vec![(start_dir.to_path_buf(), start_rel)];
    while let Some((dir_path, dir_rel)) = stack.pop() {
        if stopped.load(Ordering::Acquire) {
            return Ok(());
        }
        add_dir_watch(inotify_fd, &dir_path, dir_rel.clone(), wd_to_rel)?;
        let rd = match std::fs::read_dir(&dir_path) {
            Ok(rd) => rd,
            Err(e)
                if e.kind() == std::io::ErrorKind::NotFound
                    || e.raw_os_error() == Some(libc::ENOTDIR) =>
            {
                continue;
            }
            Err(e) => return Err(e),
        };
        for entry_res in rd {
            if stopped.load(Ordering::Acquire) {
                return Ok(());
            }
            let Ok(entry) = entry_res else {
                continue;
            };
            let name = entry.file_name().to_string_lossy().into_owned();
            let rel = if dir_rel.is_empty() {
                name
            } else {
                format!("{dir_rel}/{name}")
            };
            if should_skip_watch_path(&rel) {
                continue;
            }
            // `file_type()` does not follow symlinks on Unix.
            let Ok(ft) = entry.file_type() else {
                continue;
            };
            if ft.is_dir() {
                stack.push((entry.path(), rel));
            } else if let Some(journal) = record_entries {
                if let Ok(mut j) = journal.lock() {
                    j.dirty_paths.insert(rel.clone());
                    j.all_touched_paths.insert(rel);
                }
            }
        }
    }
    Ok(())
}

#[repr(C, align(8))]
struct AlignedBuf([u8; 64 * 1024]);

fn run_watcher_loop(
    inotify_fd: OwnedFd,
    wake_fd: Arc<OwnedFd>,
    root: PathBuf,
    journal: Arc<Mutex<DirtyJournal>>,
    cookie_tx: std::sync::mpsc::Sender<()>,
    stopped: Arc<AtomicBool>,
) {
    let inotify_raw = inotify_fd.as_raw_fd();
    let wake_raw = wake_fd.as_raw_fd();
    let mut wd_to_rel: HashMap<libc::c_int, String> = HashMap::new();
    let bg_start = Instant::now();
    let init_res = watch_tree_recursive(inotify_raw, &root, &root, &mut wd_to_rel, &stopped, None);
    vepo_project::trace_slot_phase("watcher_bg", bg_start);

    if let Ok(mut j) = journal.lock() {
        let was_registering = j.watcher_registering;
        j.watcher_registering = false;
        if was_registering {
            j.needs_rescan = true;
            j.rescan_gen = j.rescan_gen.wrapping_add(1);
            // This rescan only covers writes made before their directory's watch existed; the
            // lease may settle it with a `git status` scan (see `reconcile_pending_rescan`).
            j.registration_rescan_gen = Some(j.rescan_gen);
        }
        if init_res.is_err() {
            j.watcher_dead = true;
            j.needs_rescan = true;
            j.rescan_gen = j.rescan_gen.wrapping_add(1);
            j.had_incomplete_scan = true;
        }
    }
    if init_res.is_err() || stopped.load(Ordering::Acquire) {
        return;
    }

    let mut buf = AlignedBuf([0u8; 64 * 1024]);
    let event_hdr_size = std::mem::size_of::<libc::inotify_event>();

    while !stopped.load(Ordering::Acquire) {
        let mut fds = [
            libc::pollfd {
                fd: inotify_raw,
                events: libc::POLLIN,
                revents: 0,
            },
            libc::pollfd {
                fd: wake_raw,
                events: libc::POLLIN,
                revents: 0,
            },
        ];
        // SAFETY: `fds` is a valid 2-element pollfd array.
        let rc = unsafe { libc::poll(fds.as_mut_ptr(), 2, 1000) };
        if rc < 0 {
            let err = std::io::Error::last_os_error();
            if err.kind() == std::io::ErrorKind::Interrupted {
                continue;
            }
            mark_watcher_dead(&journal);
            break;
        }
        if rc == 0 {
            continue;
        }
        if (fds[1].revents & (libc::POLLIN | libc::POLLNVAL | libc::POLLHUP | libc::POLLERR)) != 0
            || stopped.load(Ordering::Acquire)
        {
            break;
        }
        if (fds[0].revents & (libc::POLLERR | libc::POLLHUP | libc::POLLNVAL)) != 0 {
            mark_watcher_dead(&journal);
            break;
        }
        if (fds[0].revents & libc::POLLIN) == 0 {
            continue;
        }

        loop {
            // SAFETY: reading into our aligned buffer from valid `inotify_raw`.
            let n = unsafe {
                libc::read(
                    inotify_raw,
                    buf.0.as_mut_ptr().cast::<libc::c_void>(),
                    buf.0.len(),
                )
            };
            if n < 0 {
                let err = std::io::Error::last_os_error();
                if err.kind() == std::io::ErrorKind::WouldBlock
                    || err.kind() == std::io::ErrorKind::Interrupted
                {
                    break;
                }
                mark_watcher_dead(&journal);
                return;
            }
            if n == 0 {
                break;
            }
            let n = n as usize;
            let mut offset = 0usize;
            while offset + event_hdr_size <= n {
                // SAFETY: `buf.0` is 8-byte aligned and kernel guarantees `inotify_event` alignment.
                let ev = unsafe {
                    std::ptr::read_unaligned(
                        buf.0.as_ptr().add(offset).cast::<libc::inotify_event>(),
                    )
                };
                let name_start = offset + event_hdr_size;
                let name_end = (name_start + ev.len as usize).min(n);
                offset = name_end;

                if (ev.mask & libc::IN_Q_OVERFLOW) != 0 {
                    if let Ok(mut j) = journal.lock() {
                        j.needs_rescan = true;
                        j.rescan_gen = j.rescan_gen.wrapping_add(1);
                        j.had_incomplete_scan = true;
                    }
                    continue;
                }
                if (ev.mask & libc::IN_IGNORED) != 0 {
                    wd_to_rel.remove(&ev.wd);
                    continue;
                }

                let Some(parent_rel) = wd_to_rel.get(&ev.wd).cloned() else {
                    continue;
                };
                let name = if ev.len > 0 && name_start < name_end {
                    let slice = &buf.0[name_start..name_end];
                    let nul_pos = slice.iter().position(|&b| b == 0).unwrap_or(slice.len());
                    OsStr::from_bytes(&slice[..nul_pos])
                        .to_string_lossy()
                        .into_owned()
                } else {
                    String::new()
                };
                let rel = if parent_rel.is_empty() {
                    name
                } else if name.is_empty() {
                    parent_rel
                } else {
                    format!("{parent_rel}/{name}")
                };

                if rel == ".vepo-slot-cookie" {
                    // CREATE and MODIFY can arrive in separate reads. Only the close
                    // acknowledges this barrier, once, after the entire write.
                    if ev.mask & libc::IN_CLOSE_WRITE != 0 {
                        let _ = cookie_tx.send(());
                    }
                    continue;
                }
                if should_skip_watch_path(&rel) {
                    continue;
                }

                if (ev.mask & libc::IN_ISDIR) != 0 {
                    if (ev.mask & libc::IN_MOVED_FROM) != 0 {
                        if let Ok(mut j) = journal.lock() {
                            j.needs_rescan = true;
                            j.rescan_gen = j.rescan_gen.wrapping_add(1);
                        }
                        let prefix = format!("{rel}/");
                        let stale_wds: Vec<libc::c_int> = wd_to_rel
                            .iter()
                            .filter(|(_, p)| p.as_str() == rel || p.starts_with(&prefix))
                            .map(|(&wd, _)| wd)
                            .collect();
                        for wd in stale_wds {
                            wd_to_rel.remove(&wd);
                            // SAFETY: `inotify_raw` is valid and `wd` was registered on it.
                            unsafe {
                                libc::inotify_rm_watch(inotify_raw, wd);
                            }
                        }
                    }
                    if (ev.mask & (libc::IN_CREATE | libc::IN_MOVED_TO)) != 0 {
                        let new_dir = root.join(&rel);
                        if watch_tree_recursive(
                            inotify_raw,
                            &root,
                            &new_dir,
                            &mut wd_to_rel,
                            &stopped,
                            Some(&journal),
                        )
                        .is_err()
                        {
                            if let Ok(mut j) = journal.lock() {
                                j.needs_rescan = true;
                                j.rescan_gen = j.rescan_gen.wrapping_add(1);
                                j.had_incomplete_scan = true;
                            }
                        }
                    }
                    continue;
                }

                if (ev.mask & MUTATION_MASK) != 0 {
                    if let Ok(mut j) = journal.lock() {
                        j.dirty_paths.insert(rel.clone());
                        j.all_touched_paths.insert(rel);
                    }
                }
            }
        }
    }
}

/// Keep at most one outstanding write. After a timeout a delayed CLOSE_WRITE
/// must be consumed before another cookie can be issued. Until then the
/// caller scans the Slot. An overflow can therefore cost scans, never edits.
#[derive(Default)]
pub(crate) struct CookieBarrier {
    pending: std::cell::Cell<bool>,
}
impl CookieBarrier {
    pub(crate) fn wait(
        &self,
        path: &Path,
        seq: u64,
        rx: &std::sync::mpsc::Receiver<()>,
        timeout: std::time::Duration,
    ) -> bool {
        use std::io::Write;
        use std::os::unix::fs::OpenOptionsExt;
        if self.pending.get() && rx.try_recv().is_err() {
            return false;
        }
        self.pending.set(false);
        while rx.try_recv().is_ok() {}
        let Ok(mut file) = std::fs::OpenOptions::new()
            .create(true)
            .truncate(true)
            .write(true)
            .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
            .open(path)
        else {
            return false;
        };
        self.pending.set(true);
        let written = file.write_all(&seq.to_le_bytes()).is_ok();
        drop(file);
        if rx.recv_timeout(timeout).is_err() {
            return false;
        }
        self.pending.set(false);
        written
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::BTreeSet;
    use std::os::unix::fs::PermissionsExt;
    use std::time::Duration;
    use tempfile::TempDir;

    fn make_journal(registering: bool) -> Arc<Mutex<DirtyJournal>> {
        Arc::new(Mutex::new(DirtyJournal {
            dirty_paths: BTreeSet::new(),
            all_touched_paths: BTreeSet::new(),
            needs_rescan: registering,
            rescan_gen: u64::from(registering),
            had_incomplete_scan: false,
            watcher_registering: registering,
            watcher_dead: false,
            registration_rescan_gen: None,
        }))
    }

    fn wait_registered(journal: &Arc<Mutex<DirtyJournal>>) {
        let deadline = Instant::now() + Duration::from_secs(5);
        while Instant::now() < deadline {
            if !journal.lock().unwrap().watcher_registering {
                return;
            }
            std::thread::sleep(Duration::from_millis(5));
        }
        panic!("timed out waiting for linux watcher registration");
    }

    #[test]
    fn only_close_completes_a_cookie_write() {
        use std::io::Write;
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let journal = make_journal(true);
        let (tx, rx) = std::sync::mpsc::channel();
        let _watcher = LinuxInotifyWatcher::spawn(root.clone(), Arc::clone(&journal), tx).unwrap();
        wait_registered(&journal);
        let mut file = std::fs::File::create(root.join(".vepo-slot-cookie")).unwrap();
        file.write_all(b"barrier").unwrap();
        assert!(rx.recv_timeout(Duration::from_millis(80)).is_err());
        drop(file);
        rx.recv_timeout(Duration::from_secs(2)).unwrap();
        assert!(rx.recv_timeout(Duration::from_millis(80)).is_err());
    }

    #[test]
    fn late_close_cannot_acknowledge_a_later_checkpoint() {
        let tmp = TempDir::new().unwrap();
        let path = tmp.path().join(".vepo-slot-cookie");
        let barrier = CookieBarrier::default();
        let (tx, rx) = std::sync::mpsc::channel();
        assert!(!barrier.wait(&path, 1, &rx, Duration::ZERO));
        assert!(!barrier.wait(&path, 2, &rx, Duration::ZERO));
        assert_eq!(std::fs::read(&path).unwrap(), 1u64.to_le_bytes());
        tx.send(()).unwrap();
        assert!(!barrier.wait(&path, 3, &rx, Duration::ZERO));
        assert_eq!(std::fs::read(&path).unwrap(), 3u64.to_le_bytes());
    }

    fn flush_events(root: &Path, cookie_rx: &std::sync::mpsc::Receiver<()>, seq: u64) {
        while cookie_rx.try_recv().is_ok() {}
        std::fs::write(root.join(".vepo-slot-cookie"), seq.to_le_bytes()).unwrap();
        cookie_rx
            .recv_timeout(Duration::from_secs(2))
            .expect("cookie barrier did not arrive");
    }

    #[test]
    fn tracks_file_create_modify_delete_rename_in_root_and_nested_subdirs() {
        let tmp = TempDir::new().unwrap();
        let root = std::fs::canonicalize(tmp.path()).unwrap();
        let journal = make_journal(true);
        let (tx, rx) = std::sync::mpsc::channel();
        let _watcher = LinuxInotifyWatcher::spawn(root.clone(), Arc::clone(&journal), tx).unwrap();
        wait_registered(&journal);

        // Root file create, modify, rename, delete.
        std::fs::write(root.join("a.txt"), "v1").unwrap();
        std::fs::write(root.join("a.txt"), "v2").unwrap();
        std::fs::rename(root.join("a.txt"), root.join("b.txt")).unwrap();
        std::fs::remove_file(root.join("b.txt")).unwrap();
        flush_events(&root, &rx, 1);

        {
            let j = journal.lock().unwrap();
            assert!(j.dirty_paths.contains("a.txt"));
            assert!(j.dirty_paths.contains("b.txt"));
            assert!(j.all_touched_paths.contains("a.txt"));
            assert!(j.all_touched_paths.contains("b.txt"));
        }

        // Nested newly-created subdirectory and file inside it.
        {
            let mut j = journal.lock().unwrap();
            j.dirty_paths.clear();
            j.all_touched_paths.clear();
        }
        std::fs::create_dir_all(root.join("nested/deep")).unwrap();
        std::fs::write(root.join("nested/deep/file.rs"), "fn main() {}").unwrap();
        flush_events(&root, &rx, 2);

        {
            let j = journal.lock().unwrap();
            assert!(
                j.dirty_paths.contains("nested/deep/file.rs"),
                "expected nested/deep/file.rs in {:?}",
                j.dirty_paths
            );
            assert!(j.all_touched_paths.contains("nested/deep/file.rs"));
            assert!(!j.dirty_paths.contains("nested"));
            assert!(!j.dirty_paths.contains("nested/deep"));
            assert!(!j.all_touched_paths.contains("nested"));
            assert!(!j.all_touched_paths.contains("nested/deep"));
        }
    }

    #[test]
    fn dir_attrib_and_touch_never_enter_dirty_or_all_touched_paths() {
        let tmp = TempDir::new().unwrap();
        let root = std::fs::canonicalize(tmp.path()).unwrap();
        std::fs::create_dir_all(root.join("src")).unwrap();
        std::fs::write(root.join("src/lib.rs"), "pub fn x() {}").unwrap();

        let journal = make_journal(true);
        let (tx, rx) = std::sync::mpsc::channel();
        let _watcher = LinuxInotifyWatcher::spawn(root.clone(), Arc::clone(&journal), tx).unwrap();
        wait_registered(&journal);
        flush_events(&root, &rx, 1);

        {
            let mut j = journal.lock().unwrap();
            j.dirty_paths.clear();
            j.all_touched_paths.clear();
        }

        // Trigger IN_ATTRIB | IN_ISDIR via chmod and `touch`.
        std::fs::set_permissions(root.join("src"), std::fs::Permissions::from_mode(0o755)).unwrap();
        let status = std::process::Command::new("touch")
            .arg(root.join("src"))
            .status()
            .unwrap();
        assert!(status.success());
        std::fs::create_dir_all(root.join("newdir")).unwrap();
        std::fs::set_permissions(root.join("newdir"), std::fs::Permissions::from_mode(0o755))
            .unwrap();
        flush_events(&root, &rx, 2);

        let j = journal.lock().unwrap();
        assert!(
            !j.dirty_paths.contains("src"),
            "src must not enter dirty_paths: {:?}",
            j.dirty_paths
        );
        assert!(
            !j.all_touched_paths.contains("src"),
            "src must not enter all_touched_paths: {:?}",
            j.all_touched_paths
        );
        assert!(!j.dirty_paths.contains("newdir"));
        assert!(!j.all_touched_paths.contains("newdir"));
    }

    #[test]
    fn dir_rename_and_move_out_trigger_rescan_and_drop_stale_watches() {
        let tmp = TempDir::new().unwrap();
        let external = TempDir::new().unwrap();
        let root = std::fs::canonicalize(tmp.path()).unwrap();
        let ext_root = std::fs::canonicalize(external.path()).unwrap();

        std::fs::create_dir_all(root.join("dir_a/sub")).unwrap();
        std::fs::write(root.join("dir_a/sub/inside.txt"), "hello").unwrap();

        let journal = make_journal(true);
        let (tx, rx) = std::sync::mpsc::channel();
        let _watcher = LinuxInotifyWatcher::spawn(root.clone(), Arc::clone(&journal), tx).unwrap();
        wait_registered(&journal);
        flush_events(&root, &rx, 1);

        // Intra-slot rename: dir_a -> dir_b.
        let gen_before_rename = {
            let mut j = journal.lock().unwrap();
            j.needs_rescan = false;
            j.dirty_paths.clear();
            j.all_touched_paths.clear();
            j.rescan_gen
        };
        std::fs::rename(root.join("dir_a"), root.join("dir_b")).unwrap();
        flush_events(&root, &rx, 2);

        {
            let j = journal.lock().unwrap();
            assert!(j.needs_rescan, "dir rename must set needs_rescan");
            assert!(
                j.rescan_gen > gen_before_rename,
                "dir rename must bump rescan_gen"
            );
            assert!(
                j.all_touched_paths.contains("dir_b/sub/inside.txt"),
                "moved-in file should be recorded: {:?}",
                j.all_touched_paths
            );
            assert!(!j.all_touched_paths.contains("dir_a"));
            assert!(!j.all_touched_paths.contains("dir_b"));
        }

        // Move out of slot: dir_b -> external/moved_out.
        let gen_before_move_out = {
            let mut j = journal.lock().unwrap();
            j.needs_rescan = false;
            j.dirty_paths.clear();
            j.all_touched_paths.clear();
            j.rescan_gen
        };
        let moved_out = ext_root.join("moved_out");
        std::fs::rename(root.join("dir_b"), &moved_out).unwrap();
        flush_events(&root, &rx, 3);

        {
            let mut j = journal.lock().unwrap();
            assert!(j.needs_rescan, "move-out must set needs_rescan");
            assert!(
                j.rescan_gen > gen_before_move_out,
                "move-out must bump rescan_gen"
            );
            j.dirty_paths.clear();
            j.all_touched_paths.clear();
        }

        // Edits inside the moved-out directory must NOT be misattributed to `dir_b/...`.
        std::fs::write(moved_out.join("sub/external_edit.txt"), "outside").unwrap();
        flush_events(&root, &rx, 4);

        let j = journal.lock().unwrap();
        assert!(
            j.dirty_paths.is_empty(),
            "stale watches leaked external edits into dirty_paths: {:?}",
            j.dirty_paths
        );
    }

    #[test]
    fn watcher_registering_transition_increments_rescan_gen() {
        let tmp = TempDir::new().unwrap();
        let root = std::fs::canonicalize(tmp.path()).unwrap();
        let journal = make_journal(true);
        let initial_gen = journal.lock().unwrap().rescan_gen;
        let (tx, _rx) = std::sync::mpsc::channel();
        let _watcher = LinuxInotifyWatcher::spawn(root, Arc::clone(&journal), tx).unwrap();
        wait_registered(&journal);

        let j = journal.lock().unwrap();
        assert!(!j.watcher_registering);
        assert!(
            j.needs_rescan,
            "needs_rescan must stay true until rescanned"
        );
        assert!(
            j.rescan_gen > initial_gen,
            "rescan_gen must increment on watcher_registering false transition (was {initial_gen}, now {})",
            j.rescan_gen
        );
        assert_eq!(
            j.registration_rescan_gen,
            Some(j.rescan_gen),
            "the pending rescan must be marked as the registration rescan so the lease can settle it"
        );
    }

    #[test]
    fn init_error_marks_watcher_dead_and_preserves_rescan() {
        let journal = make_journal(true);
        let (tx, _rx) = std::sync::mpsc::channel();
        // Path with interior NUL triggers an immediate `InvalidInput` error in `add_dir_watch`.
        let bad_root = PathBuf::from("/tmp/vepo-bad\0root");
        let _watcher = LinuxInotifyWatcher::spawn(bad_root, Arc::clone(&journal), tx).unwrap();
        wait_registered(&journal);

        let j = journal.lock().unwrap();
        assert!(!j.watcher_registering);
        assert!(j.watcher_dead, "watcher_dead must be set on init error");
        assert!(j.needs_rescan, "needs_rescan must be set on init error");
        assert!(
            j.had_incomplete_scan,
            "had_incomplete_scan must be set on init error"
        );
    }
}
