use serde::Deserialize;
use std::collections::HashSet;
use std::io::Read;
use std::path::{Path, PathBuf};

const MAX_BYTES: usize = 64 * 1024;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Plan {
    pub(super) groups: Vec<Vec<String>>,
    pub(super) target_ref: String,
    pub(super) command: Vec<String>,
    #[serde(default)]
    pub(super) inputs: Vec<PathBuf>,
}

pub(super) fn load(path: &Path) -> Result<Plan, String> {
    if !path.is_absolute() {
        return Err("integration plan path must be absolute".into());
    }
    let file = std::fs::File::open(path).map_err(|e| format!("reading {}: {e}", path.display()))?;
    read_plan(file)
}

fn read_plan(reader: impl Read) -> Result<Plan, String> {
    let mut bytes = Vec::new();
    reader
        .take(MAX_BYTES as u64 + 1)
        .read_to_end(&mut bytes)
        .map_err(|e| e.to_string())?;
    if bytes.len() > MAX_BYTES {
        return Err("integration plan exceeds 64 KiB".into());
    }
    // Deserialize directly into Plan so duplicate fields cannot overwrite earlier values.
    let plan: Plan = serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;
    plan.validate()?;
    Ok(plan)
}

impl Plan {
    fn validate(&self) -> Result<(), String> {
        if !(1..=32).contains(&self.groups.len()) {
            return Err("expected 1 to 32 integration groups".into());
        }
        let mut names = HashSet::new();
        let mut count = 1;
        for group in &self.groups {
            if group.is_empty() || group.len() > 16 / count {
                return Err("expected nonempty groups and at most 16 combinations".into());
            }
            count *= group.len();
            for name in group {
                crate::validate_output_name(name)?;
                vepo_core::validate_ref_name(name)?;
                if name.starts_with('-') || !names.insert(name) {
                    return Err(format!(
                        "invalid or repeated integration Delta name: {name}"
                    ));
                }
            }
        }
        if !self.target_ref.starts_with("refs/heads/")
            && !self.target_ref.starts_with("refs/remotes/")
        {
            return Err("target_ref must be a full local or remote-tracking branch ref".into());
        }
        vepo_core::validate_ref_name(&self.target_ref)?;
        if self
            .command
            .first()
            .is_none_or(|exe| !Path::new(exe).is_absolute())
            || self.command.iter().any(|arg| arg.contains('\0'))
        {
            return Err("expected command argv with an absolute executable and no NULs".into());
        }
        if self
            .inputs
            .iter()
            .any(|p| !p.is_absolute() || p.as_os_str().as_encoded_bytes().contains(&0))
        {
            return Err("expected absolute integration input paths without NULs".into());
        }
        Ok(())
    }

    pub(super) fn selections(&self) -> Vec<Vec<String>> {
        let mut rows = vec![Vec::new()];
        for group in &self.groups {
            let mut next = Vec::new();
            for row in rows {
                for name in group {
                    let mut choice = row.clone();
                    choice.push(name.clone());
                    next.push(choice);
                }
            }
            rows = next;
        }
        rows
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn plan(groups: serde_json::Value) -> Plan {
        serde_json::from_value(json!({
            "groups": groups, "target_ref": "refs/heads/main", "command": ["/bin/true"]
        }))
        .unwrap()
    }

    #[test]
    fn bounded_plan_file() {
        let mut bytes =
            br#"{"groups":[["a"]],"target_ref":"refs/heads/main","command":["/bin/true"]}"#
                .to_vec();
        bytes.resize(MAX_BYTES, b' ');
        read_plan(&bytes[..]).unwrap();
        bytes.push(b' ');
        assert!(read_plan(&bytes[..]).is_err());
    }

    #[test]
    fn rejects_duplicate_and_unknown_fields() {
        for extra in [r#""command":["/bin/false"]"#, r#""unknown":true"#] {
            let input = format!(
                r#"{{"groups":[["a"]],"target_ref":"refs/heads/main","command":["/bin/true"],{extra}}}"#
            );
            assert!(read_plan(input.as_bytes()).is_err());
        }
    }

    #[test]
    fn ordered_product() {
        let p = plan(json!([["b", "a"], ["tests"], ["x", "y", "z"]]));
        p.validate().unwrap();
        assert_eq!(
            p.selections(),
            [
                ["b", "tests", "x"],
                ["b", "tests", "y"],
                ["b", "tests", "z"],
                ["a", "tests", "x"],
                ["a", "tests", "y"],
                ["a", "tests", "z"]
            ]
        );
    }

    #[test]
    fn bounded_product() {
        let mut p = plan(json!([]));
        assert!(p.validate().is_err());
        p.groups = (0..32).map(|i| vec![format!("n{i}")]).collect();
        for i in 0..4 {
            p.groups[i].push(format!("alt{i}"));
        }
        p.validate().unwrap();
        assert_eq!(p.selections().len(), 16);
        p.groups.push(vec!["extra".into()]);
        assert!(p.validate().is_err());
        p.groups.pop();
        p.groups[4].push("extra".into());
        assert!(p.validate().is_err());
    }

    #[test]
    fn reject_invalid_inputs() {
        for groups in [
            json!([[]]),
            json!([[""]]),
            json!([["x", "x"]]),
            json!([["x"], ["x"]]),
            json!([["HEAD"]]),
            json!([["bad..name"]]),
            json!([["a".repeat(64)]]),
        ] {
            assert!(plan(groups).validate().is_err());
        }
    }

    #[test]
    fn requires_explicit_ref_and_absolute_paths() {
        assert!(load(Path::new("plan.json")).is_err());
        let mut p = plan(json!([["x"]]));
        for target in [
            "main",
            "refs/tags/v1",
            "refs/heads/",
            "refs/heads/main^",
            "refs/heads/main~1",
            "refs/heads/main@{1}",
            "refs/heads/../main",
            "refs/remotes/",
            "refs/remotes//main",
            "refs/remotes/origin/*",
            "refs/remotes/origin/main.lock",
        ] {
            p.target_ref = target.into();
            assert!(p.validate().is_err());
        }
        p.target_ref = "refs/remotes/origin/main".into();
        p.validate().unwrap();
        p.inputs.push("relative".into());
        assert!(p.validate().is_err());
        p.inputs.clear();
        for argv in [
            vec![],
            vec!["check".into()],
            vec!["/bin/check".into(), "\0".into()],
        ] {
            p.command = argv;
            assert!(p.validate().is_err());
        }
    }
}
