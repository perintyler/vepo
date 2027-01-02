//! A bounded page of conflict-free siblings. The group retains the parent,
//! so only its existing blob operations may depend on external CAS objects.
use crate::{
    is_slot_marker_path, validate_rel_path, BaseRef, Delta, DeltaId, DeltaOp, OpKind, Provenance,
    StoreError, VepoStore,
};
use std::io::{self, Write};

const MAGIC: &[u8] = b"VGP\x01";
pub(super) const MAX_ROWS: usize = 512;
const MAX_JSON: usize = 16 * 1024 * 1024;
type Fields = (String, Vec<DeltaOp>, Provenance);

fn invalid(reason: &str) -> StoreError {
    StoreError::Refused(format!("invalid variant page: {reason}"))
}

fn check_page(parent: &Delta, count: usize) -> Result<(), StoreError> {
    if !(1..=MAX_ROWS).contains(&count) {
        return Err(invalid("expected 1 to 512 variants"));
    }
    if parent.has_conflicts()
        || parent.id.as_str().len() != crate::DELTA_ID_LEN
        || !parent
            .id
            .as_str()
            .bytes()
            .all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
    {
        return Err(invalid("expected a conflict-free parent with a full ID"));
    }
    // Every decoded Delta owns its base.
    if parent.base.repo_root.len() + parent.base.git_oid.len() > MAX_JSON / count {
        return Err(invalid("expanded bases too large"));
    }
    Ok(())
}

fn check_ops(parent: &Delta, ops: &[DeltaOp]) -> Result<(), StoreError> {
    for op in ops {
        validate_rel_path(&op.path)?;
        if is_slot_marker_path(&op.path) {
            return Err(invalid("unexpected Slot marker"));
        }
        match &op.op {
            OpKind::PutBlob { .. } if !parent.ops.contains(op) => {
                return Err(invalid("new blobs require an ordinary variant"));
            }
            OpKind::RenameFile { from } => {
                validate_rel_path(from)?;
            }
            _ => {}
        }
    }
    Ok(())
}

#[derive(Default)]
struct Page(Vec<u8>);

impl Write for Page {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        if bytes.len() > MAX_JSON - self.0.len() {
            return Err(io::Error::other("variant page exceeds JSON limit"));
        }
        self.0.extend_from_slice(bytes);
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

// Bind the ordered original IDs independently of future changes to Delta::new.
// Each ID occupies exactly DELTA_ID_LEN ASCII bytes in this format.
fn child_ids(rows: &[(String, Delta)]) -> String {
    let mut hasher = blake3::Hasher::new();
    for (_, child) in rows {
        hasher.update(child.id.as_str().as_bytes());
    }
    hasher.finalize().to_hex().to_string()
}

pub(super) fn encode(parent: &Delta, rows: &[(String, Delta)]) -> Result<Vec<u8>, StoreError> {
    check_page(parent, rows.len())?;
    VepoStore::validate_destinations(rows.iter().map(|(name, _)| name))?;
    let mut fields = Vec::with_capacity(rows.len());
    for (name, child) in rows {
        if child.parents.as_slice() != std::slice::from_ref(&parent.id)
            || child.base != parent.base
            || child.has_conflicts()
        {
            return Err(invalid("expected a conflict-free child on the same base"));
        }
        check_ops(parent, &child.ops)?;
        fields.push((name, &child.ops, &child.provenance));
    }
    // Enforce the byte budget before serializing individual Deltas for ID checks.
    let mut page = Page::default();
    serde_json::to_writer(
        &mut page,
        &(&parent.id, &parent.base, child_ids(rows), fields),
    )?;
    for (_, child) in rows {
        if child.id
            != Delta::compute_id(
                &child.parents,
                &child.base,
                &child.ops,
                &[],
                &child.provenance,
            )
        {
            return Err(invalid("child content does not match its ID"));
        }
    }
    frame_page(&page.0)
}

fn frame_page(json: &[u8]) -> Result<Vec<u8>, StoreError> {
    let frame = zstd::bulk::compress(json, 3)?;
    let mut bytes = Vec::with_capacity(MAGIC.len() + frame.len() + blake3::OUT_LEN);
    bytes.extend_from_slice(MAGIC);
    bytes.extend_from_slice(&frame);
    let digest = blake3::hash(&bytes);
    bytes.extend_from_slice(digest.as_bytes());
    Ok(bytes)
}

pub(super) fn decode(parent: &Delta, bytes: &[u8]) -> Result<Vec<(String, Delta)>, StoreError> {
    if bytes.len() <= MAGIC.len() + blake3::OUT_LEN || !bytes.starts_with(MAGIC) {
        return Err(invalid("truncated or unsupported header"));
    }
    let (body, digest) = bytes.split_at(bytes.len() - blake3::OUT_LEN);
    let frame = &body[MAGIC.len()..];
    if frame.len() > zstd::zstd_safe::compress_bound(MAX_JSON)
        || blake3::hash(body).as_bytes() != digest
        || zstd::zstd_safe::find_frame_compressed_size(frame) != Ok(frame.len())
    {
        return Err(invalid("oversized or damaged frame"));
    }
    let Ok(Some(size)) = zstd::zstd_safe::get_frame_content_size(frame) else {
        return Err(invalid("missing uncompressed length"));
    };
    if size > MAX_JSON as u64 {
        return Err(invalid("uncompressed length exceeds limit"));
    }
    let json = zstd::bulk::decompress(frame, size as usize)?;
    let (id, base, expected_ids, fields): (DeltaId, BaseRef, String, Vec<Fields>) =
        serde_json::from_slice(&json)?;
    if id != parent.id || base != parent.base {
        return Err(invalid("unexpected parent or base"));
    }
    check_page(parent, fields.len())?;
    VepoStore::validate_destinations(fields.iter().map(|(name, _, _)| name))?;
    let mut rows = Vec::with_capacity(fields.len());
    for (name, ops, provenance) in fields {
        check_ops(parent, &ops)?;
        let child = Delta::new(vec![id.clone()], base.clone(), ops, vec![], provenance);
        rows.push((name, child));
    }
    if child_ids(&rows) != expected_ids {
        return Err(invalid(
            "reconstructed child IDs differ from original order",
        ));
    }
    Ok(rows)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{HashId, OpTier};

    fn fixture() -> (Delta, Delta) {
        let op = DeltaOp {
            path: "a".into(),
            tier: OpTier::Blob,
            key: "file:*".into(),
            op: OpKind::PutBlob {
                blob: HashId::from_bytes(b"a"),
                executable: false,
                base_hash: None,
            },
        };
        let parent = Delta::new(
            vec![],
            BaseRef {
                repo_root: "repo".into(),
                git_oid: "a".repeat(40),
            },
            vec![op.clone()],
            vec![],
            Provenance::new("test", "parent"),
        );
        let child = Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            vec![op],
            vec![],
            Provenance::new("test", "child"),
        );
        (parent, child)
    }

