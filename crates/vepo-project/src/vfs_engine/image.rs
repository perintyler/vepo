//! Read an authenticated byte range without mapping mutable external memory.
//! Package images pin an open descriptor. CAS files use a batch prune guard
//! and immutable path + digest, avoiding one descriptor per output.
//! A same-inode overwrite must never supply unverified bytes to a tool.
use std::{
    fs::File,
    io,
    os::unix::fs::FileExt,
    sync::{
        atomic::{AtomicBool, Ordering},
        Arc, OnceLock,
    },
};

#[derive(Debug)]
pub(crate) struct Image {
    pub file: File,
    failed: AtomicBool,
}

impl Image {
    pub fn new(file: File) -> Arc<Self> {
        Arc::new(Self {
            file,
            failed: AtomicBool::new(false),
        })
    }

    pub fn failed(&self) -> bool {
        self.failed.load(Ordering::Acquire)
    }
}

#[derive(Debug)]
enum Backing {
    Package(Arc<Image>, u64),
    #[cfg(any(target_os = "linux", test))]
    Artifact(std::path::PathBuf, Arc<AtomicBool>),
}

#[derive(Debug)]
pub(crate) struct ImageFile {
    backing: Backing,
    pub len: usize,
    digest: blake3::Hash,
    loaded: OnceLock<Arc<Vec<u8>>>,
}

impl ImageFile {
    pub fn new(image: &Arc<Image>, offset: u64, len: usize, digest: blake3::Hash) -> Self {
        Self {
            backing: Backing::Package(Arc::clone(image), offset),
            len,
            digest,
            loaded: OnceLock::new(),
        }
    }

    #[cfg(any(target_os = "linux", test))]
    pub(super) fn artifact(
        path: std::path::PathBuf,
        failed: Arc<AtomicBool>,
        len: usize,
        digest: blake3::Hash,
    ) -> Self {
        Self {
            backing: Backing::Artifact(path, failed),
            len,
            digest,
            loaded: OnceLock::new(),
        }
    }

    pub(super) fn bytes(&self) -> io::Result<Arc<Vec<u8>>> {
        if let Some(known) = self.loaded.get() {
            return Ok(Arc::clone(known));
        }
        let mut data = vec![0; self.len];
        let (result, failed) = match &self.backing {
            Backing::Package(image, offset) => {
                (image.file.read_exact_at(&mut data, *offset), &image.failed)
            }
            #[cfg(any(target_os = "linux", test))]
            Backing::Artifact(path, failed) => {
                use std::os::unix::fs::OpenOptionsExt;
                let result = File::options()
                    .read(true)
                    .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
                    .open(path)
                    .and_then(|file| {
                        let meta = file.metadata()?;
                        if !meta.is_file() || meta.len() != self.len as u64 {
                            return Err(io::Error::other("invalid artifact file"));
                        }
                        file.read_exact_at(&mut data, 0)
                    });
                (result, failed.as_ref())
            }
        };
        if result.is_err() || blake3::hash(&data) != self.digest {
            // A child may swallow EIO or treat a failed lookup as optional.
            failed.store(true, Ordering::Release);
            return Err(io::Error::other("input image changed during execution"));
        }
        Ok(Arc::clone(self.loaded.get_or_init(|| Arc::new(data))))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn reads_are_lazy_pinned_and_checked_at_first_use() {
        let root = tempfile::tempdir().unwrap();
        let path = root.path().join("image");
        std::fs::write(&path, b"ABCD").unwrap();
        let image = Image::new(File::open(&path).unwrap());
        let first = ImageFile::new(&image, 0, 2, blake3::hash(b"AB"));
        let second = ImageFile::new(&image, 2, 2, blake3::hash(b"CD"));
        assert!(first.loaded.get().is_none());
        let original = root.path().join("old");
        std::fs::rename(&path, &original).unwrap();
        std::fs::write(&path, b"fake").unwrap();
        assert_eq!(first.bytes().unwrap().as_slice(), b"AB");
        assert!(second.loaded.get().is_none());
        std::fs::write(original, b"abcd").unwrap();
        assert_eq!(first.bytes().unwrap().as_slice(), b"AB");
        assert!(!image.failed());
        assert!(second.bytes().is_err());
        assert!(image.failed());
    }
}
