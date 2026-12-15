use std::sync::OnceLock;

/// Build identity embedded at compile time by the CLI binary and shared across crates.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub struct BuildInfo {
    pub sha: &'static str,
    pub dirty: bool,
}

impl BuildInfo {
    pub const UNKNOWN: Self = Self {
        sha: "unknown",
        dirty: false,
    };

    /// Format the version suffix used by `vepo --version`.
    pub fn format_version(self, pkg_version: &str) -> String {
        if self.sha == "unknown" {
            format!("{pkg_version} (unknown)")
        } else {
            let state = if self.dirty { "dirty" } else { "clean" };
            format!("{pkg_version} ({}, {state})", self.sha)
        }
    }
}

static BUILD_INFO: OnceLock<BuildInfo> = OnceLock::new();

/// Set the process-wide build identity once at binary startup.
pub fn set_build_info(info: BuildInfo) {
    let _ = BUILD_INFO.set(info);
}

/// Read the process-wide build identity (defaults to `BuildInfo::UNKNOWN`).
pub fn build_info() -> BuildInfo {
    *BUILD_INFO.get().unwrap_or(&BuildInfo::UNKNOWN)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn format_version_handles_clean_dirty_and_unknown() {
        let clean = BuildInfo {
            sha: "0ed7a5e",
            dirty: false,
        };
        assert_eq!(clean.format_version("0.1.0"), "0.1.0 (0ed7a5e, clean)");

        let dirty = BuildInfo {
            sha: "0ed7a5e",
            dirty: true,
        };
        assert_eq!(dirty.format_version("0.1.0"), "0.1.0 (0ed7a5e, dirty)");

        assert_eq!(
            BuildInfo::UNKNOWN.format_version("0.1.0"),
            "0.1.0 (unknown)"
        );
    }

    #[test]
    fn build_info_is_copy() {
        fn assert_copy<T: Copy>() {}
        assert_copy::<BuildInfo>();
    }
}