    #[test]
    fn preserves_names_and_ids_and_rejects_corruption() {
        let (parent, child) = fixture();
        let rows = vec![
            ("first".into(), child.clone()),
            ("second".into(), child.clone()),
        ];
        let mut bytes = encode(&parent, &rows).unwrap();
        assert_eq!(decode(&parent, &bytes).unwrap(), rows);
        assert!(decode(&child, &bytes).is_err());
        assert!(decode(&parent, &bytes[..bytes.len() - 1]).is_err());
        bytes[MAGIC.len()] ^= 1;
        assert!(decode(&parent, &bytes).is_err());
    }

    #[test]
    fn rejects_reordered_children_in_an_intact_frame() {
        let (parent, first) = fixture();
        let second = Delta::new(
            first.parents.clone(),
            first.base.clone(),
            vec![],
            vec![],
            Provenance::new("test", "second"),
        );
        let rows = vec![("first".into(), first), ("second".into(), second)];
        assert_eq!(
            decode(&parent, &encode(&parent, &rows).unwrap()).unwrap(),
            rows
        );

        let reversed: Vec<_> = rows
            .iter()
            .rev()
            .map(|(name, d)| (name, &d.ops, &d.provenance))
            .collect();
        let json =
            serde_json::to_vec(&(&parent.id, &parent.base, child_ids(&rows), reversed)).unwrap();
        let bytes = frame_page(&json).unwrap();
        let err = decode(&parent, &bytes).unwrap_err();
        assert!(err.to_string().contains("reconstructed child IDs"));
    }

    #[test]
    fn rejects_new_blob_operations_and_mismatched_ids() {
        let (parent, mut child) = fixture();
        child.ops[0].path = "b".into();
        let altered = Delta::new(
            child.parents,
            child.base,
            child.ops,
            vec![],
            child.provenance,
        );
        assert!(encode(&parent, &[("other".into(), altered)]).is_err());
        let (parent, mut child) = fixture();
        child.provenance.message.push('!');
        assert!(encode(&parent, &[("stale".into(), child)]).is_err());
    }

    #[test]
    fn bounds_rows_and_serialized_bytes() {
        let (parent, child) = fixture();
        let rows: Vec<_> = (0..=MAX_ROWS)
            .map(|i| (format!("v-{i}"), child.clone()))
            .collect();
        assert!(encode(&parent, &[]).is_err());
        assert!(encode(&parent, &rows).is_err());
        let bytes = encode(&parent, &rows[..MAX_ROWS]).unwrap();
        assert_eq!(decode(&parent, &bytes).unwrap(), rows[..MAX_ROWS]);
        let mut page = Page(vec![0; MAX_JSON]);
        assert!(page.write_all(b"x").is_err());
    }
}
