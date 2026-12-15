use std::fs;
use std::io::{Read, Write};
use std::net::TcpStream;
use std::path::Path;
use std::process::{Child, Command, Stdio};
use std::time::{Duration, Instant};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

fn run_cmd(
    cwd: &Path,
    bin: &str,
    args: &[&str],
    stdin_data: Option<&str>,
) -> (i32, String, String) {
    let mut cmd = Command::new(bin);
    cmd.current_dir(cwd)
        .args(args)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    if stdin_data.is_some() {
        cmd.stdin(Stdio::piped());
    }
    let mut child = cmd.spawn().expect("spawn failed");
    if let Some(data) = stdin_data {
        child
            .stdin
            .as_mut()
            .unwrap()
            .write_all(data.as_bytes())
            .unwrap();
    }
    let out = child.wait_with_output().unwrap();
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
        String::from_utf8_lossy(&out.stderr).to_string(),
    )
}

fn http_get(port: u16) -> Option<String> {
    let mut stream = TcpStream::connect_timeout(
        &format!("127.0.0.1:{port}").parse().unwrap(),
        Duration::from_millis(200),
    )
    .ok()?;
    stream
        .set_read_timeout(Some(Duration::from_millis(500)))
        .ok()?;
    stream
        .write_all(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
        .ok()?;
    let mut resp = String::new();
    stream.read_to_string(&mut resp).ok()?;
    Some(resp)
}

fn wait_for_http(port: u16, expected_substr: &str, timeout: Duration) -> String {
    let deadline = Instant::now() + timeout;
    while Instant::now() < deadline {
        if let Some(resp) = http_get(port) {
            if resp.contains(expected_substr) {
                return resp;
            }
        }
        std::thread::sleep(Duration::from_millis(40));
    }
    panic!(
        "timed out waiting for http://127.0.0.1:{port} to contain `{expected_substr}` (last={:?})",
        http_get(port)
    );
}

struct ChildGuard(Child);
impl Drop for ChildGuard {
    fn drop(&mut self) {
        // SIGTERM lets `vepo serve` kill its server's process group; SIGKILL only as a fallback.
        unsafe { libc::kill(self.0.id() as i32, libc::SIGTERM) };
        let deadline = Instant::now() + Duration::from_secs(10);
        while Instant::now() < deadline {
            if matches!(self.0.try_wait(), Ok(Some(_))) {
                return;
            }
            std::thread::sleep(Duration::from_millis(20));
        }
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

/// Self-contained Mock Web App Test:
/// Spins up TWO parallel `vepo serve` dev servers on the SAME repo (`ui-blue` & `ui-green`),
/// verifies each serves its own Delta on its own port/slot, then performs a live zero-checkout
/// `vepo edit` and verifies live HMR reload over HTTP without touching the host repo!
#[test]
fn mock_webapp_parallel_serve_and_live_hmr() {
    // Skip gracefully if `node` is not installed in a minimal CI environment
    if Command::new("node").arg("--version").output().is_err() {
        return;
    }

    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "web@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "Web"], None);

    fs::create_dir_all(p.join("src")).unwrap();
    fs::write(
        p.join("server.mjs"),
        r#"import http from "node:http";
import fs from "node:fs";

const port = Number(process.env.PORT || 3000);
const server = http.createServer((_req, res) => {
  const html = fs.readFileSync("src/page.html", "utf8");
  const css = fs.readFileSync("src/styles.css", "utf8");
  res.writeHead(200, {
    "Content-Type": "text/html",
    "X-Vepo-Delta": process.env.VEPO_DELTA || "",
    "X-Vepo-Slot": process.env.VEPO_SLOT || "",
  });
  res.end(`<style>${css}</style>${html}`);
});
server.listen(port, "127.0.0.1");
"#,
    )
    .unwrap();
    fs::write(p.join("src/page.html"), "<h1>Base App</h1>\n").unwrap();
    fs::write(p.join("src/styles.css"), "body { color: black; }\n").unwrap();

    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "initial mock webapp"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "ui-blue"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "ui-green"], None).0, 0);

    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "ui-blue", "src/page.html", "--stdin"],
            Some("<h1>Blue Feature</h1>\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "ui-blue", "src/styles.css", "--stdin"],
            Some("body { color: blue; }\n"),
        )
        .0,
        0
    );

    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "ui-green", "src/page.html", "--stdin"],
            Some("<h1>Green Feature</h1>\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "ui-green", "src/styles.css", "--stdin"],
            Some("body { color: green; }\n"),
        )
        .0,
        0
    );

    let free_port = || -> u16 {
        std::net::TcpListener::bind("127.0.0.1:0")
            .unwrap()
            .local_addr()
            .unwrap()
            .port()
    };
    let port_blue = free_port();
    let port_green = free_port();
    let port_blue_s = port_blue.to_string();
    let port_green_s = port_green.to_string();

    // Launch TWO parallel `vepo serve` dev servers simultaneously on the SAME repo!
    let _srv_blue = ChildGuard(
        Command::new(vepo_bin())
            .current_dir(p)
            .args([
                "serve",
                "ui-blue",
                "--port",
                &port_blue_s,
                "--poll-ms",
                "50",
                "--",
                "node",
                "server.mjs",
            ])
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .spawn()
            .expect("spawn blue server"),
    );

    let _srv_green = ChildGuard(
        Command::new(vepo_bin())
            .current_dir(p)
            .args([
                "serve",
                "ui-green",
                "--port",
                &port_green_s,
                "--poll-ms",
                "50",
                "--",
                "node",
                "server.mjs",
            ])
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .spawn()
            .expect("spawn green server"),
    );

    // 1. Both live servers serve their distinct Deltas concurrently!
    let resp_blue = wait_for_http(port_blue, "Blue Feature", Duration::from_secs(5));
    let resp_green = wait_for_http(port_green, "Green Feature", Duration::from_secs(5));
    assert!(resp_blue.contains("color: blue"));
    assert!(resp_blue.contains("X-Vepo-Delta: ui-blue"));
    assert!(resp_green.contains("color: green"));
    assert!(resp_green.contains("X-Vepo-Delta: ui-green"));

    // 2. Live zero-checkout edit while BOTH servers are running -> live HMR sync over HTTP!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "ui-blue", "src/page.html", "--stdin"],
            Some("<h1>Blue Feature v2 LIVE</h1>\n"),
        )
        .0,
        0
    );

    let resp_blue_v2 = wait_for_http(port_blue, "Blue Feature v2 LIVE", Duration::from_secs(3));
    assert!(resp_blue_v2.contains("color: blue"));

    // Green server is completely unaffected!
    let resp_green_still = wait_for_http(port_green, "Green Feature", Duration::from_secs(2));
    assert!(!resp_green_still.contains("v2 LIVE"));

    // Host repo on disk STILL has `<h1>Base App</h1>` and 100% clean git status!
    assert_eq!(
        fs::read_to_string(p.join("src/page.html")).unwrap(),
        "<h1>Base App</h1>\n"
    );
    let (_, st, _) = run_cmd(p, "git", &["status", "--porcelain"], None);
    assert!(st.trim().is_empty());
}
