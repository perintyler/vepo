use crate::types::{BlobId, HashId};
use std::collections::HashSet;
use std::fs;
use std::io;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use thiserror::Error;

static CAS_TMP_SEQ: AtomicU64 = AtomicU64::new(0);

/// 4-byte prefix for raw (uncompressed) incompressible CAS blobs when raw bytes collide with magic.
/// Existing zstd-compressed CAS files start with zstd frame magic `[0x28, 0xB5, 0x2F, 0xFD]`.
const ZSTD_MAGIC: [u8; 4] = [0x28, 0xB5, 0x2F, 0xFD];
const RAW_MAGIC: [u8; 4] = *b"VRAW";
const ADAPTIVE_MIN_BYTES: usize = 64 * 1024;
const FAST_ZSTD_MIN_BYTES: usize = 256 * 1024;
const TRIAL_SAMPLE_BYTES: usize = 16 * 1024;

#[derive(Debug, Error)]
pub enum CasError {
    #[error("I/O error in CAS: {0}")]
    Io(#[from] io::Error),
    #[error("blob not found: {0}")]
    NotFound(String),
    #[error("blob integrity mismatch for {expected} (got {actual})")]
    Corrupt { expected: String, actual: String },
}

fn has_compressed_magic(data: &[u8]) -> bool {
    if data.len() < 4 {
        return false;
    }
    data.starts_with(b"\x89PNG")
        || data.starts_with(&[0xFF, 0xD8, 0xFF])
        || data.starts_with(&[b'P', b'K', 0x03, 0x04])
        || data.starts_with(&[0x1F, 0x8B])
        || data.starts_with(&[0x28, 0xB5, 0x2F, 0xFD])
        || data.starts_with(b"\x00asm")
        || data.starts_with(b"%PDF")
        || (data.len() >= 8 && &data[4..8] == b"ftyp")
        || data.starts_with(&[0xFD, b'7', b'z', b'X', b'Z', 0x00])
        || data.starts_with(b"BZh")
}

fn is_incompressible(data: &[u8]) -> bool {
    if has_compressed_magic(data) {
        return true;
    }
    let sample = &data[..data.len().min(TRIAL_SAMPLE_BYTES)];
    if let Ok(compressed) = zstd::encode_all(sample, 1) {
        compressed.len() * 10 > sample.len() * 9
    } else {
        false
    }
}

/// Content-addressed blob store backed by BLAKE3 hashes and adaptive zstd / raw storage.
/// Uses 2-char hex fanout directories and atomic temp-file renames.
#[derive(Debug, Clone)]
pub struct CasStore {
    root: PathBuf,
}

impl CasStore {
    /// Directory holding the content-addressed objects (`.vepo/objects`).
    pub fn root(&self) -> &Path {
        &self.root
    }

    pub fn open(root: impl AsRef<Path>) -> Result<Self, CasError> {
        let root = root.as_ref().to_path_buf();
        if !root.is_dir() {
            fs::create_dir_all(&root)?;
        }
        Ok(Self { root })
    }

    pub fn open_readonly(root: impl AsRef<Path>) -> Self {
        Self {
            root: root.as_ref().to_path_buf(),
        }
    }

    fn blob_path(&self, id: &BlobId) -> PathBuf {
        let hex = id.as_str();
        let (prefix, rest) = hex.split_at(hex.len().min(2));
        self.root.join(prefix).join(rest)
    }

