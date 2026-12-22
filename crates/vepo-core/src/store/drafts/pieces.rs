//! Large text versions are lists of ranges of immutable, UTF-8 aligned blocks.
//! No edit replay. Blocks belong to the revision that first stored the bytes.
//! Undo is strictly newest first; older owners survive every reference to them.
use super::*;
use std::sync::{Arc, OnceLock};

const BLOCK: usize = 32 * 1024;
const FLAT: usize = 64 * 1024;
const FORMAT: &str = "pieces1:";

#[derive(Clone, Serialize, Deserialize)]
struct Piece {
    hash: String,
    start: usize,
    len: usize,
    lf: usize,
    terminated: bool,
}

impl Piece {
    fn new(hash: String, start: usize, bytes: &[u8]) -> Self {
        Self {
            hash,
            start,
            len: bytes.len(),
            lf: bytes.iter().filter(|&&b| b == b'\n').count(),
            terminated: bytes.last() == Some(&b'\n'),
        }
    }
}

struct Part {
    piece: Piece,
    block: Arc<OnceLock<String>>,
}

pub struct Document<'a> {
    source: Option<(&'a Connection, &'a DraftHead, &'a str)>,
    parts: Vec<Part>,
    size: usize,
    pub executable: bool,
}

/// An owned file snapshot. No SQLite snapshot, object-store access or
/// name resolution is needed once the consumer starts reading.
pub struct FrozenText {
    parts: Vec<(usize, Part)>,
    pub digest: blake3::Hash,
    pub executable: bool,
}

impl FrozenText {
    /// Contiguous bytes beginning at any byte offset, including inside a
    /// UTF-8 scalar. An empty slice denotes EOF. Text edits still require
    /// character boundaries.
    pub fn chunk_at(&self, offset: usize) -> &[u8] {
        let i = self.parts.partition_point(|(start, _)| *start <= offset);
        let Some((start, part)) = i.checked_sub(1).map(|j| &self.parts[j]) else {
            return &[];
        };
        let p = &part.piece;
        let skip = offset - start;
        if skip >= p.len {
            return &[];
        }
        let block = part.block.get().expect("all frozen extents validated");
        &block.as_bytes()[p.start + skip..p.start + p.len]
    }
}

pub struct Pending {
    row: Buffer,
    pieces: bool,
    parent: Option<(String, String)>,
    blocks: BTreeMap<String, Vec<u8>>,
}

pub type Updates = BTreeMap<String, Pending>;

impl Pending {
    pub(super) fn flat(row: Buffer) -> Self {
        Self {
            row,
            pieces: false,
            parent: None,
            blocks: BTreeMap::new(),
        }
    }

    fn pack(&mut self, pieces: &mut Vec<Piece>, mut input: &str) {
        while !input.is_empty() {
            let mut n = input.len().min(BLOCK);
            while !input.is_char_boundary(n) {
                n -= 1;
            }
            let data = &input.as_bytes()[..n];
            let hash = HashId::from_bytes(data).0;
            pieces.push(Piece::new(hash.clone(), 0, data));
            self.blocks.entry(hash).or_insert_with(|| data.to_vec());
            input = &input[n..];
        }
    }

    pub(super) fn insert(
        &self,
        tx: &Transaction<'_>,
        head: &DraftHead,
        path: &str,
        revision: i64,
    ) -> Result<(), StoreError> {
        let name = &head.name;
        if let Some((token, source)) = &self.parent {
            if token != &head.token || source != path {
                return Err(invalid("stale draft slice references"));
            }
        }
        let hash = self.row.digest(path);
        let digest = if self.pieces {
            format!("{FORMAT}{hash}")
        } else {
            hash
        };
        tx.execute("INSERT INTO draft_files(name,path,revision,data,executable,digest) VALUES(?1,?2,?3,?4,?5,?6)",
            params![name,path,revision,self.row.data,self.row.executable,digest])?;
        for (id, data) in &self.blocks {
            let inserted = tx.execute(
                "INSERT INTO draft_blocks(name,path,revision,hash,data) VALUES(?1,?2,?3,?4,?5)
                ON CONFLICT(name,path,hash) DO NOTHING",
                params![name, path, revision, id, data],
            )?;
            if inserted == 0
                && !tx.query_row(
                    "SELECT data=?4 FROM draft_blocks WHERE name=?1 AND path=?2 AND hash=?3",
                    params![name, path, id, data],
                    |r| r.get::<_, bool>(0),
                )?
            {
                return Err(invalid("conflicting immutable draft block"));
            }
        }
        Ok(())
    }
}

impl<'a> Document<'a> {
    pub fn flat(file: Buffer) -> Result<Self, StoreError> {
        if file.data.contains(&0) {
            return Err(invalid("expected UTF-8 text without NUL"));
        }
        let size = file.data.len();
        let piece = Piece::new(String::new(), 0, &file.data);
        Ok(Self {
            source: None,
            parts: vec![Part {
                piece,
                block: Arc::new(OnceLock::from(
                    String::from_utf8(file.data).map_err(|_| invalid("invalid draft text"))?,
                )),
            }],
            size,
            executable: file.executable,
        })
    }

