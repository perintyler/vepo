use anyhow::{ensure, Context, Result};
use serde_json::Value;
use std::collections::BTreeSet;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use vepo_core::VepoConfig;

fn hash_parts(parts: &[&[u8]]) -> String {
    let mut h = blake3::Hasher::new();
    for part in parts {
        h.update(&(part.len() as u64).to_le_bytes());
        h.update(part);
    }
    h.finalize().to_hex().to_string()
}

fn executable_path(program: &str) -> Option<PathBuf> {
    let path = Path::new(program);
    if path.components().count() > 1 || path.is_absolute() {
        return path.is_file().then(|| path.to_path_buf());
    }
    env::var_os("PATH").and_then(|paths| {
        env::split_paths(&paths)
            .map(|dir| dir.join(program))
            .find(|candidate| candidate.is_file())
    })
}

fn hash_file(path: &Path) -> Result<String> {
    let mut h = blake3::Hasher::new();
    h.update_reader(
        fs::File::open(path).with_context(|| format!("read evidence input {}", path.display()))?,
    )?;
    Ok(h.finalize().to_hex().to_string())
}

/// Build a privacy-safe cache key. Context must pin caller-controlled external inputs
/// such as toolchains, services, and any oracle dependencies that cannot be discovered.
pub(super) fn identity(
    root: &Path,
    cfg: &VepoConfig,
    base: &str,
    sources: &Value,
    command: &[String],
    context: &str,
) -> Result<String> {
    ensure!(
        !context.trim().is_empty(),
        "resume context must be nonempty"
    );
    ensure!(
        cfg.sync_files.is_empty() && cfg.services.is_empty() && cfg.setup_cmd.is_none(),
        "resume does not support mutable setup, synced files or services"
    );
    let config = serde_json::to_vec(cfg)?;
    let sources = serde_json::to_vec(sources)?;
    let encoded = serde_json::to_vec(command)?;
    let build = env::current_exe().context("resolve current build binary")?;
    let build_digest = hash_file(&build)?;

    let oracle = command
        .first()
        .and_then(|program| executable_path(program))
        .map(|path| hash_file(&path))
        .transpose()?
        .unwrap_or_else(|| "unresolved".to_owned());

    // Hash the complete environment in stable order; values (including secrets) are
    // never serialized into the report or error messages.
    let mut vars: Vec<_> = env::vars_os()
        .map(|(k, v)| (k.into_encoded_bytes(), v.into_encoded_bytes()))
        .collect();
    vars.sort();
    let environment = serde_json::to_vec(&vars)?;
    let root = fs::canonicalize(root).unwrap_or_else(|_| root.to_path_buf());
    Ok(hash_parts(&[
        b"vepo-experiment-resume-v1",
        root.as_os_str().as_encoded_bytes(),
        base.as_bytes(),
        &sources,
        &encoded,
        &config,
        build_digest.as_bytes(),
        oracle.as_bytes(),
        &environment,
        context.as_bytes(),
    ]))
}

fn log_bytes(root: &Path, id: &str) -> Result<[Vec<u8>; 3]> {
    ensure!(
        id.starts_with("log_")
            && id[4..].len() == 16
            && id[4..].bytes().all(|b| b.is_ascii_hexdigit()),
        "invalid local log id"
    );
    let dir = root.join(".vepo/logs");
    let stdout = fs::read(dir.join(format!("{id}.stdout"))).context("missing stdout log")?;
    let stderr = fs::read(dir.join(format!("{id}.stderr"))).context("missing stderr log")?;
    let combined = fs::read(dir.join(format!("{id}.combined"))).context("missing combined log")?;
    ensure!(
        combined.len() == stdout.len().saturating_add(stderr.len()),
        "incomplete local log"
    );
    let mut expected = stdout.clone();
    expected.extend_from_slice(&stderr);
    ensure!(combined == expected, "inconsistent local log");
    Ok([stdout, stderr, combined])
}

fn conclusive(row: &Value) -> bool {
    matches!(row["check"]["outcome"].as_str(), Some("pass" | "fail"))
        && row["check"]["input_digest"]
            .as_str()
            .is_some_and(|s| !s.is_empty())
        && row["check"]["auxiliary_digest"]
            .as_str()
            .is_some_and(|s| !s.is_empty())
        && row["check"]["log_id"].as_str().is_some()
}

