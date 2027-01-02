//! Retain unpromoted sibling alternatives without changing the live ref namespace.
//! Older collectors already trace pinned_gc_roots. Pages must not introduce blob
//! dependencies that cannot be reached through that one pinned parent.
mod page;

use super::{Delta, DeltaId, HashId, StoreError, VepoStore};
use rusqlite::{params, OptionalExtension, Transaction, TransactionBehavior};

const PAGE_ROWS: usize = page::MAX_ROWS;
const MAX_ROWS: usize = 4096;
const MAX_BYTES: usize = 128 * 1024 * 1024;

type Variants = Vec<(String, Delta)>;

fn invalid() -> StoreError {
    StoreError::Refused("invalid variant group or missing parent pin".into())
}

fn group_id(parent: &DeltaId, frames: &[u8]) -> String {
    let mut hash = blake3::Hasher::new();
    hash.update(b"vepo.variant-group.v1\0");
    hash.update(parent.as_str().as_bytes());
    hash.update(frames);
    hash.finalize().to_hex().to_string()
}

fn valid_id(id: &str) -> bool {
    id.len() == crate::DELTA_ID_LEN && id.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
}

fn groups_exist(conn: &rusqlite::Connection) -> rusqlite::Result<bool> {
    conn.query_row(
        "SELECT EXISTS(SELECT 1 FROM sqlite_master WHERE type='table' AND name='variant_groups')",
        [],
        |r| r.get(0),
    )
}

fn read_group(tx: &Transaction<'_>, group: &str) -> Result<(DeltaId, Vec<u8>), StoreError> {
    if !valid_id(group) {
        return Err(invalid());
    }
    let missing = || StoreError::NotFound(format!("variant group {group}"));
    if !groups_exist(tx)? {
        return Err(missing());
    }
    let (parent, frames, pinned): (String, Option<Vec<u8>>, bool) = tx
        .query_row(
            "SELECT g.parent_id, CASE WHEN length(g.frames) <= ?2 THEN g.frames END,
                EXISTS(SELECT 1 FROM pinned_gc_roots p
                       WHERE p.pin_id = 'variant-group:' || g.group_id
                         AND p.reason = 'variant-group' AND p.delta_id = g.parent_id)
         FROM variant_groups g WHERE g.group_id = ?1",
            params![group, MAX_BYTES],
            |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)),
        )
        .optional()?
        .ok_or_else(missing)?;
    let parent = HashId(parent);
    let frames = frames.ok_or_else(invalid)?;
    if !pinned
        || parent.as_str().len() != crate::DELTA_ID_LEN
        || group_id(&parent, &frames) != group
    {
        return Err(invalid());
    }
    Ok((parent, frames))
}

impl VepoStore {
    /// Discover retained groups after losing a receipt. The cursor is exclusive
    /// and need not still exist. This reads metadata only. Use load_variant_group
    /// to verify the stored bytes and parent pin before using any alternatives.
    pub fn list_variant_groups(
        &self,
        after: Option<&str>,
        limit: usize,
    ) -> Result<Vec<(String, DeltaId)>, StoreError> {
        if !(1..=1000).contains(&limit) {
            return Err(StoreError::Refused(
                "group limit must be 1 through 1000".into(),
            ));
        }
        if after.is_some_and(|id| !valid_id(id)) {
            return Err(StoreError::Refused(
                "expected a full lowercase variant group ID".into(),
            ));
        }
        if !groups_exist(&self.conn)? {
            return Ok(Vec::new());
        }
        let mut stmt = self.conn.prepare(
            "SELECT group_id, parent_id FROM variant_groups
             WHERE group_id > ?1 ORDER BY group_id ASC LIMIT ?2",
        )?;
        let mut rows = stmt.query(params![after.unwrap_or(""), limit])?;
        let mut groups = Vec::new();
        while let Some(row) = rows.next()? {
            let group: String = row.get(0)?;
            let parent: String = row.get(1)?;
            if !valid_id(&group) || !valid_id(&parent) {
                return Err(invalid());
            }
            groups.push((group, HashId(parent)));
        }
        Ok(groups)
    }

