use std::path::Path;
use std::process::Command;

fn git_stdout(args: &[&str]) -> Option<String> {
    let out = Command::new("git").args(args).output().ok()?;
    if !out.status.success() {
        return None;
    }
    let s = String::from_utf8(out.stdout).ok()?;
    let trimmed = s.trim();
    if trimmed.is_empty() {
        None
    } else {
        Some(trimmed.to_string())
    }
}

fn main() {
    println!("cargo:rerun-if-changed=build.rs");

    // Watch every workspace crate's source directory so editing any tracked source file
    // without staging immediately flips the embedded build identity from `clean` to `dirty`.
    for dir in [
        "src",
        "../vepo-core/src",
        "../vepo-lift/src",
        "../vepo-direct/src",
        "../vepo-git/src",
        "../vepo-project/src",
        "../vepo-mcp/src",
    ] {
        if Path::new(dir).exists() {
            println!("cargo:rerun-if-changed={dir}");
        }
    }

    if let Some(head_path) = git_stdout(&["rev-parse", "--git-path", "HEAD"]) {
        if Path::new(&head_path).exists() {
            println!("cargo:rerun-if-changed={head_path}");
            if let Ok(head_contents) = std::fs::read_to_string(&head_path) {
                if let Some(ref_name) = head_contents.trim().strip_prefix("ref: ") {
                    if let Some(ref_path) = git_stdout(&["rev-parse", "--git-path", ref_name]) {
                        if Path::new(&ref_path).exists() {
                            println!("cargo:rerun-if-changed={ref_path}");
                        }
                    }
                }
            }
        }
    }
    if let Some(index_path) = git_stdout(&["rev-parse", "--git-path", "index"]) {
        if Path::new(&index_path).exists() {
            println!("cargo:rerun-if-changed={index_path}");
        }
    }

    let sha = git_stdout(&["rev-parse", "--short=7", "HEAD"]).unwrap_or_else(|| "unknown".into());
    let dirty = if sha == "unknown" {
        false
    } else {
        Command::new("git")
            .args(["status", "--porcelain", "--untracked-files=no"])
            .output()
            .ok()
            .filter(|o| o.status.success())
            .map(|o| !o.stdout.is_empty())
            .unwrap_or(false)
    };

    let pkg_version = std::env::var("CARGO_PKG_VERSION").unwrap_or_else(|_| "0.0.0".into());
    let version_str = if sha == "unknown" {
        format!("{pkg_version} (unknown)")
    } else {
        let state = if dirty { "dirty" } else { "clean" };
        format!("{pkg_version} ({sha}, {state})")
    };

    println!("cargo:rustc-env=VEPO_GIT_SHA={sha}");
    println!("cargo:rustc-env=VEPO_GIT_DIRTY={dirty}");
    println!("cargo:rustc-env=VEPO_BUILD_VERSION={version_str}");
}
