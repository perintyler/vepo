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
    #[cfg(test)]
    reads: std::sync::atomic::AtomicUsize,
}

impl Image {
    pub fn new(file: File) -> Arc<Self> {
        Arc::new(Self {
            file,
            failed: AtomicBool::new(false),
            #[cfg(test)]
            reads: Default::default(),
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
    // None inside a populated cell is permanent. A failed first read
    // already invalidated this image for every consumer of the pin.
    loaded: OnceLock<Option<Arc<Vec<u8>>>>,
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
        self.loaded
            .get_or_init(|| self.read_verified())
            .clone()
            .ok_or_else(|| io::Error::other("input image changed during execution"))
    }

    fn read_verified(&self) -> Option<Arc<Vec<u8>>> {
        let mut data = vec![0; self.len];
        let (result, failed) = match &self.backing {
            Backing::Package(image, offset) => {
                #[cfg(test)]
                image.reads.fetch_add(1, Ordering::Relaxed);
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
            return None;
        }
        Some(Arc::new(data))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn concurrent_first_access_reads_the_package_range_once() {
        let file = tempfile::tempfile().unwrap();
        let data = vec![42; 1024 * 1024];
        file.write_all_at(&data, 5).unwrap();
        let image = Image::new(file);
        let range = ImageFile::new(&image, 5, data.len(), blake3::hash(&data));
        let start = std::sync::Barrier::new(8);
        std::thread::scope(|scope| {
            for _ in 0..8 {
                scope.spawn(|| {
                    start.wait();
                    assert_eq!(range.bytes().unwrap().as_slice(), data.as_slice());
                });
            }
        });
        assert_eq!(image.reads.load(Ordering::Relaxed), 1);
        assert!(!image.failed());
    }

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
        std::fs::write(&original, b"abcd").unwrap();
        assert_eq!(first.bytes().unwrap().as_slice(), b"AB");
        assert!(!image.failed());
        assert!(second.bytes().is_err());
        assert!(image.failed());
        // A repair requires a new pin. Rewriting the inode cannot turn a
        // previously failed range into a successful result for this batch.
        std::fs::write(&original, b"ABCD").unwrap();
        assert!(second.bytes().is_err());
        assert_eq!(image.reads.load(Ordering::Relaxed), 2);
        let fresh = Image::new(File::open(&original).unwrap());
        let repaired = ImageFile::new(&fresh, 2, 2, blake3::hash(b"CD"));
        assert_eq!(repaired.bytes().unwrap().as_slice(), b"CD");
        assert!(!fresh.failed());
        assert!(image.failed());
    }
}
