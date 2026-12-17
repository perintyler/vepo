//! Unprivileged FUSE can leave a disconnected mount after SIGKILL. Each
//! attempt owns one locked directory and one uniquely labelled child mount.
//! Never recursively remove a mountpoint or unmount an unrecognised volume.
use anyhow::{ensure, Context, Result};
use std::{
    fs::{self, File},
    io::ErrorKind,
    os::unix::fs::{MetadataExt, OpenOptionsExt},
    path::{Path, PathBuf},
    process::Command,
};

pub(super) struct Attempt {
    owner: File,
    dir: PathBuf,
    pub name: String,
}

impl Drop for Attempt {
    fn drop(&mut self) {
        // Between fork and exec another thread's child can temporarily hold
        // a duplicate of this descriptor. Closing our copy alone can leave
        // the next recovery scan seeing an owner that has already finished.
        let _ = self.owner.unlock();
    }
}

impl Attempt {
    pub fn begin(parent: &Path) -> Result<Self> {
        fs::create_dir_all(parent)?;
        let parent = parent.canonicalize()?;
        // Serialize only registration and recovery, never user execution.
        let registry = File::open(&parent)?;
        registry.lock()?;
        for entry in fs::read_dir(&parent)? {
            let entry = entry?;
            let name = entry.file_name().to_string_lossy().into_owned();
            if !name
                .strip_prefix("vepo-")
                .is_some_and(|s| s.len() == 16 && s.bytes().all(|c| c.is_ascii_hexdigit()))
            {
                continue;
            }
            let dir = entry.path();
            let owner = match File::options()
                .read(true)
                .custom_flags(libc::O_DIRECTORY | libc::O_NOFOLLOW)
                .open(&dir)
            {
                Ok(file) => file,
                Err(e) if e.kind() == ErrorKind::NotFound => continue,
                Err(e) => return Err(e.into()),
            };
            match owner.try_lock() {
                Err(std::fs::TryLockError::WouldBlock) => continue,
                Err(std::fs::TryLockError::Error(e)) => return Err(e.into()),
                Ok(()) => {}
            }
            let dead = Self { owner, dir, name };
            dead.recover()?;
        }
        let name = format!("vepo-{}", vepo_core::events::new_op_id());
        let dir = parent.join(&name);
        fs::create_dir(&dir)?;
        let owner = File::open(&dir)?;
        owner.lock()?;
        let run = Self { owner, dir, name };
        fs::create_dir(run.path())?;
        Ok(run)
    }

    pub fn path(&self) -> PathBuf {
        self.dir.join("root")
    }

    /// remove_dir fails on both a busy mount and unexpected files. Only
    /// attempt lazy detach when mountinfo confirms our FUSE label and path.
    fn recover(&self) -> Result<()> {
        // The owner can retire after we open its directory and before
        // we acquire its lock. A removed directory needs no recovery.
        if self.owner.metadata()?.nlink() == 0 {
            return Ok(());
        }
        let root = self.path();
        let path = root
            .to_str()
            .context("non-UTF8 mount path")?
            .replace('\\', "\\134")
            .replace(' ', "\\040")
            .replace('\t', "\\011")
            .replace('\n', "\\012");
        for line in fs::read_to_string("/proc/self/mountinfo")?.lines() {
            if line.split_whitespace().nth(4) != Some(path.as_str()) {
                continue;
            }
            let (_, source) = line.split_once(" - ").context("invalid mount record")?;
            ensure!(
                source.starts_with(&format!("fuse {} ", self.name)),
                "unexpected volume on {path}"
            );
            ensure!(
                Command::new("/usr/bin/fusermount3")
                    .arg("-uz")
                    .arg(&root)
                    .status()?
                    .success(),
                "cannot detach abandoned virtual diagnostic {path}"
            );
        }
        self.retire()
    }

    pub fn retire(&self) -> Result<()> {
        match fs::remove_dir(self.path()) {
            Err(e) if e.kind() == ErrorKind::NotFound => (),
            result => result?,
        }
        fs::remove_dir(&self.dir)?;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn virtual_source_recovery_racing_successful_retirement() {
        let tmp = tempfile::tempdir().unwrap();
        let run = Attempt::begin(tmp.path()).unwrap();
        let scan = Attempt {
            owner: File::open(&run.dir).unwrap(),
            dir: run.dir.clone(),
            name: run.name.clone(),
        };
        run.retire().unwrap();
        drop(run);
        scan.owner.try_lock().unwrap();
        scan.recover().unwrap();
        assert!(!scan.dir.exists());
    }

    #[test]
    fn restart_only_reclaims_abandoned_attempts() {
        let tmp = tempfile::tempdir().unwrap();
        let a = Attempt::begin(tmp.path()).unwrap();
        let b = Attempt::begin(tmp.path()).unwrap();
        let path = b.path();
        assert!(a.path().exists());
        // Model a sibling between fork and exec. It has no attempt of its
        // own at this path and must not extend the dead owner's lifetime.
        let _other_handle = b.owner.try_clone().unwrap();
        drop(b);
        let c = Attempt::begin(tmp.path()).unwrap();
        assert!(!path.exists());
        assert!(a.path().exists());
        assert!(c.path().exists());
        fs::write(c.path().join("unexpected"), "retain").unwrap();
        assert!(c.retire().is_err());
        assert!(c.path().join("unexpected").exists());
        a.retire().unwrap();
    }
}
