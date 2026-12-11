//! Zero-copy mmap'd binary symbol & outline index (`VSYM2`).
//!
//! Layout (all integers little-endian):
//! - Header (56B):
//!   `[magic "VSYM2\0\0\0" 8B][n_files u64][n_syms u64]`
//!   `[file_dir_off u64][sym_records_off u64][name_idx_off u64][string_pool_off u64]`
//! - File Dir (`n_files * 24B`, sorted lexicographically by UTF-8 path):
//!   `[path_off u64][path_len u32][first_sym_idx u32][sym_count u32][pad u32]`
//! - Symbol Records (`n_syms * 56B`, grouped by `file_id` in source order):
//!   `[name_off u64][sig_off u64][file_id u32][name_len u32][sig_len u32]`
//!   `[start_line u32][end_line u32][start_byte u32][end_byte u32]`
//!   `[doc_start_byte u32][doc_start_line u32][kind_id u8][pad 3B]`
//! - Name Index (`n_syms * 16B`, sorted by ASCII-lowercased symbol name, tie-broken by `sym_idx`):
//!   `[lower_name_off u64][lower_name_len u32][sym_idx u32]`
//! - String Pool (`raw[string_pool_off..]`):
//!   Contiguous UTF-8 bytes referenced by `*_off` (relative to `string_pool_off`).

use std::collections::HashMap;
use std::fs;
use std::path::Path;
use std::sync::Arc;

use memchr::memmem;

use crate::{IndexedSymbol, RepoSymbolHit};

pub(crate) const VSYM2_MAGIC: &[u8; 8] = b"VSYM2\0\0\0";
const VSYM2_HEADER_SIZE: usize = 56;
const FILE_DIR_REC_SIZE: usize = 24;
const SYM_REC_SIZE: usize = 56;
const NAME_IDX_REC_SIZE: usize = 16;

#[derive(Clone)]
enum MappedBytes {
    Mmap(Arc<memmap2::Mmap>),
    Heap(Arc<Vec<u8>>),
}

impl MappedBytes {
    #[inline]
    fn as_slice(&self) -> &[u8] {
        match self {
            Self::Mmap(m) => m,
            Self::Heap(v) => v,
        }
    }
}

#[derive(Debug, Clone, Copy)]
struct Vsym2Header {
    n_files: usize,
    n_syms: usize,
    file_dir_off: usize,
    sym_records_off: usize,
    name_idx_off: usize,
    string_pool_off: usize,
}

#[inline]
fn kind_to_id(kind: &str) -> u8 {
    match kind {
        "fn" => 1,
        "class" => 2,
        "struct" => 3,
        "enum" => 4,
        "trait" => 5,
        "impl" => 6,
        "mod" => 7,
        "interface" => 8,
        "type" => 9,
        "const" => 10,
        "var" => 11,
        _ => 0,
    }
}

#[inline]
fn id_to_kind(id: u8) -> &'static str {
    match id {
        1 => "fn",
        2 => "class",
        3 => "struct",
        4 => "enum",
        5 => "trait",
        6 => "impl",
        7 => "mod",
        8 => "interface",
        9 => "type",
        10 => "const",
        11 => "var",
        _ => "decl",
    }
}

#[inline]
fn read_u32_le(raw: &[u8], off: usize) -> u32 {
    u32::from_le_bytes(raw[off..off + 4].try_into().unwrap())
}

#[inline]
fn read_u64_le(raw: &[u8], off: usize) -> u64 {
    u64::from_le_bytes(raw[off..off + 8].try_into().unwrap())
}

fn parse_header(raw: &[u8]) -> Option<Vsym2Header> {
    if raw.len() < VSYM2_HEADER_SIZE || &raw[0..8] != VSYM2_MAGIC {
        return None;
    }
    let n_files = usize::try_from(read_u64_le(raw, 8)).ok()?;
    let n_syms = usize::try_from(read_u64_le(raw, 16)).ok()?;
    let file_dir_off = usize::try_from(read_u64_le(raw, 24)).ok()?;
    let sym_records_off = usize::try_from(read_u64_le(raw, 32)).ok()?;
    let name_idx_off = usize::try_from(read_u64_le(raw, 40)).ok()?;
    let string_pool_off = usize::try_from(read_u64_le(raw, 48)).ok()?;

    if file_dir_off != VSYM2_HEADER_SIZE {
        return None;
    }
    if file_dir_off.checked_add(n_files.checked_mul(FILE_DIR_REC_SIZE)?)? != sym_records_off {
        return None;
    }
    if sym_records_off.checked_add(n_syms.checked_mul(SYM_REC_SIZE)?)? != name_idx_off {
        return None;
    }
    if name_idx_off.checked_add(n_syms.checked_mul(NAME_IDX_REC_SIZE)?)? != string_pool_off {
        return None;
    }
    if string_pool_off > raw.len() {
        return None;
    }
    Some(Vsym2Header {
        n_files,
        n_syms,
        file_dir_off,
        sym_records_off,
        name_idx_off,
        string_pool_off,
    })
}

