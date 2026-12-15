use serde::{Deserialize, Serialize};
use std::io::{BufRead, BufReader, Write};
use std::path::{Path, PathBuf};
use std::process::Command;

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct RgQuery {
    pub files_list: bool,
    pub cwd_rel: String,
    pub pattern: String,
    pub fixed_strings: bool,
    pub ignore_case: bool,
    pub smart_case: bool,
    pub word_regexp: bool,
    pub files_with_matches: bool,
    pub count_only: bool,
    pub line_number: bool,
    pub with_filename: Option<bool>,
    pub context_before: usize,
    pub context_after: usize,
    pub max_count: usize,
    pub globs: Vec<String>,
    pub paths: Vec<String>,
}

/// Entry point when `vepo` is invoked via a symlink named `rg` (`argv[0] == "rg"`).
/// Never returns: either prints indexed results from the active lease daemon (~1-2ms) and exits
/// with exact `rg` status (`0`/`1`), or immediately `execvp`s the real `rg` binary on fallback.
pub fn exec_or_run() -> ! {
    let t0 = std::time::Instant::now();
    let raw_args: Vec<String> = std::env::args().skip(1).collect();

    if let Some(reason) = should_bypass_env_or_tty(&raw_args) {
        log_rg_shim_event("fallback", reason, t0, &raw_args);
        exec_real_rg(&raw_args);
    }

    let Ok(cwd) = std::env::current_dir() else {
        log_rg_shim_event("fallback", "no_cwd", t0, &raw_args);
        exec_real_rg(&raw_args);
    };

    let (sock_path, canon_slot, canon_cwd, cwd_rel) =
        match resolve_slot_for_cwd(&cwd, &|k| std::env::var_os(k)) {
            Ok(resolved) => resolved,
            Err(SlotResolveFallback::Bypass { cwd, slot_dir }) => {
                vepo_project::slot_guidance::record_slot_bypass(
                    vepo_project::slot_guidance::BypassSurface::RgShim,
                    &vepo_project::slot_guidance::SlotBypass { cwd, slot_dir },
                    None,
                    None,
                );
                log_rg_shim_event("fallback", "outside_slot", t0, &raw_args);
                exec_real_rg(&raw_args);
            }
            Err(SlotResolveFallback::Reason(reason)) => {
                log_rg_shim_event("fallback", reason, t0, &raw_args);
                exec_real_rg(&raw_args);
            }
        };

    let Some(query) = parse_rg_args(&raw_args, &cwd_rel, &canon_slot, &canon_cwd) else {
        log_rg_shim_event("fallback", "unsupported_args", t0, &raw_args);
        exec_real_rg(&raw_args);
    };

    if let Some((exit_code, stdout)) = send_rg_to_lease(&sock_path, &query) {
        log_rg_shim_event("fast_path", "ok", t0, &raw_args);
        vepo_core::trace::record_rg_shim(
            Some(&canon_cwd),
            None,
            &raw_args,
            "fast_path",
            "ok",
            t0.elapsed().as_micros() as u64,
            Some(exit_code),
            Some(&stdout),
        );
        let mut out = std::io::stdout().lock();
        let _ = out.write_all(stdout.as_bytes());
        let _ = out.flush();
        std::process::exit(exit_code);
    }

    log_rg_shim_event("fallback", "lease_fallback", t0, &raw_args);
    exec_real_rg(&raw_args);
}

