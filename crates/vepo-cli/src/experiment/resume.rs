use anyhow::{bail, ensure, Context, Result};
use serde_json::{json, Map, Value};
use std::collections::BTreeSet;
use std::env;
use std::fs;
use std::io::ErrorKind;
use std::path::Path;
use vepo_core::VepoConfig;

/// Version of the identity recipe, carried as the `vN:` prefix of `resume_key`.
/// Bump it whenever the hashed inputs change. Version 1 keys were bare hex and
/// hashed every environment variable.
const KEY_VERSION: u32 = 2;

/// Variables left out of the identity entirely. Checks inherit the caller's
/// environment unchanged (apart from the private scratch and cache overrides),
/// so a name belongs here only when it is rewritten by every shell on its own
/// and its inherited value carries nothing a deterministic check could use.
/// Anything that selects tools, locale, terminal behaviour or output width
/// (`PATH`, `HOME`, `TMPDIR`, `LANG`, `LC_*`, `TERM`, `PWD`, `COLUMNS`, `LINES`,
/// ...) and every unknown name stays in.
const IGNORED_ENV: &[&str] = &[
    // Path or last argument of the command the invoking shell ran last. Every
    // shell overwrites it at startup and after each command.
    "_",
    // Nesting depth of the invoking shell. It differs between a terminal, a
    // script and an agent harness, and a child shell recomputes its own.
    "SHLVL",
    // The invoking shell's previous directory. Checks start in a private
    // directory whose path is new on every run, so it never relates to it.
    "OLDPWD",
];

/// Variables whose value is an opaque per-session handle. Only whether each is
/// set enters the identity, so a check that asks "am I inside tmux, screen, an
/// SSH session or a terminal window?" still invalidates a report when the
/// answer changes, while a new tab, pane or connection does not.
const PRESENCE_ONLY_ENV: &[&str] = &[
    // Random identifier of the Terminal.app or iTerm2 tab.
    "TERM_SESSION_ID",
    "ITERM_SESSION_ID",
    // X11 window number of the terminal emulator.
    "WINDOWID",
    // Pane number within tmux. `TMUX` itself (server socket) stays in full.
    "TMUX_PANE",
    // GNU screen session name (`pid.tty.host`).
    "STY",
    // Pseudo-terminal device and client address and port of an SSH login.
    "SSH_TTY",
    "SSH_CLIENT",
    "SSH_CONNECTION",
    // launchd label of the application that started the shell on macOS.
    "XPC_SERVICE_NAME",
];

/// Most names listed per category when an environment mismatch is explained.
const MAX_NAMES: usize = 16;

fn framed(mut h: blake3::Hasher, parts: &[&[u8]]) -> String {
    for part in parts {
        h.update(&(part.len() as u64).to_le_bytes());
        h.update(part);
    }
    h.finalize().to_hex().to_string()
}

fn hash_parts(parts: &[&[u8]]) -> String {
    framed(blake3::Hasher::new(), parts)
}

/// The cache key plus optional keyed digests that explain a mismatch.
#[derive(Debug)]
pub(super) struct Identity {
    /// Decides reuse. Nothing else does.
    pub(super) key: String,
    /// Advisory `resume_identity` report object. `None` when no local secret is
    /// available; mismatches are then reported without detail.
    pub(super) diagnostics: Option<Value>,
}

/// Load or create the store-local secret that keys diagnostic digests. Without
/// it a report would let a reader confirm guesses of low-entropy values. Any
/// failure only costs the detail in mismatch messages.
fn diagnostic_secret(root: &Path) -> Option<[u8; 32]> {
    let dir = root.join(".vepo");
    let path = dir.join("experiment-resume.key");
    let read = || <[u8; 32]>::try_from(fs::read(&path).ok()?).ok();
    if let Some(secret) = read() {
        return Some(secret);
    }
    let mut secret = [0u8; 32];
    #[cfg(unix)]
    {
        use std::io::{Read, Write};
        fs::File::open("/dev/urandom")
            .ok()?
            .read_exact(&mut secret)
            .ok()?;
        // Publish without replacing so concurrent runs agree on one secret.
        let mut temp = tempfile::NamedTempFile::new_in(&dir).ok()?;
        temp.write_all(&secret).ok()?;
        if temp.persist_noclobber(&path).is_ok() {
            return Some(secret);
        }
    }
    read()
}

fn diagnostic_digest(secret: &[u8; 32], parts: &[&[u8]]) -> String {
    let mut all: Vec<&[u8]> = vec![b"vepo-experiment-resume-diagnostic-v1"];
    all.extend_from_slice(parts);
    framed(blake3::Hasher::new_keyed(secret), &all)[..16].to_string()
}

