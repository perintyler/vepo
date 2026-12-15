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
use std::os::unix::ffi::OsStrExt;
use std::os::unix::io::RawFd;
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
    | libc::IN_DONT_FOLLOW;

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
    wake_fd: RawFd,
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
        // SAFETY: standard Linux syscalls with valid flags.
        let inotify_fd = unsafe { libc::inotify_init1(libc::IN_NONBLOCK | libc::IN_CLOEXEC) };
        if inotify_fd < 0 {
            return Err(std::io::Error::last_os_error());
        }
        // SAFETY: standard Linux syscall with valid flags.
        let wake_fd = unsafe { libc::eventfd(0, libc::EFD_NONBLOCK | libc::EFD_CLOEXEC) };
        if wake_fd < 0 {
            let err = std::io::Error::last_os_error();
            unsafe {
                libc::close(inotify_fd);
            }
            return Err(err);
        }

        let stopped = Arc::new(AtomicBool::new(false));
        let bg_stopped = Arc::clone(&stopped);
        let spawn_res = std::thread::Builder::new()
            .name("vepo-inotify".to_string())
            .spawn(move || {
                run_watcher_loop(inotify_fd, wake_fd, root, journal, cookie_tx, bg_stopped);
                // SAFETY: thread owns `inotify_fd`; `wake_fd` is closed in Drop after signaling,
                // wait — avoid closing `wake_fd` twice by duplicating or letting Drop close it.
                unsafe {
                    libc::close(inotify_fd);
                }
            });
        let handle = match spawn_res {
            Ok(h) => h,
            Err(e) => {
                unsafe {
                    libc::close(inotify_fd);
                    libc::close(wake_fd);
                }
                return Err(e);
            }
        };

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
        // SAFETY: `wake_fd` is a valid eventfd owned by `Self` until closed after thread join.
        unsafe {
            let _ = libc::write(
                self.wake_fd,
                (&one as *const u64).cast::<libc::c_void>(),
                std::mem::size_of::<u64>(),
            );
        }
        if let Some(handle) = self.join.take() {
            let _ = handle.join();
        }
        // SAFETY: background thread has exited so no other thread uses `wake_fd`.
        unsafe {
            libc::close(self.wake_fd);
        }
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
        // Vanished directories during walk are harmless.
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
        let Ok(rd) = std::fs::read_dir(&dir_path) else {
            continue;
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
                stack.push((entry.path(), rel.clone()));
            }
            if let Some(journal) = record_entries {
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
    inotify_fd: RawFd,
    wake_fd: RawFd,
    root: PathBuf,
    journal: Arc<Mutex<DirtyJournal>>,
    cookie_tx: std::sync::mpsc::Sender<()>,
    stopped: Arc<AtomicBool>,
) {
    let mut wd_to_rel: HashMap<libc::c_int, String> = HashMap::new();
    let bg_start = Instant::now();
    let init_res = watch_tree_recursive(inotify_fd, &root, &root, &mut wd_to_rel, &stopped, None);
    vepo_project::trace_slot_phase("watcher_bg", bg_start);

    if let Ok(mut j) = journal.lock() {
        j.watcher_registering = false;
        if init_res.is_err() {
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
                fd: inotify_fd,
                events: libc::POLLIN,
                revents: 0,
            },
            libc::pollfd {
                fd: wake_fd,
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
        if (fds[0].revents & libc::POLLIN) == 0 {
            continue;
        }

        loop {
            // SAFETY: reading into our aligned buffer from valid `inotify_fd`.
            let n = unsafe {
                libc::read(
                    inotify_fd,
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
                if let Ok(mut j) = journal.lock() {
                    j.needs_rescan = true;
                    j.rescan_gen = j.rescan_gen.wrapping_add(1);
                    j.had_incomplete_scan = true;
                }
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
                    let _ = cookie_tx.send(());
                    continue;
                }
                if should_skip_watch_path(&rel) {
                    continue;
                }

                if (ev.mask & libc::IN_ISDIR) != 0
                    && (ev.mask & (libc::IN_CREATE | libc::IN_MOVED_TO)) != 0
                {
                    let new_dir = root.join(&rel);
                    if let Err(_) = watch_tree_recursive(
                        inotify_fd,
                        &root,
                        &new_dir,
                        &mut wd_to_rel,
                        &stopped,
                        Some(&journal),
                    ) {
                        if let Ok(mut j) = journal.lock() {
                            j.needs_rescan = true;
                            j.rescan_gen = j.rescan_gen.wrapping_add(1);
                            j.had_incomplete_scan = true;
                        }
                    }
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