#[derive(Debug, PartialEq, Eq)]
enum SlotResolveFallback {
    Bypass { cwd: PathBuf, slot_dir: PathBuf },
    Reason(&'static str),
}

/// Resolve `(sock_path, canon_slot, canon_cwd, cwd_rel)` for the `rg` shim.
///
/// Canonicalizes `cwd` once and resolves in precedence order:
/// - Inside `VEPO_SLOT_DIR` with a live `VEPO_LEASE_SOCK`: uses the env fast path and skips
///   `.vepo-slot-meta` discovery.
/// - Otherwise (no env, outside `VEPO_SLOT_DIR`, or stale `VEPO_LEASE_SOCK` after a daemon
///   restart): walks up from `canon_cwd` via `discover_live_slot_meta(&canon_cwd)` so a
///   process in `slot-B` with stale `VEPO_SLOT_DIR=slot-A` routes to `slot-B` instead of
///   falling back as a false `outside_slot` bypass, while an invalid/dead `.vepo-slot-meta`
///   still properly reports a genuine bypass for a live `VEPO_SLOT_DIR=slot-A`.
fn resolve_slot_for_cwd(
    cwd: &Path,
    env: &dyn Fn(&str) -> Option<std::ffi::OsString>,
) -> Result<(PathBuf, PathBuf, PathBuf, String), SlotResolveFallback> {
    let env_sock = env("VEPO_LEASE_SOCK")
        .filter(|v| !v.is_empty())
        .map(PathBuf::from);
    let env_slot = env("VEPO_SLOT_DIR")
        .filter(|v| !v.is_empty())
        .map(PathBuf::from);

    let canon_cwd = std::fs::canonicalize(cwd).unwrap_or_else(|_| cwd.to_path_buf());
    let canon_env_slot = env_slot
        .as_ref()
        .map(|s| std::fs::canonicalize(s).unwrap_or_else(|_| s.clone()));

    if let (Some(sock), Some(canon_slot)) = (&env_sock, &canon_env_slot) {
        if let Ok(rel) = canon_cwd.strip_prefix(canon_slot) {
            if sock.exists() {
                let rel_str = rel.to_string_lossy().replace('\\', "/");
                return Ok((sock.clone(), canon_slot.clone(), canon_cwd, rel_str));
            }
        }
    }

    if let Some((meta, canon_meta_slot)) =
        vepo_project::slot_guidance::discover_live_slot_meta(&canon_cwd)
    {
        if let Ok(rel) = canon_cwd.strip_prefix(&canon_meta_slot) {
            let rel_str = rel.to_string_lossy().replace('\\', "/");
            return Ok((
                PathBuf::from(meta.sock_path),
                canon_meta_slot,
                canon_cwd,
                rel_str,
            ));
        }
    }

    match (env_sock, canon_env_slot) {
        (Some(sock), Some(canon_slot)) => {
            if !sock.exists() {
                return Err(SlotResolveFallback::Reason("missing_sock"));
            }
            Err(SlotResolveFallback::Bypass {
                cwd: canon_cwd,
                slot_dir: canon_slot,
            })
        }
        (None, _) => Err(SlotResolveFallback::Reason("no_sock_env")),
        (Some(_), None) => Err(SlotResolveFallback::Reason("no_slot_env")),
    }
}

fn log_rg_shim_event(mode: &str, reason: &str, t0: std::time::Instant, args: &[String]) {
    if mode != "fast_path" {
        vepo_core::trace::record_rg_shim(
            None,
            None,
            args,
            mode,
            reason,
            t0.elapsed().as_micros() as u64,
            None,
            None,
        );
    }
    let Ok(log_path) = std::env::var("VEPO_RG_SHIM_LOG") else {
        return;
    };
    if log_path.trim().is_empty() {
        return;
    }
    let ms = t0.elapsed().as_secs_f64() * 1000.0;
    let rec = serde_json::json!({
        "mode": mode,
        "reason": reason,
        "ms": (ms * 100.0).round() / 100.0,
        "args": args,
    });
    if let Ok(mut f) = std::fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(&log_path)
    {
        let _ = writeln!(f, "{rec}");
    }
}

fn should_bypass_env_or_tty(args: &[String]) -> Option<&'static str> {
    if std::env::var("VEPO_NO_RG_SHIM").as_deref() == Ok("1")
        || std::env::var("VEPO_NO_SHIM").as_deref() == Ok("1")
        || std::env::var("VEPO_NO_HOOKS").as_deref() == Ok("1")
    {
        return Some("bypass");
    }
    if std::env::var_os("RIPGREP_CONFIG_PATH").is_some_and(|v| !v.is_empty()) {
        return Some("ripgrep_config_path");
    }
    if args.is_empty() {
        return Some("empty_args");
    }
    #[cfg(unix)]
    unsafe {
        // Humans on an interactive TTY get real `rg`'s colors, headings, and hyperlinks.
        if libc::isatty(libc::STDOUT_FILENO) != 0 {
            return Some("tty");
        }
    }
    None
}