/// Serialize a path -> symbols map into the zero-copy `VSYM2` binary format.
pub(crate) fn serialize_vsym2(by_path: &HashMap<String, Vec<IndexedSymbol>>) -> Vec<u8> {
    let mut paths: Vec<&String> = by_path
        .iter()
        .filter(|(_, syms)| !syms.is_empty())
        .map(|(p, _)| p)
        .collect();
    paths.sort_unstable();

    let n_files = paths.len();
    let n_syms: usize = paths.iter().map(|p| by_path[*p].len()).sum();

    let mut string_pool: Vec<u8> = Vec::with_capacity(n_files * 40 + n_syms * 48);
    let mut push_str = |s: &str| -> (u64, u32) {
        let off = string_pool.len() as u64;
        let bytes = s.as_bytes();
        string_pool.extend_from_slice(bytes);
        (off, bytes.len() as u32)
    };

    let mut file_dir_buf: Vec<u8> = Vec::with_capacity(n_files * FILE_DIR_REC_SIZE);
    let mut sym_records_buf: Vec<u8> = Vec::with_capacity(n_syms * SYM_REC_SIZE);
    let mut name_entries: Vec<(u64, u32, u32)> = Vec::with_capacity(n_syms);

    let mut sym_cursor: u32 = 0;
    for (file_id, path) in paths.iter().enumerate() {
        let syms = &by_path[*path];
        let (path_off, path_len) = push_str(path);
        let first_sym_idx = sym_cursor;
        let sym_count = syms.len() as u32;

        file_dir_buf.extend_from_slice(&path_off.to_le_bytes());
        file_dir_buf.extend_from_slice(&path_len.to_le_bytes());
        file_dir_buf.extend_from_slice(&first_sym_idx.to_le_bytes());
        file_dir_buf.extend_from_slice(&sym_count.to_le_bytes());
        file_dir_buf.extend_from_slice(&0u32.to_le_bytes());

        for s in syms {
            let (name_off, name_len) = push_str(&s.hit.symbol);
            let (lower_off, lower_len) = if s.hit.symbol.bytes().all(|b| !b.is_ascii_uppercase()) {
                (name_off, name_len)
            } else {
                let lower = s.hit.symbol.to_ascii_lowercase();
                push_str(&lower)
            };
            let (sig_off, sig_len) = push_str(&s.hit.signature);

            let doc_sb = s.doc_start_byte.map(|v| v as u32).unwrap_or(u32::MAX);
            let doc_sl = s.doc_start_line.map(|v| v as u32).unwrap_or(u32::MAX);
            let kind_id = kind_to_id(&s.hit.kind);

            sym_records_buf.extend_from_slice(&name_off.to_le_bytes());
            sym_records_buf.extend_from_slice(&sig_off.to_le_bytes());
            sym_records_buf.extend_from_slice(&(file_id as u32).to_le_bytes());
            sym_records_buf.extend_from_slice(&name_len.to_le_bytes());
            sym_records_buf.extend_from_slice(&sig_len.to_le_bytes());
            sym_records_buf.extend_from_slice(&(s.hit.start_line as u32).to_le_bytes());
            sym_records_buf.extend_from_slice(&(s.hit.end_line as u32).to_le_bytes());
            sym_records_buf.extend_from_slice(&(s.hit.start_byte as u32).to_le_bytes());
            sym_records_buf.extend_from_slice(&(s.hit.end_byte as u32).to_le_bytes());
            sym_records_buf.extend_from_slice(&doc_sb.to_le_bytes());
            sym_records_buf.extend_from_slice(&doc_sl.to_le_bytes());
            sym_records_buf.push(kind_id);
            sym_records_buf.extend_from_slice(&[0u8; 3]);

            name_entries.push((lower_off, lower_len, sym_cursor));
            sym_cursor += 1;
        }
    }

    name_entries.sort_unstable_by(|a, b| {
        let sa = &string_pool[a.0 as usize..a.0 as usize + a.1 as usize];
        let sb = &string_pool[b.0 as usize..b.0 as usize + b.1 as usize];
        sa.cmp(sb).then_with(|| a.2.cmp(&b.2))
    });

    let file_dir_off = VSYM2_HEADER_SIZE as u64;
    let sym_records_off = file_dir_off + file_dir_buf.len() as u64;
    let name_idx_off = sym_records_off + sym_records_buf.len() as u64;
    let string_pool_off = name_idx_off + (n_syms * NAME_IDX_REC_SIZE) as u64;

    let mut out: Vec<u8> = Vec::with_capacity(string_pool_off as usize + string_pool.len());
    out.extend_from_slice(VSYM2_MAGIC);
    out.extend_from_slice(&(n_files as u64).to_le_bytes());
    out.extend_from_slice(&(n_syms as u64).to_le_bytes());
    out.extend_from_slice(&file_dir_off.to_le_bytes());
    out.extend_from_slice(&sym_records_off.to_le_bytes());
    out.extend_from_slice(&name_idx_off.to_le_bytes());
    out.extend_from_slice(&string_pool_off.to_le_bytes());
    out.extend_from_slice(&file_dir_buf);
    out.extend_from_slice(&sym_records_buf);
    for (lower_off, lower_len, sym_idx) in name_entries {
        out.extend_from_slice(&lower_off.to_le_bytes());
        out.extend_from_slice(&lower_len.to_le_bytes());
        out.extend_from_slice(&sym_idx.to_le_bytes());
    }
    out.extend_from_slice(&string_pool);
    out
}