    pub(super) fn load(
        db: &'a Connection,
        head: &'a DraftHead,
        path: &'a str,
    ) -> Result<Option<Self>, StoreError> {
        let name = &head.name;
        let mut stmt = db.prepare_cached(
            "SELECT data,executable,digest FROM draft_files
            WHERE name=?1 AND path=?2 ORDER BY revision DESC LIMIT 1",
        )?;
        let mut rows = stmt.query(params![name, path])?;
        let Some(row) = rows.next()? else {
            return Ok(None);
        };
        let file = Buffer {
            data: row.get(0)?,
            executable: row.get(1)?,
        };
        let digest: String = row.get(2)?;
        let manifest = digest.strip_prefix(FORMAT);
        if manifest.unwrap_or(&digest) != file.digest(path) {
            return Err(invalid(format!("draft integrity failure at {path}")));
        }
        if manifest.is_none() {
            return Self::flat(file).map(Some);
        }
        let pieces: Vec<Piece> = serde_json::from_slice(&file.data)?;
        let mut size = 0usize;
        let mut parts = Vec::with_capacity(pieces.len());
        // Many slices can share a block. Fetch and verify it at most once per snapshot.
        let mut cache = BTreeMap::<String, Arc<OnceLock<String>>>::new();
        for piece in pieces {
            if piece.len == 0
                || piece.len > BLOCK
                || piece.start > BLOCK - piece.len
                || piece.lf > piece.len
                || piece.hash.len() != 64
            {
                return Err(invalid("invalid draft slice"));
            }
            size = size
                .checked_add(piece.len)
                .ok_or_else(|| invalid("draft length overflow"))?;
            parts.push(Part {
                block: cache.entry(piece.hash.clone()).or_default().clone(),
                piece,
            });
        }
        Ok(Some(Self {
            source: Some((db, head, path)),
            parts,
            size,
            executable: file.executable,
        }))
    }

