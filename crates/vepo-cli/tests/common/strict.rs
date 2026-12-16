//! Explicit refusal is the only acceptable result on a host that cannot
//! launch the required isolation (including nested Seatbelt in vepo check).
pub fn unavailable() -> bool {
    #[cfg(target_os = "macos")]
    {
        let probe = std::process::Command::new("/usr/bin/sandbox-exec")
            .args(["-p", "(version 1)(allow default)", "/usr/bin/true"])
            .output()
            .unwrap();
        !probe.status.success()
            && String::from_utf8_lossy(&probe.stderr)
                .contains("sandbox_apply: Operation not permitted")
    }
    #[cfg(target_os = "linux")]
    {
        !std::path::Path::new("/usr/bin/bwrap").is_file()
    }
}