    /// Store raw bytes in CAS, returning its BLAKE3 `BlobId`.
    /// Deduplicates automatically if already present.
    pub fn put(&self, data: &[u8]) -> Result<BlobId, CasError> {
        let id = HashId::from_bytes(data);
        let path = self.blob_path(&id);
        if path.exists() {
            return Ok(id);
        }
        if let Some(parent) = path.parent() {
            if !parent.is_dir() {
                fs::create_dir_all(parent)?;
            }
        }
        let seq = CAS_TMP_SEQ.fetch_add(1, Ordering::Relaxed);
        let tmp_path = path.with_extension(format!("tmp.{}.{seq}", std::process::id()));
        let write_res = (|| -> io::Result<()> {
            let mut f = fs::File::create(&tmp_path)?;
            if data.len() >= ADAPTIVE_MIN_BYTES && is_incompressible(data) {
                f.write_all(&RAW_MAGIC)?;
                f.write_all(data)?;
            } else if data.len() >= FAST_ZSTD_MIN_BYTES {
                let mut enc = zstd::stream::Encoder::new(f, 1)?;
                let _ = enc.multithread(4);
                enc.write_all(data)?;
                enc.finish()?;
            } else {
                // Retry only when a modest improvement could save a 4 KiB
                // allocation block. Both frames decode with existing readers.
                let mut compressed = zstd::bulk::compress(data, 3)?;
                let remainder = compressed.len() % 4096;
                if remainder > 0 && remainder <= (compressed.len() / 20).min(1024) {
                    if let Ok(smaller) = zstd::bulk::compress(data, 5) {
                        if smaller.len() < compressed.len() {
                            compressed = smaller;
                        }
                    }
                }
                f.write_all(&compressed)?;
            }
            Ok(())
        })();
        if let Err(e) = write_res {
            let _ = fs::remove_file(&tmp_path);
            return Err(e.into());
        }
        if let Err(e) = fs::rename(&tmp_path, &path) {
            let _ = fs::remove_file(&tmp_path);
            if !path.exists() {
                return Err(e.into());
            }
        }
        Ok(id)
    }

    /// Store a file on disk into CAS with zero-copy APFS `clonefile` (macOS) for large
    /// incompressible files and multi-threaded streaming zstd for large compressible files.
    pub fn put_file(&self, src_path: &Path) -> Result<HashId, CasError> {
        let file = fs::File::open(src_path)?;
        let len = file.metadata()?.len();
        if len == 0 {
            return self.put(&[]);
        }
        // Safety: caller supplies a stable source file path; fallback to `fs::read` on mmap error.
        let mmap_opt = unsafe { memmap2::Mmap::map(&file) }.ok();
        let fallback_buf;
        let bytes: &[u8] = match mmap_opt.as_ref() {
            Some(m) => m.as_ref(),
            None => {
                fallback_buf = fs::read(src_path)?;
                &fallback_buf
            }
        };

        let id = HashId::from_bytes(bytes);
        let dst = self.blob_path(&id);
        if dst.exists() {
            return Ok(id);
        }

        if bytes.len() >= ADAPTIVE_MIN_BYTES && is_incompressible(bytes) {
            if let Some(parent) = dst.parent() {
                if !parent.is_dir() {
                    fs::create_dir_all(parent)?;
                }
            }
            let seq = CAS_TMP_SEQ.fetch_add(1, Ordering::Relaxed);
            let tmp_path = dst.with_extension(format!("tmp.{}.{seq}", std::process::id()));
            let needs_prefix = bytes.starts_with(&ZSTD_MAGIC) || bytes.starts_with(&RAW_MAGIC);

            #[cfg(target_os = "macos")]
            let cloned = if !needs_prefix {
                use std::ffi::CString;
                use std::os::unix::ffi::OsStrExt;
                if let (Ok(src_c), Ok(tmp_c)) = (
                    CString::new(src_path.as_os_str().as_bytes()),
                    CString::new(tmp_path.as_os_str().as_bytes()),
                ) {
                    // Safety: valid NUL-terminated C strings passed to macOS `clonefile(2)`.
                    unsafe { libc::clonefile(src_c.as_ptr(), tmp_c.as_ptr(), 0) == 0 }
                } else {
                    false
                }
            } else {
                false
            };
            #[cfg(not(target_os = "macos"))]
            let cloned = false;

            if !cloned {
                let write_res = (|| -> io::Result<()> {
                    let mut f = fs::File::create(&tmp_path)?;
                    if needs_prefix {
                        f.write_all(&RAW_MAGIC)?;
                    }
                    f.write_all(bytes)?;
                    Ok(())
                })();
                if let Err(e) = write_res {
                    let _ = fs::remove_file(&tmp_path);
                    return Err(e.into());
                }
            }

            if let Err(e) = fs::rename(&tmp_path, &dst) {
                let _ = fs::remove_file(&tmp_path);
                if !dst.exists() {
                    return Err(e.into());
                }
            }
            return Ok(id);
        }

        if bytes.len() >= FAST_ZSTD_MIN_BYTES {
            if let Some(parent) = dst.parent() {
                if !parent.is_dir() {
                    fs::create_dir_all(parent)?;
                }
            }
            let seq = CAS_TMP_SEQ.fetch_add(1, Ordering::Relaxed);
            let tmp_path = dst.with_extension(format!("tmp.{}.{seq}", std::process::id()));
            let write_res = (|| -> io::Result<()> {
                let f = fs::File::create(&tmp_path)?;
                let mut enc = zstd::stream::Encoder::new(f, 1)?;
                let _ = enc.multithread(4);
                enc.write_all(bytes)?;
                enc.finish()?;
                Ok(())
            })();
            if let Err(e) = write_res {
                let _ = fs::remove_file(&tmp_path);
                return Err(e.into());
            }
            if let Err(e) = fs::rename(&tmp_path, &dst) {
                let _ = fs::remove_file(&tmp_path);
                if !dst.exists() {
                    return Err(e.into());
                }
            }
            return Ok(id);
        }

        self.put(bytes)
    }