    fn text<'p>(&self, part: &'p Part) -> Result<&'p str, StoreError> {
        let p = &part.piece;
        if part.block.get().is_none() {
            let (db, head, path) = self.source.ok_or_else(|| invalid("missing draft source"))?;
            let data: Vec<u8> = db
                .prepare_cached(
                    "SELECT data FROM draft_blocks WHERE name=?1 AND path=?2 AND hash=?3",
                )?
                .query_row(params![head.name, path, p.hash], |r| r.get(0))
                .map_err(|e| match e {
                    rusqlite::Error::QueryReturnedNoRows => invalid(format!(
                        "missing draft block {} at {path} in draft {}",
                        p.hash, head.name
                    )),
                    e => e.into(),
                })?;
            if data.len() > BLOCK || HashId::from_bytes(&data).as_str() != p.hash {
                return Err(invalid(format!("draft block integrity failure at {path}")));
            }
            let _ = part
                .block
                .set(String::from_utf8(data).map_err(|_| invalid("invalid draft text"))?);
        }
        let data = part.block.get().unwrap();
        data.get(p.start..p.start + p.len)
            .ok_or_else(|| invalid("invalid draft extent"))
    }

    pub fn size(&self) -> usize {
        self.size
    }

    pub fn lines(&self) -> usize {
        self.parts.iter().map(|p| p.piece.lf).sum::<usize>()
            + usize::from(self.size > 0 && self.parts.last().is_some_and(|p| !p.piece.terminated))
    }

    fn after_lf(&self, mut n: usize) -> Result<usize, StoreError> {
        if n == 0 {
            return Ok(0);
        }
        let mut pos = 0;
        for part in &self.parts {
            if n <= part.piece.lf {
                let at = self
                    .text(part)?
                    .match_indices('\n')
                    .nth(n - 1)
                    .ok_or_else(|| invalid("bad line index"))?;
                return Ok(pos + at.0 + 1);
            }
            pos += part.piece.len;
            n -= part.piece.lf;
        }
        Ok(pos)
    }

    pub fn line_span(&self, start: usize, end: usize) -> Result<(usize, usize), StoreError> {
        if start == 0 || end < start || end > self.lines() {
            return Err(invalid("invalid line range"));
        }
        Ok((self.after_lf(start - 1)?, self.after_lf(end)?))
    }

    fn visit(
        &self,
        start: usize,
        end: usize,
        mut f: impl FnMut(&Part, usize, usize) -> Result<(), StoreError>,
    ) -> Result<(), StoreError> {
        if start > end || end > self.size {
            return Err(invalid("invalid byte range"));
        }
        let mut pos = 0;
        for part in &self.parts {
            if pos >= end {
                break;
            }
            let next = pos + part.piece.len;
            if next > start {
                f(part, start.saturating_sub(pos), end.min(next) - pos)?;
            }
            pos = next;
        }
        Ok(())
    }

    pub fn range(&self, start: usize, end: usize) -> Result<Vec<u8>, StoreError> {
        let mut out = Vec::new();
        self.append(&mut out, start, end)?;
        Ok(out)
    }

    fn append(&self, out: &mut Vec<u8>, start: usize, end: usize) -> Result<(), StoreError> {
        if start == end && end <= self.size {
            return Ok(());
        }
        self.visit(start, end, |part, a, b| {
            out.extend_from_slice(
                self.text(part)?
                    .get(a..b)
                    .ok_or_else(|| invalid("invalid UTF-8 range"))?
                    .as_bytes(),
            );
            Ok(())
        })
    }

    /// Verify and retain the selected file's blocks before ending the read
    /// transaction. Repeated slices share the block, with no flattened copy.
    pub fn freeze(self) -> Result<FrozenText, StoreError> {
        let mut digest = blake3::Hasher::new();
        for part in &self.parts {
            let bytes = self.text(part)?.as_bytes();
            if bytes.contains(&0) {
                return Err(invalid("unexpected NUL in source"));
            }
            digest.update(bytes);
        }
        let mut offset = 0;
        let parts = self
            .parts
            .into_iter()
            .map(|part| {
                let start = offset;
                offset += part.piece.len;
                (start, part)
            })
            .collect();
        Ok(FrozenText {
            parts,
            executable: self.executable,
            digest: digest.finalize(),
        })
    }

    pub fn materialize(&self) -> Result<Buffer, StoreError> {
        Ok(Buffer {
            data: self.range(0, self.size)?,
            executable: self.executable,
        })
    }

    fn check(&self, spans: &[(usize, usize, String)]) -> Result<(), StoreError> {
        let mut prev = None;
        for (lo, hi, s) in spans {
            if prev.is_some_and(|(a, b)| *lo == a || *lo < b) {
                return Err(invalid("ambiguous overlapping edits"));
            }
            if lo > hi || *hi > self.size || s.contains('\0') {
                return Err(invalid("invalid byte range or content"));
            }
            for &offset in [lo, hi] {
                // Adjacent replacements may leave no retained bytes at an
                // invalid boundary, so check both ends even for deletions.
                let mut at = offset;
                for part in &self.parts {
                    if at == 0 {
                        break;
                    }
                    if at < part.piece.len {
                        if !self.text(part)?.is_char_boundary(at) {
                            return Err(invalid("invalid UTF-8 boundary"));
                        }
                        break;
                    }
                    at -= part.piece.len;
                }
            }
            prev = Some((*lo, *hi));
        }
        Ok(())
    }

    fn flatten_edits(&self, spans: &[(usize, usize, String)]) -> Result<Buffer, StoreError> {
        let mut data = Vec::with_capacity(self.size);
        let mut cursor = 0;
        for (a, b, s) in spans {
            self.append(&mut data, cursor, *a)?;
            data.extend_from_slice(s.as_bytes());
            cursor = *b;
        }
        self.append(&mut data, cursor, self.size)?;
        Ok(Buffer {
            data,
            executable: self.executable,
        })
    }

    pub fn replace(&self, spans: &[(usize, usize, String)]) -> Result<Buffer, StoreError> {
        self.check(spans)?;
        self.flatten_edits(spans)
    }

    fn retain(&self, out: &mut Vec<Piece>, start: usize, end: usize) -> Result<(), StoreError> {
        self.visit(start, end, |part, a, b| {
            let p = &part.piece;
            if a == 0 && b == p.len {
                out.push(p.clone());
            } else if a < b {
                let bytes = &self.text(part)?.as_bytes()[a..b];
                out.push(Piece::new(p.hash.clone(), p.start + a, bytes));
            }
            Ok(())
        })
    }

    /// Keep one complete descriptor per revision. Repack fragmented versions
    /// to bound the number of descriptors inspected by future range reads.
    pub fn edit(&self, spans: &[(usize, usize, String)]) -> Result<Pending, StoreError> {
        self.check(spans)?;
        let mut size = self.size;
        for (a, b, s) in spans {
            size = (size - (b - a))
                .checked_add(s.len())
                .ok_or_else(|| invalid("draft length overflow"))?;
        }
        let mut pending = Pending::flat(Buffer {
            data: Vec::new(),
            executable: self.executable,
        });
        let mut pieces = Vec::new();
        if self.source.is_none()
            || size <= FLAT
            || self.parts.len() + spans.len() * 2 > 256 + 4 * (size / BLOCK)
        {
            let file = self.flatten_edits(spans)?;
            if size <= FLAT {
                return Ok(Pending::flat(file));
            }
            pending.pack(
                &mut pieces,
                std::str::from_utf8(&file.data).map_err(|_| invalid("invalid draft text"))?,
            );
        } else {
            pending.parent = self
                .source
                .map(|(_, head, path)| (head.token.clone(), path.to_owned()));
            let mut cursor = 0;
            for (a, b, s) in spans {
                self.retain(&mut pieces, cursor, *a)?;
                pending.pack(&mut pieces, s);
                cursor = *b;
            }
            self.retain(&mut pieces, cursor, self.size)?;
        }
        pending.pieces = true;
        pending.row.data = serde_json::to_vec(&pieces)?;
        Ok(pending)
    }
}
