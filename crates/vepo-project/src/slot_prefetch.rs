//! Hints for pinned Git reads. A miss always uses the ordinary lower layer.
use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::path::{Component, Path, PathBuf};
use vepo_lift::ts_lift::{extract_file, LangKind};

const MAX_BYTES: usize = 8 * 1024 * 1024;
const MAX_FILES: usize = 256;

fn relative(parent: &Path, spec: &str) -> Option<String> {
    let mut path = PathBuf::from(parent);
    for part in Path::new(spec).components() {
        match part {
            Component::CurDir => {}
            Component::Normal(name) => path.push(name),
            Component::ParentDir if path.pop() => {}
            _ => return None,
        }
    }
    path.to_str().map(str::to_owned)
}

fn edges(path: &str, bytes: &[u8]) -> Vec<String> {
    let parent = Path::new(path).parent().unwrap_or(Path::new(""));
    let mut paths = Vec::new();
    if let Some(lang @ (LangKind::JavaScript | LangKind::TypeScript | LangKind::Tsx)) =
        LangKind::from_path(path)
    {
        if let Some(file) = extract_file(lang, bytes) {
            for (module, _) in file.imports.into_values().take(MAX_FILES) {
                if !module.starts_with('.') {
                    continue;
                }
                if let Some(stem) = relative(parent, &module) {
                    for suffix in ["", ".ts", ".tsx", ".js", "/index.ts", "/index.js"] {
                        paths.push(format!("{stem}{suffix}"));
                    }
                }
            }
        }
    } else if path.ends_with(".c") || path.ends_with(".h") {
        for dir in parent.ancestors().take(8) {
            for name in ["Makefile", "Kconfig"] {
                paths.push(dir.join(name).to_string_lossy().into_owned());
            }
        }
        for line in String::from_utf8_lossy(bytes).lines() {
            if let Some(rest) = line.trim_start().strip_prefix("#include") {
                if let Some(spec) = rest
                    .trim_start()
                    .strip_prefix('"')
                    .and_then(|s| s.split('"').next())
                {
                    if let Some(rel) = relative(parent, spec) {
                        paths.push(rel);
                    }
                }
            }
            if paths.len() >= MAX_FILES {
                break;
            }
        }
    }
    paths
}

/// Bound the work even for cyclic imports. The supplied reader checks blob
/// size before allocating. Delta bytes guide traversal but never enter Git.
pub(crate) fn collect<'a>(
    roots: impl Iterator<Item = String>,
    mut delta: impl FnMut(&str) -> Option<&'a [u8]>,
    mut git: impl FnMut(&str, usize) -> Option<Vec<u8>>,
) -> BTreeMap<String, Vec<u8>> {
    let mut queue: VecDeque<_> = roots.take(MAX_FILES).collect();
    let mut seen = BTreeSet::new();
    let mut cached = BTreeMap::new();
    let mut budget = MAX_BYTES;
    while let Some(path) = queue.pop_front() {
        if seen.len() == MAX_FILES || budget == 0 {
            break;
        }
        if !seen.insert(path.clone()) || path == ".git" {
            continue;
        }
        let bytes = if let Some(bytes) = delta(&path) {
            bytes
        } else if let Some(bytes) = git(&path, budget) {
            cached.entry(path.clone()).or_insert(bytes).as_slice()
        } else {
            continue;
        };
        if bytes.len() <= budget {
            budget -= bytes.len();
            let room = MAX_FILES.saturating_sub(queue.len());
            queue.extend(edges(&path, bytes).into_iter().take(room));
        }
    }
    cached
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn follows_delta_imports_and_local_headers_without_copying_delta_or_escaping_root() {
        let cached = collect(
            ["src/x.ts".into(), "src/a.c".into()].into_iter(),
            |p| (p == "src/x.ts").then_some(&b"import { y } from './y'; export const x = y;"[..]),
            |p, _| {
                Some(match p {
                    "src/y.ts" => b"import './x'; export const y = 1;".to_vec(),
                    "src/a.c" => b"#include \"../lib/a.h\"\n#include \"../../outside\"".to_vec(),
                    "lib/a.h" | "src/Makefile" => vec![],
                    _ => return None,
                })
            },
        );
        assert_eq!(
            cached.keys().map(String::as_str).collect::<Vec<_>>(),
            ["lib/a.h", "src/Makefile", "src/a.c", "src/y.ts"]
        );
        assert!(relative(Path::new("src"), "../../outside").is_none());
    }
}