fn listed(label: &str, names: &[&String]) -> Option<String> {
    if names.is_empty() {
        return None;
    }
    // Names can come from an edited report. Bound and escape them.
    let shown: Vec<String> = names
        .iter()
        .take(MAX_NAMES)
        .map(|name| name.chars().take(64).flat_map(char::escape_debug).collect())
        .collect();
    let more = match names.len().saturating_sub(MAX_NAMES) {
        0 => String::new(),
        n => format!(" and {n} more"),
    };
    Some(format!("{label}: {}{more}", shown.join(", ")))
}

fn environment_difference(old: &Value, new: &Value) -> Option<String> {
    let (old, new) = (old.as_object()?, new.as_object()?);
    let changed: Vec<_> = new
        .iter()
        .filter(|(name, digest)| old.get(*name).is_some_and(|prior| prior != *digest))
        .map(|(name, _)| name)
        .collect();
    let added: Vec<_> = new.keys().filter(|name| !old.contains_key(*name)).collect();
    let removed: Vec<_> = old.keys().filter(|name| !new.contains_key(*name)).collect();
    let parts: Vec<_> = [
        listed("changed", &changed),
        listed("added", &added),
        listed("removed", &removed),
    ]
    .into_iter()
    .flatten()
    .collect();
    (!parts.is_empty()).then(|| parts.join("; "))
}

/// Name the identity components that differ between two `resume_identity`
/// objects, and the environment variables by name only. Returns `None` when
/// the recorded digests are absent or were keyed by another store.
pub(super) fn difference(old: &Value, new: Option<&Value>) -> Option<String> {
    let new = new?;
    if !old["key_id"].is_string() || old["key_id"] != new["key_id"] {
        return None;
    }
    let (before, after) = (
        old["components"].as_object()?,
        new["components"].as_object()?,
    );
    let mut parts = Vec::new();
    for (name, digest) in after {
        if before.get(name) == Some(digest) {
            continue;
        }
        let detail = (name == "environment")
            .then(|| environment_difference(&old["environment"], &new["environment"]))
            .flatten();
        parts.push(match detail {
            Some(detail) => format!("{name} ({detail})"),
            None => name.clone(),
        });
    }
    Some(if parts.is_empty() {
        "recorded component digests match this run, so the report was modified".into()
    } else {
        format!("differs in {}", parts.join(", "))
    })
}

fn executable_inputs(program: &str) -> Result<Vec<u8>> {
    let path = Path::new(program);
    let paths = if path.is_absolute() {
        vec![path.to_path_buf()]
    } else if program.contains('/') {
        // Relative paths are resolved within the immutable projected tree.
        vec![]
    } else {
        let path = env::var_os("PATH").unwrap_or_else(|| "/usr/bin:/bin".into());
        env::split_paths(&path)
            .filter(|dir| dir.is_absolute())
            .map(|dir| dir.join(program))
            .collect()
    };
    let mut inputs = Vec::new();
    // A launch can skip an earlier PATH entry because of permission or format
    // errors. Fingerprint all absolute candidates without guessing which runs.
    for path in paths {
        let metadata = match fs::metadata(&path) {
            Ok(metadata) if metadata.is_file() => metadata,
            Ok(_) => continue,
            Err(error)
                if matches!(
                    error.kind(),
                    ErrorKind::NotFound | ErrorKind::NotADirectory | ErrorKind::PermissionDenied
                ) =>
            {
                continue;
            }
            Err(error) => {
                return Err(error)
                    .with_context(|| format!("inspect check executable {}", path.display()))
            }
        };
        #[cfg(unix)]
        let (mode, uid, gid) = {
            use std::os::unix::fs::MetadataExt;
            (metadata.mode(), metadata.uid(), metadata.gid())
        };
        #[cfg(not(unix))]
        let (mode, uid, gid) = (0, 0, 0);
        let digest = if cfg!(unix) && mode & 0o111 == 0 {
            None
        } else {
            Some(hash_file(&path)?)
        };
        inputs.push((
            path.into_os_string().into_encoded_bytes(),
            mode,
            uid,
            gid,
            digest,
        ));
    }
    Ok(serde_json::to_vec(&inputs)?)
}

fn hash_file(path: &Path) -> Result<String> {
    let mut h = blake3::Hasher::new();
    h.update_reader(
        fs::File::open(path).with_context(|| format!("read evidence input {}", path.display()))?,
    )?;
    Ok(h.finalize().to_hex().to_string())
}