/// Strict allowlist parser for common agent `rg` invocations.
/// Returns `None` on ANY unsupported flag, stdin pipe, or out-of-slot/ignored path -> fail-open to real `rg`.
pub fn parse_rg_args(
    args: &[String],
    cwd_rel: &str,
    canon_slot: &Path,
    canon_cwd: &Path,
) -> Option<RgQuery> {
    let mut q = RgQuery {
        cwd_rel: cwd_rel.to_string(),
        ..Default::default()
    };
    let mut patterns: Vec<String> = Vec::new();
    let mut positional: Vec<String> = Vec::new();
    let mut after_dd = false;
    let mut i = 0usize;

    while i < args.len() {
        let a = &args[i];
        if after_dd {
            positional.push(a.clone());
            i += 1;
            continue;
        }
        if a == "--" {
            after_dd = true;
            i += 1;
            continue;
        }
        if a == "-" {
            return None; // explicit stdin
        }
        if a.starts_with("--") {
            match a.as_str() {
                "--files" => q.files_list = true,
                "--line-number" => q.line_number = true,
                "--no-line-number" => q.line_number = false,
                "--ignore-case" => {
                    q.ignore_case = true;
                    q.smart_case = false;
                }
                "--case-sensitive" => {
                    q.ignore_case = false;
                    q.smart_case = false;
                }
                "--smart-case" => {
                    q.smart_case = true;
                    q.ignore_case = false;
                }
                "--fixed-strings" => q.fixed_strings = true,
                "--word-regexp" => q.word_regexp = true,
                "--files-with-matches" => q.files_with_matches = true,
                "--count" => q.count_only = true,
                "--with-filename" => q.with_filename = Some(true),
                "--no-filename" => q.with_filename = Some(false),
                "--no-heading" | "--color=never" | "--no-messages" | "--no-config" => {}
                "--glob" | "-g" => {
                    i += 1;
                    q.globs.push(args.get(i)?.clone());
                }
                "--regexp" => {
                    i += 1;
                    patterns.push(args.get(i)?.clone());
                }
                "--max-count" => {
                    i += 1;
                    q.max_count = args.get(i)?.parse().ok()?;
                }
                "--context" => {
                    i += 1;
                    let n: usize = args.get(i)?.parse().ok()?;
                    q.context_before = n;
                    q.context_after = n;
                }
                "--before-context" => {
                    i += 1;
                    q.context_before = args.get(i)?.parse().ok()?;
                }
                "--after-context" => {
                    i += 1;
                    q.context_after = args.get(i)?.parse().ok()?;
                }
                _ => {
                    if let Some(v) = a.strip_prefix("--glob=") {
                        q.globs.push(v.to_string());
                    } else if let Some(v) = a.strip_prefix("--max-count=") {
                        q.max_count = v.parse().ok()?;
                    } else if let Some(v) = a.strip_prefix("--context=") {
                        let n: usize = v.parse().ok()?;
                        q.context_before = n;
                        q.context_after = n;
                    } else {
                        let v = a.strip_prefix("--regexp=")?;
                        patterns.push(v.to_string());
                    }
                }
            }
            i += 1;
            continue;
        }
        if a.starts_with('-') && a.len() > 1 {
            let chars: Vec<char> = a[1..].chars().collect();
            let mut ci = 0usize;
            while ci < chars.len() {
                match chars[ci] {
                    'n' => q.line_number = true,
                    'N' => q.line_number = false,
                    'i' => {
                        q.ignore_case = true;
                        q.smart_case = false;
                    }
                    's' => {
                        q.ignore_case = false;
                        q.smart_case = false;
                    }
                    'S' => {
                        q.smart_case = true;
                        q.ignore_case = false;
                    }
                    'F' => q.fixed_strings = true,
                    'w' => q.word_regexp = true,
                    'l' => q.files_with_matches = true,
                    'c' => q.count_only = true,
                    'H' => q.with_filename = Some(true),
                    'h' => q.with_filename = Some(false),
                    'g' | 'e' | 'm' | 'C' | 'A' | 'B' => {
                        let flag = chars[ci];
                        let val = if ci + 1 < chars.len() {
                            chars[ci + 1..].iter().collect::<String>()
                        } else {
                            i += 1;
                            args.get(i)?.clone()
                        };
                        match flag {
                            'g' => q.globs.push(val),
                            'e' => patterns.push(val),
                            'm' => q.max_count = val.parse().ok()?,
                            'C' => {
                                let n: usize = val.parse().ok()?;
                                q.context_before = n;
                                q.context_after = n;
                            }
                            'A' => q.context_after = val.parse().ok()?,
                            'B' => q.context_before = val.parse().ok()?,
                            _ => unreachable!(),
                        }
                        break;
                    }
                    _ => return None,
                }
                ci += 1;
            }
            i += 1;
            continue;
        }
        positional.push(a.clone());
        i += 1;
    }

    if !q.files_list {
        if patterns.is_empty() {
            if positional.is_empty() {
                return None;
            }
            patterns.push(positional.remove(0));
        }
        q.pattern = if patterns.len() == 1 {
            patterns.pop().unwrap()
        } else {
            let was_fixed = q.fixed_strings;
            q.fixed_strings = false;
            patterns
                .into_iter()
                .map(|p| {
                    if was_fixed {
                        let escaped: String = p
                            .chars()
                            .flat_map(|c| {
                                if "\\.+*?()|[]{}^$".contains(c) {
                                    vec!['\\', c]
                                } else {
                                    vec![c]
                                }
                            })
                            .collect();
                        format!("(?:{escaped})")
                    } else {
                        format!("(?:{p})")
                    }
                })
                .collect::<Vec<_>>()
                .join("|")
        };
        if q.pattern.is_empty() {
            return None;
        }
        if q.smart_case {
            q.ignore_case = !q.pattern.chars().any(|c| c.is_uppercase());
        }
    }

    // If stdin is piped (not a TTY) and no paths were given, real `rg` searches stdin -> fall back!
    #[cfg(unix)]
    if !q.files_list && positional.is_empty() {
        unsafe {
            if libc::isatty(libc::STDIN_FILENO) == 0 {
                // Check if stdin is `/dev/null` or empty vs a real pipe:
                let mut st: libc::stat = std::mem::zeroed();
                if libc::fstat(libc::STDIN_FILENO, &mut st) == 0
                    && (st.st_mode & libc::S_IFMT) == libc::S_IFIFO
                {
                    return None;
                }
            }
        }
    }

    // Validate all explicit path arguments stay inside `$SLOT` and outside ignored trees.
    for raw_p in positional {
        let joined = if Path::new(&raw_p).is_absolute() {
            PathBuf::from(&raw_p)
        } else {
            canon_cwd.join(&raw_p)
        };
        let canon_p = std::fs::canonicalize(&joined).ok()?;
        let rel = canon_p.strip_prefix(canon_slot).ok()?;
        let rel_str = rel.to_string_lossy().replace('\\', "/");
        if rel_str.starts_with("node_modules")
            || rel_str.contains("/node_modules")
            || rel_str.starts_with("target")
            || rel_str.starts_with(".git")
            || rel_str.starts_with(".vepo")
        {
            return None;
        }
        if !rel_str.is_empty() {
            q.paths.push(rel_str);
        }
    }

    Some(q)
}

