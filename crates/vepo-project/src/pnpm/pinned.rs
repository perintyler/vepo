//! Optional process-local pin of the exact tool pair in a frozen installation.
//! No host paths are opened by a command using these bytes.
use super::{installation::open_regular, Tools};
use anyhow::{ensure, Context, Result};
use std::{
    ffi::CString,
    io::Read,
    os::fd::AsRawFd,
    path::{Path, PathBuf},
    sync::{Arc, Mutex},
};

#[derive(Clone)]
pub(crate) struct PinnedTools {
    pub node: Arc<Vec<u8>>,
    pub pnpm: Arc<Vec<u8>>,
}

struct Session {
    paths: [PathBuf; 2],
    hashes: [String; 2],
    tools: PinnedTools,
}

pub(super) fn acquire(tools: &Tools, expected: &[String; 2]) -> Result<PinnedTools> {
    static SESSION: Mutex<Option<Session>> = Mutex::new(None);
    pin(&SESSION, tools, expected)
}

fn pin(
    session: &Mutex<Option<Session>>,
    tools: &Tools,
    expected: &[String; 2],
) -> Result<PinnedTools> {
    // Serialize first use, including the reads. Publish only a complete pair.
    let mut guard = session
        .lock()
        .map_err(|_| anyhow::anyhow!("tool pin unavailable"))?;
    if let Some(current) = guard.as_ref() {
        ensure!(
            current.hashes == *expected
                && current.paths[0] == tools.node
                && current.paths[1] == tools.pnpm,
            "different node or pnpm requested, restart the pinned session"
        );
        return Ok(current.tools.clone());
    }
    let pinned = PinnedTools {
        node: snapshot(&tools.node, &expected[0])?,
        pnpm: snapshot(&tools.pnpm, &expected[1])?,
    };
    *guard = Some(Session {
        paths: [tools.node.clone(), tools.pnpm.clone()],
        hashes: expected.clone(),
        tools: pinned.clone(),
    });
    Ok(pinned)
}

const MAX_TOOL_BYTES: u64 = 256 * 1024 * 1024;

pub(super) fn require_executable(path: &Path) -> Result<()> {
    let source = CString::new(path.as_os_str().as_encoded_bytes())?;
    // SAFETY: source is a live, NUL-terminated string for the call.
    let access = unsafe {
        libc::faccessat(
            libc::AT_FDCWD,
            source.as_ptr(),
            libc::X_OK,
            libc::AT_EACCESS,
        )
    };
    ensure!(access == 0, "tool is not executable: {}", path.display());
    Ok(())
}

fn snapshot(path: &Path, expected: &str) -> Result<Arc<Vec<u8>>> {
    let mut file = open_regular(path)?;
    let meta = file.metadata()?;
    // Check the effective user on the descriptor we are reading. A mode-bit
    // check alone could promote files the user cannot execute.
    require_executable(Path::new(&format!("/proc/self/fd/{}", file.as_raw_fd())))?;
    ensure!(
        (1..=MAX_TOOL_BYTES).contains(&meta.len()),
        "invalid tool size: {}",
        path.display()
    );
    // File metadata only bounds the allocation. Hash the owned bytes that
    // the runner will actually serve, even on a concurrent in-place write.
    let len = meta.len() as usize;
    let mut bytes = Vec::new();
    bytes
        .try_reserve_exact(len)
        .context("allocating tool snapshot")?;
    bytes.resize(len, 0);
    file.read_exact(&mut bytes)?;
    ensure!(
        file.read(&mut [0])? == 0 && blake3::hash(&bytes).to_hex().as_str() == expected,
        "node or pnpm changed, run prepare-pnpm"
    );
    Ok(Arc::new(bytes))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::{fs, os::unix::fs::PermissionsExt};

    #[test]
    fn rejects_non_executable_or_oversized_tools() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let path = dir.path().join("tool");
        fs::write(&path, b"tool")?;
        fs::set_permissions(&path, fs::Permissions::from_mode(0o644))?;
        let hash = blake3::hash(b"tool").to_string();
        assert!(snapshot(&path, &hash).is_err());
        fs::set_permissions(&path, fs::Permissions::from_mode(0o755))?;
        fs::File::options()
            .write(true)
            .open(&path)?
            .set_len(MAX_TOOL_BYTES + 1)?;
        assert!(snapshot(&path, &hash)
            .unwrap_err()
            .to_string()
            .contains("invalid tool size"));
        Ok(())
    }

    #[test]
    fn only_a_complete_authenticated_pair_is_shared() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let tools = Tools {
            node: dir.path().join("node"),
            pnpm: dir.path().join("pnpm"),
        };
        for path in [&tools.node, &tools.pnpm] {
            fs::write(path, b"node")?;
            fs::set_permissions(path, fs::Permissions::from_mode(0o755))?;
        }
        let expected = ["node", "pnpm"].map(|s| blake3::hash(s.as_bytes()).to_string());
        let session = Mutex::new(None);
        assert!(pin(&session, &tools, &expected).is_err());
        fs::write(&tools.pnpm, b"pnpm")?;
        let first = pin(&session, &tools, &expected)?;

        fs::write(&tools.node, b"evil")?;
        fs::remove_file(&tools.pnpm)?;
        fs::write(&tools.pnpm, b"evil")?;
        let second = pin(&session, &tools, &expected)?;
        assert!(Arc::ptr_eq(&first.node, &second.node));
        assert!(Arc::ptr_eq(&first.pnpm, &second.pnpm));
        assert_eq!(second.node.as_slice(), b"node");
        assert_eq!(second.pnpm.as_slice(), b"pnpm");
        assert!(pin(&session, &tools, &tools.hashes()?).is_err());
        let other = Tools {
            node: dir.path().join("other"),
            pnpm: tools.pnpm.clone(),
        };
        assert!(pin(&session, &other, &expected).is_err());
        assert!(pin(&Mutex::new(None), &tools, &expected).is_err());
        Ok(())
    }
}