    /// Retrieve and decode raw bytes for a `BlobId` (supports zstd frames, `VRAW`-prefixed, and zero-prefix raw blobs).
    pub fn get(&self, id: &BlobId) -> Result<Vec<u8>, CasError> {
        let path = self.blob_path(id);
        if !path.exists() {
            return Err(CasError::NotFound(id.0.clone()));
        }
        let mut stored = fs::read(&path)?;
        let raw = if stored.starts_with(&ZSTD_MAGIC) {
            zstd::decode_all(stored.as_slice())?
        } else if stored.starts_with(&RAW_MAGIC) {
            stored.split_off(RAW_MAGIC.len())
        } else {
            stored
        };
        let actual = HashId::from_bytes(&raw);
        if actual != *id {
            return Err(CasError::Corrupt {
                expected: id.0.clone(),
                actual: actual.0,
            });
        }
        Ok(raw)
    }

    pub fn contains(&self, id: &BlobId) -> bool {
        self.blob_path(id).exists()
    }

    /// Delete any CAS blob file not present in `referenced`, returning `(removed_count, freed_bytes)`.
    pub fn sweep_unreferenced(
        &self,
        referenced: &HashSet<HashId>,
    ) -> Result<(usize, u64), CasError> {
        if !self.root.is_dir() {
            return Ok((0, 0));
        }
        let mut removed = 0usize;
        let mut freed = 0u64;
        for fanout_entry in fs::read_dir(&self.root)? {
            let fanout_entry = fanout_entry?;
            let fanout_path = fanout_entry.path();
            if !fanout_path.is_dir() {
                continue;
            }
            let prefix = match fanout_entry.file_name().into_string() {
                Ok(s) if s.len() == 2 => s,
                _ => continue,
            };
            for blob_entry in fs::read_dir(&fanout_path)? {
                let blob_entry = blob_entry?;
                let blob_path = blob_entry.path();
                if !blob_path.is_file() {
                    continue;
                }
                let rest = match blob_entry.file_name().into_string() {
                    Ok(s) if !s.contains(".tmp.") => s,
                    _ => continue,
                };
                let id = HashId(format!("{prefix}{rest}"));
                if !referenced.contains(&id) {
                    let size = blob_entry.metadata().map(|m| m.len()).unwrap_or(0);
                    match fs::remove_file(&blob_path) {
                        Ok(()) => {
                            removed += 1;
                            freed += size;
                        }
                        Err(e) if e.kind() == io::ErrorKind::NotFound => {}
                        Err(e) => return Err(e.into()),
                    }
                }
            }
        }
        Ok((removed, freed))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    #[test]
    fn adaptive_cas_stores_incompressible_as_vraw_and_compressible_as_zstd() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        // 1. Incompressible pseudo-random >64 KiB blob -> stored with VRAW prefix
        let mut rng_state: u64 = 0x1234_5678_9ABC_DEF0;
        let mut random_blob = vec![0u8; 96 * 1024];
        for b in &mut random_blob {
            rng_state = rng_state
                .wrapping_mul(6364136223846793005)
                .wrapping_add(1442695040888963407);
            *b = (rng_state >> 33) as u8;
        }
        let rand_id = cas.put(&random_blob).unwrap();
        let rand_on_disk = fs::read(cas.blob_path(&rand_id)).unwrap();
        assert!(
            rand_on_disk.starts_with(&RAW_MAGIC),
            "incompressible blob should use VRAW prefix"
        );
        assert_eq!(rand_on_disk.len(), random_blob.len() + RAW_MAGIC.len());
        assert_eq!(cas.get(&rand_id).unwrap(), random_blob);

        // 2. Known compressed magic header (PNG) >=64 KiB -> stored with VRAW prefix
        let mut png_blob = vec![0u8; 70 * 1024];
        png_blob[..4].copy_from_slice(b"\x89PNG");
        let png_id = cas.put(&png_blob).unwrap();
        let png_on_disk = fs::read(cas.blob_path(&png_id)).unwrap();
        assert!(
            png_on_disk.starts_with(&RAW_MAGIC),
            "PNG magic blob should bypass zstd and use VRAW"
        );
        assert_eq!(cas.get(&png_id).unwrap(), png_blob);

        // 3. Large compressible blob >=256 KiB -> stored with zstd frame magic (level 1)
        let text_blob = b"export function hello() { return 'world'; }\n".repeat(8000);
        assert!(text_blob.len() >= 256 * 1024);
        let text_id = cas.put(&text_blob).unwrap();
        let text_on_disk = fs::read(cas.blob_path(&text_id)).unwrap();
        assert!(
            text_on_disk.starts_with(&[0x28, 0xB5, 0x2F, 0xFD]),
            "compressible blob should be zstd-compressed"
        );
        assert!(text_on_disk.len() < text_blob.len() / 10);
        assert_eq!(cas.get(&text_id).unwrap(), text_blob);

        // 4. Dedup: putting identical bytes returns same HashId without error
        let text_id_2 = cas.put(&text_blob).unwrap();
        assert_eq!(text_id, text_id_2);

        // 5. sweep_unreferenced removes only unreferenced blobs
        let mut keep = HashSet::new();
        keep.insert(text_id.clone());
        let (removed, freed) = cas.sweep_unreferenced(&keep).unwrap();
        assert_eq!(removed, 2);
        assert_eq!(freed, (rand_on_disk.len() + png_on_disk.len()) as u64);
        assert!(cas.contains(&text_id));
        assert!(!cas.contains(&rand_id));
        assert!(!cas.contains(&png_id));
    }

