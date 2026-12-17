//! Read an authenticated byte range without mapping mutable external memory.
//! The attempt pins an open descriptor, so unlink and replacement are safe.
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

#[derive(Debug, Clone)]
pub(crate) struct ImageFile {
    image: Arc<Image>,
    offset: u64,
    pub len: usize,
    digest: blake3::Hash,
    loaded: OnceLock<Arc<Vec<u8>>>,
}

impl ImageFile {
    pub fn new(image: &Arc<Image>, offset: u64, len: usize, digest: blake3::Hash) -> Self {
        Self {
            image: Arc::clone(image),
            offset,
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
        let result = self.image.file.read_exact_at(&mut data, self.offset);
        if result.is_err() || blake3::hash(&data) != self.digest {
            // A child may swallow EIO or treat a failed lookup as optional.
            self.image.failed.store(true, Ordering::Release);
            return Err(io::Error::other("package image changed during execution"));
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
