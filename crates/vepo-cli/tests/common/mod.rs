use std::path::Path;
use std::sync::OnceLock;
use tempfile::TempDir;

/// Ensure this integration test binary writes local metrics into an isolated temporary
/// `VEPO_DATA_DIR` rather than the user's real `~/.local/share/vepo`, including for any
/// spawned `vepo` child processes and lease daemons.
pub fn ensure_isolated_data_dir() -> &'static Path {
    static DATA_DIR: OnceLock<TempDir> = OnceLock::new();
    let dir = DATA_DIR.get_or_init(|| {
        let d = TempDir::new().expect("create isolated VEPO_DATA_DIR");
        std::env::set_var("VEPO_DATA_DIR", d.path());
        d
    });
    dir.path()
}