    #[test]
    fn medium_blob_retry_saves_a_block_for_both_write_paths() {
        // Find a boundary with the linked zstd version, since frame sizes
        // can vary. Require an actual block saving so skipping the retry fails.
        let mut data = Vec::new();
        let expected_size = (0..2048)
            .find_map(|i| {
                writeln!(data, "export const item{i} = {};", (i * 7919) % 8191).unwrap();
                if i % 16 != 15 || data.len() < 16 * 1024 {
                    return None;
                }
                let first = zstd::bulk::compress(&data, 3).unwrap().len();
                let excess = first % 4096;
                if excess == 0 || excess > (first / 20).min(1024) {
                    return None;
                }
                let retry = zstd::bulk::compress(&data, 5).unwrap().len();
                (retry <= first - excess).then_some(retry)
            })
            .expect("fixture should cross a 4 KiB boundary on retry");
        assert!(data.len() < ADAPTIVE_MIN_BYTES);

        let dir = TempDir::new().unwrap();
        let source = dir.path().join("fixture.ts");
        fs::write(&source, &data).unwrap();
        // Separate stores prevent deduplication from masking either writer.
        let memory = CasStore::open(dir.path().join("memory")).unwrap();
        let file = CasStore::open(dir.path().join("file")).unwrap();
        for (store, id) in [
            (&memory, memory.put(&data).unwrap()),
            (&file, file.put_file(&source).unwrap()),
        ] {
            assert_eq!(id, HashId::from_bytes(&data));
            let frame = fs::read(store.blob_path(&id)).unwrap();
            assert_eq!(frame.len(), expected_size);
            assert_eq!(zstd::decode_all(frame.as_slice()).unwrap(), data);
            assert_eq!(store.get(&id).unwrap(), data);
        }
    }

    #[test]
    fn put_file_supports_zero_prefix_clonefile_vraw_collision_and_streaming_zstd() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path().join("objects")).unwrap();

        // 1. Large incompressible binary file without magic collision -> zero-prefix raw (cloned on macOS)
        let mut rng_state: u64 = 0xDEAD_BEEF_CAFE_BABE;
        let mut bin = vec![0u8; 128 * 1024];
        for b in &mut bin {
            rng_state = rng_state
                .wrapping_mul(6364136223846793005)
                .wrapping_add(1442695040888963407);
            *b = (rng_state >> 33) as u8;
        }
        bin[0] = 0x42; // ensure no collision with ZSTD_MAGIC or RAW_MAGIC
        let bin_path = dir.path().join("data.bin");
        fs::write(&bin_path, &bin).unwrap();
        let bin_id = cas.put_file(&bin_path).unwrap();
        let bin_on_disk = fs::read(cas.blob_path(&bin_id)).unwrap();
        assert_eq!(bin_on_disk.len(), bin.len(), "should be zero-prefix raw");
        assert_eq!(cas.get(&bin_id).unwrap(), bin);

