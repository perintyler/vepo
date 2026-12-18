//! Linux adapter for the same copy-on-write engine used by FSKit.
//! FUSE reserves inode 1 for the root, FSKit reserves 2.
use crate::vfs_engine::{SetAttrReq, VfsAttr, VfsEngine, VfsError, VfsItemKind, ROOT_INO};
use fuser::*;
use std::ffi::OsStr;
use std::path::Path;
use std::sync::{Arc, Mutex};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

pub(crate) struct Fuse {
    engine: Arc<Mutex<VfsEngine>>,
    no_open: bool,
}

impl Fuse {
    pub(crate) fn new(engine: Arc<Mutex<VfsEngine>>) -> Self {
        Self {
            engine,
            no_open: false,
        }
    }
}

const TTL: Duration = Duration::from_secs(1);

fn ino(id: u64) -> u64 {
    if id == 1 {
        ROOT_INO
    } else {
        id
    }
}
fn external(id: u64) -> u64 {
    if id == ROOT_INO {
        1
    } else {
        id
    }
}
fn kind(k: VfsItemKind) -> FileType {
    match k {
        VfsItemKind::File => FileType::RegularFile,
        VfsItemKind::Directory => FileType::Directory,
        VfsItemKind::Symlink => FileType::Symlink,
    }
}
fn attr(a: VfsAttr) -> FileAttr {
    let time = |s: i64, n| UNIX_EPOCH + Duration::new(s.max(0) as u64, n);
    FileAttr {
        ino: external(a.ino),
        size: a.size,
        blocks: a.size.div_ceil(512),
        atime: time(a.atime_sec, a.atime_nsec),
        mtime: time(a.mtime_sec, a.mtime_nsec),
        ctime: time(a.ctime_sec, a.ctime_nsec),
        crtime: UNIX_EPOCH,
        kind: kind(a.kind),
        perm: a.mode as u16,
        nlink: a.nlink,
        uid: a.uid,
        gid: a.gid,
        rdev: 0,
        blksize: 4096,
        flags: 0,
    }
}

fn name(s: &OsStr) -> Result<&str, VfsError> {
    s.to_str()
        .ok_or_else(|| VfsError::InvalidArgument("non-UTF8 name".into()))
}
macro_rules! respond {
    ($reply:ident, $result:expr) => {
        match $result {
            Ok(value) => value,
            Err(e) => return $reply.error(e.errno()),
        }
    };
}

impl Filesystem for Fuse {
    fn init(&mut self, _: &Request, config: &mut KernelConfig) -> Result<(), libc::c_int> {
        // Each pinned Linux mount owns its inodes for its lifetime. Even on
        // writable mounts, changes go through this kernel and replacements
        // detach the old inode. A live host lower cannot keep cached pages.
        self.no_open = self.engine.lock().unwrap().pinned()
            && config
                .add_capabilities(consts::FUSE_NO_OPEN_SUPPORT)
                .is_ok();
        Ok(())
    }

    fn open(&mut self, _: &Request, _: u64, _: i32, reply: ReplyOpen) {
        // DefaultPermissions checks access and we keep no file handles.
        // ENOSYS tells supporting kernels to retain pages across opens and
        // skip subsequent OPEN and RELEASE requests for regular files.
        if self.no_open {
            reply.error(libc::ENOSYS);
        } else {
            reply.opened(0, 0);
        }
    }