    /// Store a bounded set of alternatives. Only promotion through put_variants
    /// claims names, creates normal child records or updates history.
    pub fn store_variant_group(
        &self,
        from: &str,
        expected: &DeltaId,
        rows: &[(String, Delta)],
    ) -> Result<String, StoreError> {
        if rows.len() > MAX_ROWS {
            return Err(StoreError::Refused(format!(
                "at most {MAX_ROWS} variants per group"
            )));
        }
        Self::validate_destinations(rows.iter().map(|(name, _)| name))?;
        let _guard = self.acquire_pub_lock()?;
        let parent = self.fork_source(from, Some(expected))?;
        let mut frames = Vec::new();
        for chunk in rows.chunks(PAGE_ROWS) {
            let bytes = page::encode(&parent, chunk)?;
            if frames.len() + 4 + bytes.len() > MAX_BYTES {
                return Err(StoreError::Refused("variant group exceeds 128 MiB".into()));
            }
            frames.extend_from_slice(&(bytes.len() as u32).to_le_bytes());
            frames.extend_from_slice(&bytes);
        }
        let id = group_id(expected, &frames);
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        if self.fork_source(from, Some(expected))? != parent {
            return Err(invalid());
        }
        tx.execute_batch(
            "CREATE TABLE IF NOT EXISTS variant_groups(
                group_id TEXT PRIMARY KEY,
                parent_id TEXT NOT NULL,
                frames BLOB NOT NULL
            ) WITHOUT ROWID;",
        )?;
        let added = tx.execute(
            "INSERT INTO variant_groups(group_id,parent_id,frames) VALUES(?1,?2,?3)
             ON CONFLICT(group_id) DO NOTHING",
            params![id, expected.as_str(), frames],
        )?;
        if added == 1
            && tx.execute(
                "INSERT INTO pinned_gc_roots(pin_id,delta_id,owner_pid,reason,created_at)
             VALUES('variant-group:' || ?1, ?2, ?3, 'variant-group', ?4)",
                params![
                    id,
                    expected.as_str(),
                    std::process::id(),
                    chrono::Utc::now().to_rfc3339()
                ],
            )? != 1
        {
            return Err(invalid());
        }
        // Check both rows even on an idempotent retry or ignored insert.
        read_group(&tx, &id)?;
        tx.commit()?;
        Ok(id)
    }

    /// Load by full group ID, never by ref name or prefix. A caller that will
    /// promote these children holds the publication guard across both operations.
    pub fn load_variant_group(&self, group: &str) -> Result<(DeltaId, Variants), StoreError> {
        self.load_variant_group_matching(group, |_| true)
    }

    /// Decode and validate the complete group in storage order, retaining only
    /// matching children across pages. Keep the publication guard through
    /// projection to protect the parent blobs against concurrent drop and GC.
    pub fn load_variant_group_matching(
        &self,
        group: &str,
        keep: impl Fn(&str) -> bool,
    ) -> Result<(DeltaId, Variants), StoreError> {
        let tx = self.conn.unchecked_transaction()?;
        let (parent_id, frames) = read_group(&tx, group)?;
        let parent = self.get_delta(&parent_id)?;
        tx.commit()?;
        // Page boundaries, limits and uniqueness apply to all decoded names,
        // even if none of the children from a particular page are requested.
        let mut names = Vec::new();
        let mut bytes = frames.as_slice();
        let mut rows = Vec::new();
        while !bytes.is_empty() {
            if names.len() >= MAX_ROWS || !names.len().is_multiple_of(PAGE_ROWS) {
                return Err(invalid());
            }
            let (header, rest) = bytes.split_at_checked(4).ok_or_else(invalid)?;
            let len = u32::from_le_bytes(header.try_into().map_err(|_| invalid())?) as usize;
            let (page, rest) = rest.split_at_checked(len).ok_or_else(invalid)?;
            let chunk = page::decode(&parent, page)?;
            if chunk.is_empty() || chunk.len() > PAGE_ROWS {
                return Err(invalid());
            }
            for (name, child) in chunk {
                if keep(&name) {
                    rows.push((name.clone(), child));
                }
                names.push(name);
            }
            bytes = rest;
        }
        Self::validate_destinations(names.iter())?;
        Ok((parent_id, rows))
    }

    /// Select every named child in group order without publishing any refs.
    /// Keep the parent pinned for the operation even if the group is dropped.
    pub fn retain_variant_group(
        &self,
        group: &str,
    ) -> Result<(Variants, super::ReadPins<'_>), StoreError> {
        let _publication = self.acquire_pub_lock()?;
        let (parent, rows) = self.load_variant_group(group)?;
        let pins = self.retain_ids(std::iter::once(&parent))?;
        Ok((rows, pins))
    }

    /// Select retained children in caller order without publishing them. Their
    /// blobs are reachable from the exact parent validated by the group loader.
    /// The returned operation pin protects it even if the group is dropped.
    pub fn retain_variant_inputs(
        &self,
        group: &str,
        names: &[String],
    ) -> Result<(Vec<Delta>, super::ReadPins<'_>), StoreError> {
        if names.is_empty() || names.len() > MAX_ROWS {
            return Err(StoreError::Refused(format!(
                "expected between 1 and {MAX_ROWS} variants"
            )));
        }
        let mut requested = std::collections::HashSet::with_capacity(names.len());
        for name in names {
            if !requested.insert(name.as_str()) {
                return Err(StoreError::Refused(format!("repeated variant: {name}")));
            }
        }
        let _publication = self.acquire_pub_lock()?;
        let (parent, rows) =
            self.load_variant_group_matching(group, |name| requested.contains(name))?;
        let mut choices: std::collections::HashMap<_, _> = rows.into_iter().collect();
        let mut inputs = Vec::with_capacity(names.len());
        for name in names {
            let child = choices
                .remove(name)
                .ok_or_else(|| StoreError::NotFound(format!("variant {name}")))?;
            inputs.push(child);
        }
        let pins = self.retain_ids(std::iter::once(&parent))?;
        Ok((inputs, pins))
    }

    /// Drop exactly this group and its dedicated GC pin, leaving promoted refs intact.
    pub fn drop_variant_group(&self, group: &str) -> Result<(), StoreError> {
        let _guard = self.acquire_pub_lock()?;
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        read_group(&tx, group)?;
        if tx.execute("DELETE FROM variant_groups WHERE group_id = ?1", [group])? != 1
            || tx.execute("DELETE FROM pinned_gc_roots WHERE pin_id = 'variant-group:' || ?1 AND reason = 'variant-group'", [group])? != 1 {
            return Err(invalid());
        }
        tx.commit()?;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn list_groups_reads_only_metadata_and_survives_a_deleted_cursor() {
        let dir = tempfile::tempdir().unwrap();
        let writer = VepoStore::init(dir.path()).unwrap();
        let reader = VepoStore::open_readonly(dir.path()).unwrap();
        assert!(reader.list_variant_groups(None, 1000).unwrap().is_empty());
        assert!(reader.list_variant_groups(None, 0).is_err());
        assert!(reader.list_variant_groups(None, 1001).is_err());
        assert!(reader.list_variant_groups(Some("a"), 1).is_err());
        assert!(reader
            .list_variant_groups(Some(&"A".repeat(64)), 1)
            .is_err());

        // No frames or pins are needed to discover the IDs.
        writer
            .conn
            .execute_batch(
                "CREATE TABLE variant_groups(group_id TEXT PRIMARY KEY, parent_id TEXT NOT NULL)",
            )
            .unwrap();
        let first = "a".repeat(64);
        let last = "b".repeat(64);
        let parent = HashId("c".repeat(64));
        for id in [&last, &first] {
            writer
                .conn
                .execute(
                    "INSERT INTO variant_groups VALUES (?1, ?2)",
                    params![id, parent.as_str()],
                )
                .unwrap();
        }
        assert_eq!(
            reader.list_variant_groups(None, 1).unwrap(),
            [(first.clone(), parent.clone())]
        );
        writer
            .conn
            .execute("DELETE FROM variant_groups WHERE group_id=?1", [&first])
            .unwrap();
        assert_eq!(
            reader.list_variant_groups(Some(&first), 1).unwrap(),
            [(last.clone(), parent)]
        );
        assert!(reader
            .list_variant_groups(Some(&last), 1)
            .unwrap()
            .is_empty());
    }
}