fn uses_slot(template: &str) -> bool {
    template.contains("{{slot}}")
        || template.contains("{{port_offset}}")
        || template.split("{{").skip(1).any(|part| {
            part.split_once("}}")
                .and_then(|(expression, _)| expression.split_once('+'))
                .is_some_and(|(number, variable)| {
                    variable.trim() == "slot" && number.trim().parse::<usize>().is_ok()
                })
        })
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
) -> Result<Identity> {
    ensure!(
        !context.trim().is_empty(),
        "resume context must be nonempty"
    );
    ensure!(
        cfg.sync_files.is_empty() && cfg.services.is_empty() && cfg.setup_cmd.is_none(),
        "resume does not support mutable setup, synced files or services"
    );
    // The private checkout chooses its slot after the cache lookup.
    ensure!(
        !cfg.env.values().any(|template| uses_slot(template)),
        "resume does not support slot-dependent [env] templates"
    );
    let config = serde_json::to_vec(cfg)?;
    let sources = serde_json::to_vec(sources)?;
    let encoded = serde_json::to_vec(command)?;
    let build = env::current_exe().context("resolve current build binary")?;
    let build_digest = hash_file(&build)?;

    let oracle = executable_inputs(&command[0])?;

    // Hash the environment in stable order. Values (including secrets) are never
    // serialized into the report or error messages.
    let mut vars = Vec::new();
    let mut present = Vec::new();
    for (name, value) in env::vars_os() {
        match name.to_str() {
            Some(known) if IGNORED_ENV.contains(&known) => {}
            Some(known) if PRESENCE_ONLY_ENV.contains(&known) => {
                present.push(name.into_encoded_bytes());
            }
            _ => vars.push((name.into_encoded_bytes(), value.into_encoded_bytes())),
        }
    }
    vars.sort();
    present.sort();
    let environment = serde_json::to_vec(&(&vars, &present))?;
    let canonical = fs::canonicalize(root).unwrap_or_else(|_| root.to_path_buf());
    let components: [(&str, &[u8]); 9] = [
        ("repository", canonical.as_os_str().as_encoded_bytes()),
        ("base", base.as_bytes()),
        ("deltas", &sources),
        ("command", &encoded),
        ("config", &config),
        ("build", build_digest.as_bytes()),
        ("executables", &oracle),
        ("environment", &environment),
        ("context", context.as_bytes()),
    ];
    let mut parts: Vec<&[u8]> = vec![b"vepo-experiment-resume-v2"];
    parts.extend(components.iter().map(|(_, bytes)| *bytes));
    let key = format!("v{KEY_VERSION}:{}", hash_parts(&parts));

    let diagnostics = diagnostic_secret(root).map(|secret| {
        let digest = |parts: &[&[u8]]| Value::String(diagnostic_digest(&secret, parts));
        let components: Map<String, Value> = components
            .iter()
            .map(|(name, bytes)| ((*name).to_owned(), digest(&[name.as_bytes(), bytes])))
            .collect();
        let mut variables: Map<String, Value> = vars
            .iter()
            .map(|(name, value)| {
                (
                    String::from_utf8_lossy(name).into_owned(),
                    digest(&[b"variable", name, value]),
                )
            })
            .collect();
        for name in &present {
            variables.insert(String::from_utf8_lossy(name).into_owned(), json!("set"));
        }
        json!({
            "key_id": digest(&[b"key-id"]),
            "components": components,
            "environment": variables,
        })
    });
    Ok(Identity { key, diagnostics })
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
pub(super) fn load(
    root: &Path,
    path: &Path,
    identity: &Identity,
    space: u64,
) -> Result<Vec<Value>> {
    let report: Value =
        serde_json::from_slice(&fs::read(path).context("read prior experiment report")?)
            .context("parse prior experiment report")?;
    ensure!(
        report["resumable"] != false,
        "prior report is marked non-resumable; run again without --resume"
    );
    let prior = report["resume_key"]
        .as_str()
        .context("prior report has no resume key; run again without --resume")?;
    if prior != identity.key {
        let version = prior
            .strip_prefix('v')
            .and_then(|rest| rest.split_once(':'))
            .map_or(Some(1), |(version, _)| version.parse::<u32>().ok());
        if version != Some(KEY_VERSION) {
            let (version, age) = match version {
                Some(v) if v < KEY_VERSION => (format!("v{v}"), "an older"),
                Some(v) => (format!("v{v}"), "a newer"),
                None => ("an unknown version".into(), "a different"),
            };
            bail!(
                "prior report was produced by {age} vepo (resume identity {version}, \
                 this build uses v{KEY_VERSION}); run again without --resume"
            );
        }
        match difference(&report["resume_identity"], identity.diagnostics.as_ref()) {
            Some(detail) => bail!("stale resume identity: {detail}"),
            None => bail!("stale resume identity"),
        }
    }
    let identity = identity.key.as_str();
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
    use std::path::PathBuf;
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
        row["seal"] = json!(seal(&dir, "v2:key", &row).unwrap());
        let report = json!({"resume_key":"v2:key","rows":[row, {"mask":2,"check":{"outcome":"inconclusive"}}]});
        fs::write(&report_path, serde_json::to_vec(&report).unwrap()).unwrap();
        let identity = |key: &str| Identity {
            key: key.into(),
            diagnostics: None,
        };
        let loaded = load(&dir, &report_path, &identity("v2:key"), 4).unwrap();
        assert_eq!(loaded.len(), 1);
        assert_eq!(loaded[0]["reused"], true);
        let error = |report: &Value, key: &str| {
            fs::write(&report_path, serde_json::to_vec(report).unwrap()).unwrap();
            load(&dir, &report_path, &identity(key), 4)
                .unwrap_err()
                .to_string()
        };
        // Reports without recorded digests fail closed with the generic message.
        assert_eq!(error(&report, "v2:stale"), "stale resume identity");

        let mut old = report.clone();
        old["resume_key"] = json!("0123abcd");
        assert!(error(&old, "v2:key").contains("an older vepo (resume identity v1"));
        // An old key is refused even if it somehow equals the digest part.
        old["resume_key"] = json!("key");
        assert!(error(&old, "v2:key").contains("an older vepo"));
        old["resume_key"] = json!("v3:key");
        assert!(error(&old, "v2:key").contains("a newer vepo (resume identity v3"));

        let mut marked = report.clone();
        marked["resumable"] = json!(false);
        assert!(error(&marked, "v2:key").contains("marked non-resumable"));
        marked.as_object_mut().unwrap().remove("resume_key");
        assert!(error(&marked, "v2:key").contains("marked non-resumable"));
        marked.as_object_mut().unwrap().remove("resumable");
        assert!(error(&marked, "v2:key").contains("no resume key"));
        fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    fn difference_names_components_and_variables_without_values() {
        let secret = [7u8; 32];
        let digest = |value: &str| diagnostic_digest(&secret, &[b"variable", value.as_bytes()]);
        let old = json!({
            "key_id": "id",
            "components": {"build": "b", "context": "c1", "environment": "e1"},
            "environment": {"KEPT": digest("same"), "TOKEN": digest("hunter2"), "GONE": digest("x"), "STY": "set"},
        });
        let new = json!({
            "key_id": "id",
            "components": {"build": "b", "context": "c2", "environment": "e2"},
            "environment": {"KEPT": digest("same"), "TOKEN": digest("hunter3"), "FRESH": digest("y")},
        });
        assert_eq!(
            difference(&old, Some(&new)).unwrap(),
            "differs in context, environment (changed: TOKEN; added: FRESH; removed: GONE, STY)"
        );
        assert!(difference(&old, Some(&old))
            .unwrap()
            .contains("was modified"));
        // Digests keyed by another store, or absent, explain nothing.
        let mut foreign = new.clone();
        foreign["key_id"] = json!("other");
        assert_eq!(difference(&old, Some(&foreign)), None);
        assert_eq!(difference(&Value::Null, Some(&new)), None);
        assert_eq!(difference(&old, None), None);
        // Names from an edited report are escaped and bounded.
        let mut many = serde_json::Map::new();
        for i in 0..40 {
            many.insert(format!("V{i:02}\u{1b}[31m"), json!("d"));
        }
        let hostile = json!({"key_id":"id","components":{"environment":"e0"},"environment":many});
        let text = difference(&hostile, Some(&new)).unwrap();
        assert!(
            !text.contains('\u{1b}') && text.contains("and 24 more"),
            "{text}"
        );
    }

    #[test]
    fn identity_ignores_only_the_documented_session_variables() {
        // Guard the list itself: widening it must be a deliberate, reviewed edit.
        assert_eq!(IGNORED_ENV, ["_", "SHLVL", "OLDPWD"]);
        assert_eq!(
            PRESENCE_ONLY_ENV,
            [
                "TERM_SESSION_ID",
                "ITERM_SESSION_ID",
                "WINDOWID",
                "TMUX_PANE",
                "STY",
                "SSH_TTY",
                "SSH_CLIENT",
                "SSH_CONNECTION",
                "XPC_SERVICE_NAME"
            ]
        );
    }
}
