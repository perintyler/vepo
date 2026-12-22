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

/// Give a standalone fixture its own Slot context. Callers that simulate a
/// lease can set their fixture-specific bindings after this.
#[allow(dead_code)] // Each integration test binary compiles common separately.
pub fn clear_slot_environment(command: &mut std::process::Command) {
    for name in [
        "VEPO_SLOT_DIR",
        "VEPO_SLOT",
        "VEPO_DELTA",
        "VEPO_TASK",
        "VEPO_LEASE_SOCK",
    ] {
        command.env_remove(name);
    }
}