#[cfg(unix)]
fn send_rg_to_lease(sock_path: &Path, query: &RgQuery) -> Option<(i32, String)> {
    use std::os::unix::net::UnixStream;
    use std::time::Duration;
    let mut stream = UnixStream::connect(sock_path).ok()?;
    stream
        .set_write_timeout(Some(Duration::from_millis(250)))
        .ok()?;
    stream
        .set_read_timeout(Some(Duration::from_millis(500)))
        .ok()?;
    let req = serde_json::json!({
        "op": if query.files_list { "files" } else { "rg" },
        "capture": false,
        "rg_req": query,
    });
    writeln!(stream, "{req}").ok()?;
    let _ = stream.flush();
    let mut line = String::new();
    let mut reader = BufReader::new(stream);
    reader.read_line(&mut line).ok()?;
    let val: serde_json::Value = serde_json::from_str(line.trim()).ok()?;
    if val["rg_fallback"].as_bool().unwrap_or(false) || !val["ok"].as_bool().unwrap_or(false) {
        return None;
    }
    let exit_code = val["rg_exit"].as_i64().unwrap_or(1) as i32;
    let stdout = val["rg_stdout"].as_str().unwrap_or("").to_string();
    Some((exit_code, stdout))
}

#[cfg(not(unix))]
fn send_rg_to_lease(_sock_path: &Path, _query: &RgQuery) -> Option<(i32, String)> {
    None
}