        // 2. Large incompressible file starting with ZSTD_MAGIC -> prefixed with RAW_MAGIC so get() doesn't try zstd decode
        let mut fake_zstd = bin.clone();
        fake_zstd[..4].copy_from_slice(&ZSTD_MAGIC);
        let z_path = dir.path().join("fake.zst");
        fs::write(&z_path, &fake_zstd).unwrap();
        let z_id = cas.put_file(&z_path).unwrap();
        let z_on_disk = fs::read(cas.blob_path(&z_id)).unwrap();
        assert!(z_on_disk.starts_with(&RAW_MAGIC));
        assert_eq!(cas.get(&z_id).unwrap(), fake_zstd);

        // 3. Large compressible text file >= 256 KiB -> streaming multi-threaded zstd
        let big_text = b"{\"key\":\"value\",\"items\":[1,2,3,4,5,6,7,8,9]}\n".repeat(10_000);
        let txt_path = dir.path().join("big.json");
        fs::write(&txt_path, &big_text).unwrap();
        let txt_id = cas.put_file(&txt_path).unwrap();
        let txt_on_disk = fs::read(cas.blob_path(&txt_id)).unwrap();
        assert!(txt_on_disk.starts_with(&ZSTD_MAGIC));
        assert_eq!(cas.get(&txt_id).unwrap(), big_text);

        // 4. Empty file
        let empty_path = dir.path().join("empty.txt");
        fs::write(&empty_path, b"").unwrap();
        let empty_id = cas.put_file(&empty_path).unwrap();
        assert_eq!(cas.get(&empty_id).unwrap(), b"");
    }

    #[test]
    fn data_04_cas_deduplicates_and_detects_on_disk_corruption() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path().join("objects")).unwrap();

        // (a) Two puts of identical bytes yield the exact same BlobId and a single readable object.
        let payload = b"vepo content-addressed integrity verification payload";
        let id1 = cas.put(payload).unwrap();
        let id2 = cas.put(payload).unwrap();
        assert_eq!(id1, id2);
        assert_eq!(cas.get(&id1).unwrap(), payload);

        let blob_path = cas.blob_path(&id1);
        let fanout_entries: Vec<_> = fs::read_dir(blob_path.parent().unwrap())
            .unwrap()
            .collect::<Result<Vec<_>, _>>()
            .unwrap();
        assert_eq!(
            fanout_entries.len(),
            1,
            "identical puts must produce a single CAS object on disk"
        );

        // (b) Mutating stored bytes on disk causes get() to return Err (integrity/decode failure).
        let mut corrupted = fs::read(&blob_path).unwrap();
        assert!(!corrupted.is_empty());
        let last = corrupted.len() - 1;
        corrupted[last] ^= 0xFF;
        fs::write(&blob_path, &corrupted).unwrap();
        assert!(
            cas.get(&id1).is_err(),
            "mutated CAS object must fail integrity/decode verification"
        );

        // Also verify corruption detection on a VRAW-prefixed (incompressible) object -> CasError::Corrupt.
        let mut rng_state: u64 = 0xCAFE_BABE_1234_5678;
        let mut raw_payload = vec![0u8; 70 * 1024];
        for b in &mut raw_payload {
            rng_state = rng_state
                .wrapping_mul(6364136223846793005)
                .wrapping_add(1442695040888963407);
            *b = (rng_state >> 33) as u8;
        }
        let raw_id = cas.put(&raw_payload).unwrap();
        let raw_path = cas.blob_path(&raw_id);
        let mut raw_corrupted = fs::read(&raw_path).unwrap();
        let last_raw = raw_corrupted.len() - 1;
        raw_corrupted[last_raw] ^= 0x01;
        fs::write(&raw_path, &raw_corrupted).unwrap();
        assert!(
            matches!(cas.get(&raw_id), Err(CasError::Corrupt { .. })),
            "mutated VRAW CAS object must return CasError::Corrupt"
        );
    }
}