/// Zero-copy mmap-backed `VSYM2` symbol index.
#[derive(Clone)]
pub(crate) struct Vsym2Index {
    raw: MappedBytes,
    hdr: Vsym2Header,
}

impl Vsym2Index {
    /// Open and mmap a `.vsym2` file directly with zero `HashMap` deserialization.
    pub(crate) fn open(path: &Path) -> Option<Self> {
        let file = fs::File::open(path).ok()?;
        let len = file.metadata().ok()?.len();
        if len < VSYM2_HEADER_SIZE as u64 {
            return None;
        }
        // Safety: `.vsym2` files are written atomically via temp file + rename and never mutated in place.
        let raw = match unsafe { memmap2::Mmap::map(&file) } {
            Ok(m) => MappedBytes::Mmap(Arc::new(m)),
            Err(_) => {
                let bytes = fs::read(path).ok()?;
                MappedBytes::Heap(Arc::new(bytes))
            }
        };
        let hdr = parse_header(raw.as_slice())?;
        Some(Self { raw, hdr })
    }

    pub(crate) fn from_bytes(bytes: Vec<u8>) -> Option<Self> {
        let hdr = parse_header(&bytes)?;
        Some(Self {
            raw: MappedBytes::Heap(Arc::new(bytes)),
            hdr,
        })
    }

    #[cfg(test)]
    pub(crate) fn n_files(&self) -> usize {
        self.hdr.n_files
    }

    #[cfg(test)]
    pub(crate) fn n_syms(&self) -> usize {
        self.hdr.n_syms
    }

    #[inline]
    fn pool_str(&self, off: u64, len: u32) -> Option<&str> {
        let raw = self.raw.as_slice();
        let start = self
            .hdr
            .string_pool_off
            .checked_add(usize::try_from(off).ok()?)?;
        let end = start.checked_add(len as usize)?;
        std::str::from_utf8(raw.get(start..end)?).ok()
    }

    #[inline]
    fn pool_bytes(&self, off: u64, len: u32) -> Option<&[u8]> {
        let raw = self.raw.as_slice();
        let start = self
            .hdr
            .string_pool_off
            .checked_add(usize::try_from(off).ok()?)?;
        let end = start.checked_add(len as usize)?;
        raw.get(start..end)
    }

    #[inline]
    fn file_dir_entry(&self, file_id: usize) -> Option<(&str, usize, usize)> {
        if file_id >= self.hdr.n_files {
            return None;
        }
        let raw = self.raw.as_slice();
        let rec = self.hdr.file_dir_off + file_id * FILE_DIR_REC_SIZE;
        let path_off = read_u64_le(raw, rec);
        let path_len = read_u32_le(raw, rec + 8);
        let first_sym = read_u32_le(raw, rec + 12) as usize;
        let sym_count = read_u32_le(raw, rec + 16) as usize;
        let path = self.pool_str(path_off, path_len)?;
        Some((path, first_sym, sym_count))
    }

    #[inline]
    fn file_path(&self, file_id: usize) -> Option<&str> {
        self.file_dir_entry(file_id).map(|(p, _, _)| p)
    }

