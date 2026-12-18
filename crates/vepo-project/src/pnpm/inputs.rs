//! Preparation projects only package-manager inputs, never the working tree.
//! Both preparation and execution use this exact selection on the saved view.
use anyhow::{bail, ensure, Context, Result};
use std::{collections::BTreeMap, path::Path};
use vepo_core::store::drafts::Buffers;
use vepo_direct::{source::Leaf, VirtualView};

pub(super) type Files = BTreeMap<String, Vec<u8>>;

pub(super) fn select(view: &VirtualView<'_>, draft: &Buffers) -> Result<Files> {
    let mut inputs = Files::new();
    // list_files includes Git and the overlay. Recheck touched leaves because a
    // delete followed by recreation can have more than one op for a path.
    let mut paths = view.list_files()?;
    paths.extend(view.touched_paths());
    paths.extend(draft.keys().cloned());
    paths.sort_unstable();
    paths.dedup();
    for path in paths {
        let name = path.rsplit('/').next().unwrap();
        let modules = path.split('/').any(|part| part == "node_modules");
        let hook = name.contains("pnpmfile") || matches!(name, ".pnpmrc" | "pnpm-workspace.yml");
        let config = matches!(
            name,
            ".npmrc" | "pnpm-lock.yaml" | "pnpm-workspace.yaml" | ".node-version"
        );
        if !modules && !hook && !config && name != "package.json" && !path.ends_with(".patch") {
            continue;
        }
        let data = match draft.get(&path) {
            Some(buf) => buf.data.clone(),
            None => match view.leaf(&path)? {
                Leaf::Absent => continue,
                Leaf::Link(_) => bail!("unsupported linked installation input {path}"),
                Leaf::File(bytes, _) => bytes,
            },
        };
        ensure!(
            vepo_core::validate_rel_path(&path)? == path,
            "unsafe input {path}"
        );
        ensure!(
            !(modules || hook || config && path.contains('/')),
            "unsupported installation input {path}"
        );
        validate(&path, &data)?;
        inputs.insert(path, data);
    }
    for path in ["package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml"] {
        ensure!(
            inputs.contains_key(path),
            "missing {path} in selected revision"
        );
    }
    Ok(inputs)
}

fn validate(path: &str, bytes: &[u8]) -> Result<()> {
    let text = std::str::from_utf8(bytes).with_context(|| format!("non-UTF8 input {path}"))?;
    if path.ends_with("package.json") {
        let manifest: serde_json::Value =
            serde_json::from_str(text).with_context(|| format!("invalid manifest {path}"))?;
        ensure!(manifest.is_object(), "invalid manifest {path}");
        for stage in [
            "preinstall",
            "install",
            "postinstall",
            "prepare",
            "pnpm:devPreinstall",
        ] {
            ensure!(
                manifest["scripts"].get(stage).is_none(),
                "unsupported install script {stage} in {path}"
            );
        }
        for field in [
            "dependencies",
            "devDependencies",
            "optionalDependencies",
            "peerDependencies",
        ] {
            if let Some(deps) = manifest[field].as_object() {
                for spec in deps.values().filter_map(|v| v.as_str()) {
                    ensure!(
                        !spec.starts_with(['.', '/'])
                            && !spec.contains("://")
                            && !["file:", "link:", "git:", "git+", "github:", "portal:"]
                                .iter()
                                .any(|prefix| spec.starts_with(prefix)),
                        "unsupported dependency source in {path}"
                    );
                }
            }
        }
    } else if path == ".npmrc" {
        for line in text
            .lines()
            .map(str::trim)
            .filter(|s| !s.is_empty() && !s.starts_with('#'))
        {
            let ok = matches!(
                line,
                "engine-strict=true" | "engine-strict=false" | "node-linker=isolated"
            ) || line
                .strip_prefix("minimum-release-age=")
                .is_some_and(|n| n.parse::<u64>().is_ok());
            ensure!(ok, "unsupported or credential-bearing .npmrc setting");
        }
    } else if path == "pnpm-workspace.yaml" {
        // Conservative subset. pnpm still performs all parsing and resolution.
        for line in text
            .lines()
            .filter(|line| !line.trim().is_empty() && !line.trim_start().starts_with('#'))
        {
            if !line.starts_with(' ') {
                ensure!(
                    matches!(
                        line.trim(),
                        "packages:"
                            | "overrides:"
                            | "allowBuilds:"
                            | "minimumReleaseAgeExclude:"
                            | "patchedDependencies:"
                            | "catalog:"
                            | "catalogs:"
                    ),
                    "unsupported pnpm-workspace.yaml setting"
                );
            }
            ensure!(
                !line.contains("${") && !line.contains("://"),
                "unsupported substitution or URL in pnpm-workspace.yaml"
            );
        }
    } else if path == "pnpm-lock.yaml" {
        ensure!(
            !text
                .split("file:")
                .skip(1)
                .any(|s| s.starts_with(|c: char| !c.is_whitespace())),
            "unsupported file dependency in pnpm-lock.yaml"
        );
        for setting in ["tarball:", "git+", "type: git", "_authToken"] {
            ensure!(
                !text.contains(setting),
                "unsupported external resolution in pnpm-lock.yaml"
            );
        }
    }
    Ok(())
}

pub(super) fn workspace_dirs(files: &Files) -> impl Iterator<Item = &Path> {
    files
        .keys()
        .map(Path::new)
        .filter(|p| p.file_name().is_some_and(|s| s == "package.json"))
        .filter_map(Path::parent)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn lockfile_option_is_not_a_local_dependency() {
        validate("pnpm-lock.yaml", b"  excludeLinksFromLockfile: false").unwrap();
        assert!(validate("pnpm-lock.yaml", b"  specifier: file:../local").is_err());
    }
    #[test]
    fn rejects_unsupported_install_inputs_without_echoing_secrets() {
        let err = validate(".npmrc", b"//registry/:_authToken=DO_NOT_LOG").unwrap_err();
        assert!(!err.to_string().contains("DO_NOT_LOG"));
        assert!(validate(
            "a/package.json",
            br#"{"scripts":{"postinstall":"anything"}}"#
        )
        .is_err());
        assert!(validate(
            "package.json",
            br#"{"dependencies":{"lib":"file:../local"}}"#
        )
        .is_err());
        assert!(validate(
            "pnpm-workspace.yaml",
            b"packages:\n  - lib\nglobalPnpmfile: /host"
        )
        .is_err());
        validate("a/package.json", br#"{"scripts":{"build":"pnpm test"}}"#).unwrap();
    }
}