fn find_real_rg() -> PathBuf {
    if let Ok(explicit) = std::env::var("VEPO_REAL_RG") {
        if !explicit.trim().is_empty() {
            return PathBuf::from(explicit);
        }
    }
    let self_exe = std::env::current_exe()
        .ok()
        .and_then(|p| std::fs::canonicalize(p).ok());
    if let Ok(path_var) = std::env::var("PATH") {
        for dir in std::env::split_paths(&path_var) {
            let cand = dir.join("rg");
            if cand.is_file() {
                let canon = std::fs::canonicalize(&cand).unwrap_or_else(|_| cand.clone());
                if self_exe.as_ref() != Some(&canon)
                    && canon.file_name().and_then(|n| n.to_str()) != Some("vepo")
                {
                    return cand;
                }
            }
        }
    }
    for candidate in ["/opt/homebrew/bin/rg", "/usr/local/bin/rg", "/usr/bin/rg"] {
        let p = PathBuf::from(candidate);
        if p.is_file() {
            return p;
        }
    }
    PathBuf::from("rg")
}

fn exec_real_rg(args: &[String]) -> ! {
    let real_rg = find_real_rg();
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        let err = Command::new(&real_rg).args(args).exec();
        eprintln!("vepo rg shim: failed to exec {}: {err}", real_rg.display());
        std::process::exit(127);
    }
    #[cfg(not(unix))]
    {
        let status = Command::new(&real_rg)
            .args(args)
            .status()
            .map(|s| s.code().unwrap_or(1))
            .unwrap_or(127);
        std::process::exit(status);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_common_agent_rg_flags_and_rejects_unsupported() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = std::fs::canonicalize(tmp.path()).unwrap();
        std::fs::create_dir_all(slot.join("src")).unwrap();

        let args: Vec<String> = ["-in", "Tokenomics", "src"]
            .iter()
            .map(|s| s.to_string())
            .collect();
        let q = parse_rg_args(&args, "", &slot, &slot).expect("should parse -in");
        assert!(q.ignore_case);
        assert!(q.line_number);
        assert_eq!(q.pattern, "Tokenomics");
        assert_eq!(q.paths, vec!["src"]);

        // Unsupported `-U` falls back cleanly
        let multi: Vec<String> = ["-U", "foo\nbar"].iter().map(|s| s.to_string()).collect();
        assert!(parse_rg_args(&multi, "", &slot, &slot).is_none());

        // `node_modules` falls back cleanly
        std::fs::create_dir_all(slot.join("node_modules/pkg")).unwrap();
        let nm: Vec<String> = ["onClick", "node_modules/pkg"]
            .iter()
            .map(|s| s.to_string())
            .collect();
        assert!(parse_rg_args(&nm, "", &slot, &slot).is_none());
    }

    #[test]
    fn multi_pattern_fixed_strings_clears_fixed_flag_and_escapes_regex() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = std::fs::canonicalize(tmp.path()).unwrap();
        std::fs::create_dir_all(slot.join("src")).unwrap();

        let args: Vec<String> = ["-F", "-e", "foo", "-e", "bar", "src"]
            .iter()
            .map(|s| s.to_string())
            .collect();
        let q = parse_rg_args(&args, "", &slot, &slot).expect("should parse -F -e foo -e bar");
        assert!(!q.fixed_strings);
        assert_eq!(q.pattern, "(?:foo)|(?:bar)");

        let meta_args: Vec<String> = ["-F", "-e", "a.b", "-e", "c+d", "src"]
            .iter()
            .map(|s| s.to_string())
            .collect();
        let q_meta =
            parse_rg_args(&meta_args, "", &slot, &slot).expect("should escape regex metachars");
        assert!(!q_meta.fixed_strings);
        assert_eq!(q_meta.pattern, r"(?:a\.b)|(?:c\+d)");
    }

    #[test]
    fn resolve_slot_prefers_cwd_slot_meta_over_stale_env_slot() {
        use std::collections::HashMap;
        use std::ffi::OsString;
        use vepo_project::lease_client::{write_slot_meta, SlotMeta};

        let tmp = tempfile::tempdir().unwrap();
        let root = std::fs::canonicalize(tmp.path()).unwrap();
        let slot_a = root.join("slot-0");
        let slot_a_sub = slot_a.join("src");
        let slot_b = root.join("slot-6");
        let slot_b_sub = slot_b.join("crates/foo");
        let outside = root.join("primary");
        let bogus_dir = root.join("copied-meta");
        std::fs::create_dir_all(&slot_a_sub).unwrap();
        std::fs::create_dir_all(&slot_b_sub).unwrap();
        std::fs::create_dir_all(&outside).unwrap();
        std::fs::create_dir_all(&bogus_dir).unwrap();

        let sock_a = root.join("vepo-l-slot-0.sock");
        let sock_a_restarted = root.join("vepo-l-slot-0-new.sock");
        let sock_b = root.join("vepo-l-slot-6.sock");
        #[cfg(unix)]
        let mut listener_a = Some(std::os::unix::net::UnixListener::bind(&sock_a).unwrap());
        #[cfg(unix)]
        let _listener_a_restarted =
            std::os::unix::net::UnixListener::bind(&sock_a_restarted).unwrap();
        #[cfg(unix)]
        let mut listener_b = Some(std::os::unix::net::UnixListener::bind(&sock_b).unwrap());
        #[cfg(not(unix))]
        {
            std::fs::write(&sock_a, "").unwrap();
            std::fs::write(&sock_a_restarted, "").unwrap();
            std::fs::write(&sock_b, "").unwrap();
        }

        write_slot_meta(
            &slot_b,
            &SlotMeta {
                delta: "delta-b".into(),
                sock_path: sock_b.display().to_string(),
                slot_dir: slot_b.display().to_string(),
                repo_root: outside.display().to_string(),
            },
        )
        .unwrap();

        let stale_env_map: HashMap<&str, OsString> = HashMap::from([
            ("VEPO_SLOT_DIR", slot_a.as_os_str().to_os_string()),
            ("VEPO_LEASE_SOCK", sock_a.as_os_str().to_os_string()),
        ]);
        let stale_env = |k: &str| stale_env_map.get(k).cloned();

        // 1. Env fast path: inside slot-0 with live sock_a (no .vepo-slot-meta in slot-0).
        let (sock, canon_slot, canon_cwd, rel) =
            resolve_slot_for_cwd(&slot_a_sub, &stale_env).expect("env fast path");
        assert_eq!(sock, sock_a);
        assert_eq!(canon_slot, slot_a);
        assert_eq!(canon_cwd, slot_a_sub);
        assert_eq!(rel, "src");

        // 2. Inside live slot-6 with stale VEPO_SLOT_DIR=slot-0 -> resolves to slot-6, no bypass.
        let (sock, canon_slot, _, rel) =
            resolve_slot_for_cwd(&slot_b_sub, &stale_env).expect("should resolve to slot-6");
        assert_eq!(sock, sock_b);
        assert_eq!(canon_slot, slot_b);
        assert_eq!(rel, "crates/foo");

        // 3. Even if slot-0's socket is gone, live slot-6 still resolves via .vepo-slot-meta.
        #[cfg(unix)]
        drop(listener_a.take());
        std::fs::remove_file(&sock_a).unwrap();
        let (sock2, canon_slot2, _, rel2) =
            resolve_slot_for_cwd(&slot_b_sub, &stale_env).expect("should still resolve to slot-6");
        assert_eq!(sock2, sock_b);
        assert_eq!(canon_slot2, slot_b);
        assert_eq!(rel2, "crates/foo");

        // 4. Stale VEPO_LEASE_SOCK inside matching VEPO_SLOT_DIR recovers via .vepo-slot-meta.
        write_slot_meta(
            &slot_a,
            &SlotMeta {
                delta: "delta-a".into(),
                sock_path: sock_a_restarted.display().to_string(),
                slot_dir: slot_a.display().to_string(),
                repo_root: outside.display().to_string(),
            },
        )
        .unwrap();
        let (sock_rec, _, _, rel_rec) = resolve_slot_for_cwd(&slot_a_sub, &stale_env)
            .expect("should recover via slot-0 .vepo-slot-meta");
        assert_eq!(sock_rec, sock_a_restarted);
        assert_eq!(rel_rec, "src");

        // 5. Dead .vepo-slot-meta (missing sock_b) with LIVE slot-0 env -> genuine Bypass!
        #[cfg(unix)]
        {
            listener_a = Some(std::os::unix::net::UnixListener::bind(&sock_a).unwrap());
            drop(listener_b.take());
        }
        #[cfg(not(unix))]
        std::fs::write(&sock_a, "").unwrap();
        std::fs::remove_file(&sock_b).unwrap();
        assert_eq!(
            resolve_slot_for_cwd(&slot_b_sub, &stale_env),
            Err(SlotResolveFallback::Bypass {
                cwd: slot_b_sub.clone(),
                slot_dir: slot_a.clone(),
            })
        );

        // 6. Outside all slots with live slot-0 env -> genuine Bypass.
        assert_eq!(
            resolve_slot_for_cwd(&outside, &stale_env),
            Err(SlotResolveFallback::Bypass {
                cwd: outside.clone(),
                slot_dir: slot_a.clone(),
            })
        );

        // 7. Copied/bogus .vepo-slot-meta pointing at slot_a inside bogus_dir with no env
        //    must NOT emit a spurious Bypass.
        write_slot_meta(
            &bogus_dir,
            &SlotMeta {
                delta: "delta-a".into(),
                sock_path: sock_a.display().to_string(),
                slot_dir: slot_a.display().to_string(),
                repo_root: outside.display().to_string(),
            },
        )
        .unwrap();
        let empty_env = |_: &str| -> Option<OsString> { None };
        assert_eq!(
            resolve_slot_for_cwd(&bogus_dir, &empty_env),
            Err(SlotResolveFallback::Reason("no_sock_env"))
        );

        // 8. Partial env: VEPO_LEASE_SOCK only -> no_slot_env; VEPO_SLOT_DIR only -> no_sock_env.
        let sock_only = |k: &str| {
            if k == "VEPO_LEASE_SOCK" {
                Some(sock_a.as_os_str().to_os_string())
            } else {
                None
            }
        };
        assert_eq!(
            resolve_slot_for_cwd(&outside, &sock_only),
            Err(SlotResolveFallback::Reason("no_slot_env"))
        );
        let slot_only = |k: &str| {
            if k == "VEPO_SLOT_DIR" {
                Some(slot_a.as_os_str().to_os_string())
            } else {
                None
            }
        };
        assert_eq!(
            resolve_slot_for_cwd(&outside, &slot_only),
            Err(SlotResolveFallback::Reason("no_sock_env"))
        );

        // 9. Symlinked ancestor into live slot-6 resolves via .vepo-slot-meta, forged
        //    regular-file sock_path is rejected, and an invalid nested .vepo-slot-meta inside
        //    live slot-6 still resolves to outer slot-6.
        #[cfg(unix)]
        {
            listener_b = Some(std::os::unix::net::UnixListener::bind(&sock_b).unwrap());
            let link_parent = root.join("link-to-crates");
            std::os::unix::fs::symlink(slot_b.join("crates"), &link_parent).unwrap();
            let (sock_l, canon_l, _, rel_l) =
                resolve_slot_for_cwd(&link_parent.join("foo"), &empty_env)
                    .expect("symlinked ancestor into live slot-6");
            assert_eq!(sock_l, sock_b);
            assert_eq!(canon_l, slot_b);
            assert_eq!(rel_l, "crates/foo");

            // Forged regular-file sock_path (even with vepo-l-*.sock name) is rejected.
            let forged_dir = root.join("forged-repo");
            std::fs::create_dir_all(&forged_dir).unwrap();
            let fake_sock = root.join("vepo-l-fake.sock");
            std::fs::write(&fake_sock, "not a socket").unwrap();
            write_slot_meta(
                &forged_dir,
                &SlotMeta {
                    delta: "forged".into(),
                    sock_path: fake_sock.display().to_string(),
                    slot_dir: forged_dir.display().to_string(),
                    repo_root: outside.display().to_string(),
                },
            )
            .unwrap();
            assert_eq!(
                resolve_slot_for_cwd(&forged_dir, &empty_env),
                Err(SlotResolveFallback::Reason("no_sock_env"))
            );
            assert_eq!(
                resolve_slot_for_cwd(&forged_dir, &stale_env),
                Err(SlotResolveFallback::Bypass {
                    cwd: forged_dir.clone(),
                    slot_dir: slot_a.clone(),
                })
            );

            // Invalid nested .vepo-slot-meta inside live outer slot-6 falls through to slot-6.
            let nested_fixture = slot_b_sub.join("fixture");
            std::fs::create_dir_all(&nested_fixture).unwrap();
            write_slot_meta(
                &nested_fixture,
                &SlotMeta {
                    delta: "bad-nested".into(),
                    sock_path: fake_sock.display().to_string(),
                    slot_dir: nested_fixture.display().to_string(),
                    repo_root: outside.display().to_string(),
                },
            )
            .unwrap();
            let (sock_n, canon_n, _, rel_n) = resolve_slot_for_cwd(&nested_fixture, &stale_env)
                .expect("invalid nested meta should fall through to outer slot-6");
            assert_eq!(sock_n, sock_b);
            assert_eq!(canon_n, slot_b);
            assert_eq!(rel_n, "crates/foo/fixture");

            let _ = (&listener_a, &listener_b);
        }
    }
}