    /// O(log N) binary search in `File Dir` for `path`.
    fn lookup_file_range(&self, path: &str) -> Option<(usize, usize)> {
        let mut lo = 0usize;
        let mut hi = self.hdr.n_files;
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            let (p, first_sym, sym_count) = self.file_dir_entry(mid)?;
            match p.cmp(path) {
                std::cmp::Ordering::Equal => return Some((first_sym, sym_count)),
                std::cmp::Ordering::Less => lo = mid + 1,
                std::cmp::Ordering::Greater => hi = mid,
            }
        }
        None
    }

    #[inline]
    fn sym_file_id(&self, sym_idx: usize) -> Option<usize> {
        if sym_idx >= self.hdr.n_syms {
            return None;
        }
        let raw = self.raw.as_slice();
        let rec = self.hdr.sym_records_off + sym_idx * SYM_REC_SIZE;
        Some(read_u32_le(raw, rec + 16) as usize)
    }

    fn decode_sym(&self, sym_idx: usize) -> Option<IndexedSymbol> {
        if sym_idx >= self.hdr.n_syms {
            return None;
        }
        let raw = self.raw.as_slice();
        let rec = self.hdr.sym_records_off + sym_idx * SYM_REC_SIZE;
        let name_off = read_u64_le(raw, rec);
        let sig_off = read_u64_le(raw, rec + 8);
        let file_id = read_u32_le(raw, rec + 16) as usize;
        let name_len = read_u32_le(raw, rec + 20);
        let sig_len = read_u32_le(raw, rec + 24);
        let start_line = read_u32_le(raw, rec + 28) as usize;
        let end_line = read_u32_le(raw, rec + 32) as usize;
        let start_byte = read_u32_le(raw, rec + 36) as usize;
        let end_byte = read_u32_le(raw, rec + 40) as usize;
        let doc_sb = read_u32_le(raw, rec + 44);
        let doc_sl = read_u32_le(raw, rec + 48);
        let kind_id = raw[rec + 52];

        let path = self.file_path(file_id)?;
        let symbol = self.pool_str(name_off, name_len)?;
        let signature = self.pool_str(sig_off, sig_len)?;

        Some(IndexedSymbol {
            hit: RepoSymbolHit {
                path: path.to_string(),
                symbol: symbol.to_string(),
                kind: id_to_kind(kind_id).to_string(),
                start_line,
                end_line,
                start_byte,
                end_byte,
                signature: signature.to_string(),
                from_delta: false,
            },
            doc_start_byte: if doc_sb == u32::MAX {
                None
            } else {
                Some(doc_sb as usize)
            },
            doc_start_line: if doc_sl == u32::MAX {
                None
            } else {
                Some(doc_sl as usize)
            },
        })
    }

    #[inline]
    fn name_idx_entry(&self, idx: usize) -> Option<(&[u8], usize)> {
        if idx >= self.hdr.n_syms {
            return None;
        }
        let raw = self.raw.as_slice();
        let rec = self.hdr.name_idx_off + idx * NAME_IDX_REC_SIZE;
        let off = read_u64_le(raw, rec);
        let len = read_u32_le(raw, rec + 8);
        let sym_idx = read_u32_le(raw, rec + 12) as usize;
        let bytes = self.pool_bytes(off, len)?;
        Some((bytes, sym_idx))
    }

    fn lower_bound_name(&self, key: &[u8]) -> usize {
        let mut lo = 0usize;
        let mut hi = self.hdr.n_syms;
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            match self.name_idx_entry(mid) {
                Some((name, _)) if name < key => lo = mid + 1,
                _ => hi = mid,
            }
        }
        lo
    }

    /// O(log N) outline lookup for a single file.
    pub(crate) fn read_outline(&self, path: &str) -> Vec<RepoSymbolHit> {
        let Some((first_sym, sym_count)) = self.lookup_file_range(path) else {
            return Vec::new();
        };
        let mut out = Vec::with_capacity(sym_count);
        for sym_idx in first_sym..first_sym.saturating_add(sym_count) {
            if let Some(s) = self.decode_sym(sym_idx) {
                out.push(s.hit);
            }
        }
        out
    }

    /// O(log N) lookup of a specific symbol's metadata in `path` (exact match first, then ASCII case-insensitive).
    pub(crate) fn read_symbol_meta(&self, path: &str, symbol_name: &str) -> Option<IndexedSymbol> {
        let (first_sym, sym_count) = self.lookup_file_range(path)?;
        let end = first_sym.saturating_add(sym_count);
        let mut ci_fallback: Option<usize> = None;
        for sym_idx in first_sym..end {
            if sym_idx >= self.hdr.n_syms {
                break;
            }
            let raw = self.raw.as_slice();
            let rec = self.hdr.sym_records_off + sym_idx * SYM_REC_SIZE;
            let name_off = read_u64_le(raw, rec);
            let name_len = read_u32_le(raw, rec + 20);
            let Some(name) = self.pool_str(name_off, name_len) else {
                continue;
            };
            if name == symbol_name {
                return self.decode_sym(sym_idx);
            }
            if ci_fallback.is_none() && name.eq_ignore_ascii_case(symbol_name) {
                ci_fallback = Some(sym_idx);
            }
        }
        ci_fallback.and_then(|idx| self.decode_sym(idx))
    }

    /// O(log N + K) exact ASCII-lowercased symbol name lookup.
    pub(crate) fn find_exact(
        &self,
        q_lower: &str,
        mut path_filter: impl FnMut(&str) -> bool,
    ) -> Vec<RepoSymbolHit> {
        let key = q_lower.as_bytes();
        let mut idx = self.lower_bound_name(key);
        let mut out = Vec::new();
        while idx < self.hdr.n_syms {
            let Some((name, sym_idx)) = self.name_idx_entry(idx) else {
                break;
            };
            if name != key {
                break;
            }
            if let Some(fid) = self.sym_file_id(sym_idx) {
                if let Some(p) = self.file_path(fid) {
                    if path_filter(p) {
                        if let Some(s) = self.decode_sym(sym_idx) {
                            out.push(s.hit);
                        }
                    }
                }
            }
            idx += 1;
        }
        out
    }

    /// O(log N + K) prefix ASCII-lowercased symbol name lookup.
    pub(crate) fn find_prefix(
        &self,
        q_lower: &str,
        mut path_filter: impl FnMut(&str) -> bool,
    ) -> Vec<RepoSymbolHit> {
        let key = q_lower.as_bytes();
        let mut idx = self.lower_bound_name(key);
        let mut out = Vec::new();
        while idx < self.hdr.n_syms {
            let Some((name, sym_idx)) = self.name_idx_entry(idx) else {
                break;
            };
            if !name.starts_with(key) {
                break;
            }
            if let Some(fid) = self.sym_file_id(sym_idx) {
                if let Some(p) = self.file_path(fid) {
                    if path_filter(p) {
                        if let Some(s) = self.decode_sym(sym_idx) {
                            out.push(s.hit);
                        }
                    }
                }
            }
            idx += 1;
        }
        out
    }

    /// Compact SIMD substring scan over the `Name Index` without deserializing any `HashMap`.
    pub(crate) fn find_substring(
        &self,
        q_lower: &str,
        mut path_filter: impl FnMut(&str) -> bool,
    ) -> Vec<RepoSymbolHit> {
        let finder = memmem::Finder::new(q_lower.as_bytes());
        let mut out = Vec::new();
        for idx in 0..self.hdr.n_syms {
            let Some((name, sym_idx)) = self.name_idx_entry(idx) else {
                break;
            };
            if finder.find(name).is_some() {
                if let Some(fid) = self.sym_file_id(sym_idx) {
                    if let Some(p) = self.file_path(fid) {
                        if path_filter(p) {
                            if let Some(s) = self.decode_sym(sym_idx) {
                                out.push(s.hit);
                            }
                        }
                    }
                }
            }
        }
        out
    }

    /// Iterate all symbols in files matching `path_filter`.
    pub(crate) fn all_symbols(
        &self,
        mut path_filter: impl FnMut(&str) -> bool,
    ) -> Vec<RepoSymbolHit> {
        let mut out = Vec::new();
        for file_id in 0..self.hdr.n_files {
            let Some((path, first_sym, sym_count)) = self.file_dir_entry(file_id) else {
                continue;
            };
            if !path_filter(path) {
                continue;
            }
            for sym_idx in first_sym..first_sym.saturating_add(sym_count) {
                if let Some(s) = self.decode_sym(sym_idx) {
                    out.push(s.hit);
                }
            }
        }
        out
    }

    /// Materialize `by_path` map (used only during Merkle-incremental rebuild from a parent commit).
    pub(crate) fn to_by_path(&self) -> HashMap<String, Vec<IndexedSymbol>> {
        let mut by_path = HashMap::with_capacity(self.hdr.n_files);
        for file_id in 0..self.hdr.n_files {
            let Some((path, first_sym, sym_count)) = self.file_dir_entry(file_id) else {
                continue;
            };
            let mut syms = Vec::with_capacity(sym_count);
            for sym_idx in first_sym..first_sym.saturating_add(sym_count) {
                if let Some(s) = self.decode_sym(sym_idx) {
                    syms.push(s);
                }
            }
            if !syms.is_empty() {
                by_path.insert(path.to_string(), syms);
            }
        }
        by_path
    }
}