/// Seal a completed row and the exact persisted local logs it references.
pub(super) fn seal(root: &Path, identity: &str, row: &Value) -> Result<String> {
    let mut row = row.clone();
    let object = row
        .as_object_mut()
        .context("experiment row must be an object")?;
    object.remove("seal");
    object.remove("reused");
    let row_bytes = serde_json::to_vec(&row)?;
    let id = row["check"]["log_id"]
        .as_str()
        .context("row has no log id")?;
    let logs = log_bytes(root, id)?;
    Ok(hash_parts(&[
        b"vepo-experiment-row-seal-v1",
        identity.as_bytes(),
        &row_bytes,
        &logs[0],
        &logs[1],
        &logs[2],
    ]))
}

/// Load only sealed, conclusive rows with complete local logs.
pub(super) fn load(root: &Path, path: &Path, identity: &str, space: u64) -> Result<Vec<Value>> {
    let report: Value =
        serde_json::from_slice(&fs::read(path).context("read prior experiment report")?)
            .context("parse prior experiment report")?;
    ensure!(
        report["resume_key"].as_str() == Some(identity),
        "stale resume identity"
    );
    let rows = report["rows"]
        .as_array()
        .context("prior report rows must be an array")?;
    ensure!(rows.len() <= 256, "too many prior rows");
    let mut seen = BTreeSet::new();
    let mut reusable = Vec::new();
    for source in rows {
        source
            .as_object()
            .context("prior report row must be an object")?;
        let mask = source["mask"]
            .as_u64()
            .context("prior row mask must be unsigned")?;
        ensure!(mask < space, "prior row mask is out of bounds");
        ensure!(seen.insert(mask), "duplicate prior row mask");
        if !conclusive(source) {
            continue;
        }
        let seal = source["seal"]
            .as_str()
            .context("conclusive row has no seal")?;
        ensure!(
            seal == self::seal(root, identity, source)?,
            "corrupt prior row seal"
        );

        let mut reused = source.clone();
        reused
            .as_object_mut()
            .unwrap()
            .insert("reused".into(), Value::Bool(true));
        reusable.push(reused);
    }
    Ok(reusable)
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    use std::time::{SystemTime, UNIX_EPOCH};

    fn fixture() -> (PathBuf, PathBuf) {
        let nonce = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let dir = env::temp_dir().join(format!("vepo-resume-{nonce}"));
        fs::create_dir_all(dir.join(".vepo/logs")).unwrap();
        let report = dir.join("report.json");
        (dir, report)
    }

    #[test]
    fn requires_nonempty_caller_context() {
        let err = identity(
            Path::new("."),
            &VepoConfig::default(),
            "base",
            &json!([]),
            &["true".into()],
            " ",
        )
        .unwrap_err();
        assert!(err.to_string().contains("nonempty"));
    }

    #[test]
    fn load_reuses_only_sealed_complete_conclusive_rows() {
        let (dir, report_path) = fixture();
        let id = "log_0123456789abcdef";
        let logs = dir.join(".vepo/logs");
        fs::write(logs.join(format!("{id}.stdout")), b"ok").unwrap();
        fs::write(logs.join(format!("{id}.stderr")), b"").unwrap();
        fs::write(logs.join(format!("{id}.combined")), b"ok").unwrap();
        let mut row = json!({"mask":1,"check":{"outcome":"pass","input_digest":"in","auxiliary_digest":"aux","log_id":id}});
        row["seal"] = json!(seal(&dir, "key", &row).unwrap());
        fs::write(&report_path, serde_json::to_vec(&json!({"resume_key":"key","rows":[row, {"mask":2,"check":{"outcome":"inconclusive"}}]})).unwrap()).unwrap();
        let loaded = load(&dir, &report_path, "key", 4).unwrap();
        assert_eq!(loaded.len(), 1);
        assert_eq!(loaded[0]["reused"], true);
        assert_eq!(
            load(&dir, &report_path, "stale", 2)
                .unwrap_err()
                .to_string(),
            "stale resume identity"
        );
        fs::remove_dir_all(dir).unwrap();
    }
}