    fn lookup(&mut self, _: &Request, parent: u64, n: &OsStr, reply: ReplyEntry) {
        let a = respond!(
            reply,
            self.engine
                .lock()
                .unwrap()
                .lookup(ino(parent), respond!(reply, name(n)))
        );
        reply.entry(&TTL, &attr(a), 0);
    }
    fn getattr(&mut self, _: &Request, id: u64, _: Option<u64>, reply: ReplyAttr) {
        let a = respond!(reply, self.engine.lock().unwrap().getattr(ino(id)));
        reply.attr(&TTL, &attr(a));
    }
    fn setattr(
        &mut self,
        _: &Request,
        id: u64,
        mode: Option<u32>,
        uid: Option<u32>,
        gid: Option<u32>,
        size: Option<u64>,
        _: Option<TimeOrNow>,
        mtime: Option<TimeOrNow>,
        _: Option<SystemTime>,
        _: Option<u64>,
        _: Option<SystemTime>,
        _: Option<SystemTime>,
        _: Option<SystemTime>,
        _: Option<u32>,
        reply: ReplyAttr,
    ) {
        if uid.is_some() || gid.is_some() {
            return reply.error(libc::EPERM);
        }
        let time = mtime.map(|m| {
            match m {
                TimeOrNow::Now => SystemTime::now(),
                TimeOrNow::SpecificTime(t) => t,
            }
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
        });
        let req = SetAttrReq {
            mode,
            size,
            mtime_sec: time.map(|t| t.as_secs() as i64),
            mtime_nsec: time.map(|t| t.subsec_nanos()),
        };
        let a = respond!(reply, self.engine.lock().unwrap().setattr(ino(id), &req));
        reply.attr(&TTL, &attr(a));
    }
    fn readdir(&mut self, _: &Request, id: u64, _: u64, offset: i64, mut reply: ReplyDirectory) {
        let mut engine = self.engine.lock().unwrap();
        let dir = respond!(reply, engine.getattr(ino(id)));
        if offset == 0 && reply.add(id, 1, FileType::Directory, ".") {
            return reply.ok();
        }
        if offset < 2 && reply.add(external(dir.parent_ino), 2, FileType::Directory, "..") {
            return reply.ok();
        }
        let (entries, _) = respond!(
            reply,
            engine.readdir(ino(id), (offset - 2).max(0) as u64, 0)
        );
        for e in entries {
            if reply.add(
                external(e.ino),
                e.next_cookie as i64 + 2,
                kind(e.kind),
                e.name,
            ) {
                break;
            }
        }
        reply.ok();
    }
    fn read(
        &mut self,
        _: &Request,
        id: u64,
        _: u64,
        offset: i64,
        size: u32,
        _: i32,
        _: Option<u64>,
        reply: ReplyData,
    ) {
        let data = respond!(
            reply,
            self.engine
                .lock()
                .unwrap()
                .read(ino(id), offset as u64, size as usize)
        );
        reply.data(&data);
    }
    fn readlink(&mut self, _: &Request, id: u64, reply: ReplyData) {
        let link = respond!(reply, self.engine.lock().unwrap().readlink(ino(id)));
        reply.data(link.as_bytes());
    }
    fn write(
        &mut self,
        _: &Request,
        id: u64,
        _: u64,
        offset: i64,
        data: &[u8],
        _: u32,
        _: i32,
        _: Option<u64>,
        reply: ReplyWrite,
    ) {
        let count = respond!(
            reply,
            self.engine
                .lock()
                .unwrap()
                .write(ino(id), offset as u64, data)
        );
        reply.written(count as u32);
    }
    fn create(
        &mut self,
        _: &Request,
        parent: u64,
        n: &OsStr,
        mode: u32,
        _: u32,
        _: i32,
        reply: ReplyCreate,
    ) {
        let a = respond!(
            reply,
            self.engine
                .lock()
                .unwrap()
                .create_file(ino(parent), respond!(reply, name(n)), mode)
        );
        reply.created(&TTL, &attr(a), 0, 0, 0);
    }
    fn mkdir(&mut self, _: &Request, parent: u64, n: &OsStr, mode: u32, _: u32, reply: ReplyEntry) {
        let a = respond!(
            reply,
            self.engine
                .lock()
                .unwrap()
                .mkdir(ino(parent), respond!(reply, name(n)), mode)
        );
        reply.entry(&TTL, &attr(a), 0);
    }
    fn unlink(&mut self, _: &Request, parent: u64, n: &OsStr, reply: ReplyEmpty) {
        respond!(
            reply,
            self.engine
                .lock()
                .unwrap()
                .remove(ino(parent), respond!(reply, name(n)))
        );
        reply.ok();
    }
    fn rmdir(&mut self, req: &Request, parent: u64, n: &OsStr, reply: ReplyEmpty) {
        self.unlink(req, parent, n, reply);
    }
    fn rename(
        &mut self,
        _: &Request,
        parent: u64,
        n: &OsStr,
        newparent: u64,
        newname: &OsStr,
        flags: u32,
        reply: ReplyEmpty,
    ) {
        if flags != 0 {
            return reply.error(libc::EINVAL);
        }
        respond!(
            reply,
            self.engine.lock().unwrap().rename(
                ino(parent),
                respond!(reply, name(n)),
                ino(newparent),
                respond!(reply, name(newname))
            )
        );
        reply.ok();
    }
    fn symlink(&mut self, _: &Request, parent: u64, n: &OsStr, target: &Path, reply: ReplyEntry) {
        let a = respond!(
            reply,
            self.engine.lock().unwrap().symlink(
                ino(parent),
                respond!(reply, name(n)),
                respond!(reply, name(target.as_os_str()))
            )
        );
        reply.entry(&TTL, &attr(a), 0);
    }
    fn statfs(&mut self, _: &Request, _: u64, reply: ReplyStatfs) {
        let s = self.engine.lock().unwrap().statfs();
        reply.statfs(
            s.total_blocks,
            s.free_blocks,
            s.avail_blocks,
            s.total_files,
            s.free_files,
            s.block_size,
            255,
            s.block_size,
        );
    }
}
