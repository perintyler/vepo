use crate::vfs_engine::{
    SetAttrReq, SwitchDeltaReport, VfsAttr, VfsDirEntry, VfsEngine, VfsError, VfsStatFs,
};
use crate::RawWriteSet;
use serde::{Deserialize, Serialize};
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::thread::{self, JoinHandle};
use std::time::Duration;
use vepo_core::VepoStore;
use vepo_direct::VirtualView;

#[cfg(unix)]
use std::os::unix::net::{UnixListener, UnixStream};

const MAX_HEADER_BYTES: usize = 4 * 1024 * 1024;
const MAX_PAYLOAD_BYTES: usize = 64 * 1024 * 1024;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "op", rename_all = "snake_case")]
pub enum VfsRequest {
    Hello {
        auth_token: String,
    },
    Ping,
    StatFs,
    GetAttr {
        ino: u64,
    },
    Lookup {
        parent_ino: u64,
        name: String,
    },
    ReadDir {
        dir_ino: u64,
        cookie: u64,
        max_entries: usize,
    },
    Read {
        ino: u64,
        offset: u64,
        len: usize,
    },
    Write {
        ino: u64,
        offset: u64,
    },
    CreateFile {
        parent_ino: u64,
        name: String,
        mode: u32,
    },
    Mkdir {
        parent_ino: u64,
        name: String,
        mode: u32,
    },
    Symlink {
        parent_ino: u64,
        name: String,
        target: String,
    },
    ReadLink {
        ino: u64,
    },
    Remove {
        parent_ino: u64,
        name: String,
    },
    Rename {
        old_parent_ino: u64,
        old_name: String,
        new_parent_ino: u64,
        new_name: String,
    },
    SetAttr {
        ino: u64,
        req: SetAttrReq,
    },
    SwitchDelta {
        target: String,
        discard_upper: bool,
    },
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "status", rename_all = "snake_case")]
pub enum VfsResponse {
    OkHello {
        volume_name: String,
        delta_id: String,
        generation: u64,
    },
    OkPong {
        generation: u64,
    },
    OkStatFs(VfsStatFs),
    OkAttr(VfsAttr),
    OkDirEntries {
        entries: Vec<VfsDirEntry>,
        eof: bool,
    },
    OkBytes {
        len: usize,
    },
    OkWritten {
        written: u64,
    },
    OkReadLink {
        target: String,
    },
    OkEmpty,
    OkSwitchDelta(SwitchDeltaReport),
    Error {
        errno: i32,
        message: String,
    },
}

fn write_frame<W: Write>(w: &mut W, header_json: &[u8], payload: &[u8]) -> io::Result<()> {
    w.write_all(&(header_json.len() as u32).to_le_bytes())?;
    w.write_all(header_json)?;
    w.write_all(&(payload.len() as u32).to_le_bytes())?;
    if !payload.is_empty() {
        w.write_all(payload)?;
    }
    w.flush()
}

fn read_frame<R: Read>(r: &mut R) -> io::Result<(Vec<u8>, Vec<u8>)> {
    let mut len_buf = [0u8; 4];
    r.read_exact(&mut len_buf)?;
    let header_len = u32::from_le_bytes(len_buf) as usize;
    if header_len > MAX_HEADER_BYTES {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            format!("VFS header too large: {header_len}"),
        ));
    }
    let mut header = vec![0u8; header_len];
    r.read_exact(&mut header)?;

    r.read_exact(&mut len_buf)?;
    let payload_len = u32::from_le_bytes(len_buf) as usize;
    if payload_len > MAX_PAYLOAD_BYTES {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            format!("VFS payload too large: {payload_len}"),
        ));
    }
    let mut payload = vec![0u8; payload_len];
    if payload_len > 0 {
        r.read_exact(&mut payload)?;
    }
    Ok((header, payload))
}

fn map_err(e: VfsError) -> VfsResponse {
    VfsResponse::Error {
        errno: e.errno(),
        message: e.to_string(),
    }
}

fn dispatch_request(
    engine: &Arc<Mutex<VfsEngine>>,
    expected_token: &str,
    authed: &mut bool,
    req: VfsRequest,
    payload: &[u8],
) -> (VfsResponse, Vec<u8>) {
    if !*authed {
        match req {
            VfsRequest::Hello { auth_token } => {
                if !expected_token.is_empty() && auth_token != expected_token {
                    return (
                        VfsResponse::Error {
                            errno: libc::EACCES,
                            message: "invalid auth token".to_string(),
                        },
                        Vec::new(),
                    );
                }
                *authed = true;
                let guard = engine.lock().unwrap();
                let st = guard.statfs();
                return (
                    VfsResponse::OkHello {
                        volume_name: st.volume_name,
                        delta_id: guard.delta_id().to_string(),
                        generation: guard.generation(),
                    },
                    Vec::new(),
                );
            }
            _ if !expected_token.is_empty() => {
                return (
                    VfsResponse::Error {
                        errno: libc::EACCES,
                        message: "must authenticate with Hello first".to_string(),
                    },
                    Vec::new(),
                );
            }
            _ => {
                *authed = true;
            }
        }
    }

    let mut guard = engine.lock().unwrap();
    if std::env::var_os("VEPO_FSKIT_DEBUG").is_some() {
        eprintln!("[fskit-rpc] {req:?}");
    }
    match req {
        VfsRequest::Hello { .. } => {
            let st = guard.statfs();
            (
                VfsResponse::OkHello {
                    volume_name: st.volume_name,
                    delta_id: guard.delta_id().to_string(),
                    generation: guard.generation(),
                },
                Vec::new(),
            )
        }
        VfsRequest::Ping => (
            VfsResponse::OkPong {
                generation: guard.generation(),
            },
            Vec::new(),
        ),
        VfsRequest::StatFs => (VfsResponse::OkStatFs(guard.statfs()), Vec::new()),
        VfsRequest::GetAttr { ino } => match guard.getattr(ino) {
            Ok(a) => (VfsResponse::OkAttr(a), Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::Lookup { parent_ino, name } => match guard.lookup(parent_ino, &name) {
            Ok(a) => (VfsResponse::OkAttr(a), Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::ReadDir {
            dir_ino,
            cookie,
            max_entries,
        } => match guard.readdir(dir_ino, cookie, max_entries) {
            Ok((entries, eof)) => (VfsResponse::OkDirEntries { entries, eof }, Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::Read { ino, offset, len } => match guard.read(ino, offset, len) {
            Ok(bytes) => {
                let n = bytes.len();
                (VfsResponse::OkBytes { len: n }, bytes)
            }
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::Write { ino, offset } => match guard.write(ino, offset, payload) {
            Ok(written) => (VfsResponse::OkWritten { written }, Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::CreateFile {
            parent_ino,
            name,
            mode,
        } => match guard.create_file(parent_ino, &name, mode) {
            Ok(a) => (VfsResponse::OkAttr(a), Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::Mkdir {
            parent_ino,
            name,
            mode,
        } => match guard.mkdir(parent_ino, &name, mode) {
            Ok(a) => (VfsResponse::OkAttr(a), Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::Symlink {
            parent_ino,
            name,
            target,
        } => match guard.symlink(parent_ino, &name, &target) {
            Ok(a) => (VfsResponse::OkAttr(a), Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::ReadLink { ino } => match guard.readlink(ino) {
            Ok(target) => (VfsResponse::OkReadLink { target }, Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::Remove { parent_ino, name } => match guard.remove(parent_ino, &name) {
            Ok(()) => (VfsResponse::OkEmpty, Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::Rename {
            old_parent_ino,
            old_name,
            new_parent_ino,
            new_name,
        } => match guard.rename(old_parent_ino, &old_name, new_parent_ino, &new_name) {
            Ok(()) => (VfsResponse::OkEmpty, Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::SetAttr { ino, req } => match guard.setattr(ino, &req) {
            Ok(a) => (VfsResponse::OkAttr(a), Vec::new()),
            Err(e) => (map_err(e), Vec::new()),
        },
        VfsRequest::SwitchDelta {
            target,
            discard_upper,
        } => {
            if guard.pinned() {
                return (map_err(VfsError::PermissionDenied), Vec::new());
            }
            let repo_root = guard.repo_root().to_path_buf();
            match VepoStore::open(&repo_root) {
                Ok(store) => match store.resolve(&target) {
                    Ok(delta) => {
                        let delta_id = delta.id.as_str().to_string();
                        let view = VirtualView::for_delta(&repo_root, &delta, store.cas());
                        match guard.switch_delta(&delta_id, &view, None, discard_upper) {
                            Ok(rep) => (VfsResponse::OkSwitchDelta(rep), Vec::new()),
                            Err(e) => (map_err(e), Vec::new()),
                        }
                    }
                    Err(e) => (
                        VfsResponse::Error {
                            errno: libc::ENOENT,
                            message: e.to_string(),
                        },
                        Vec::new(),
                    ),
                },
                Err(e) => (
                    VfsResponse::Error {
                        errno: libc::ENOENT,
                        message: e.to_string(),
                    },
                    Vec::new(),
                ),
            }
        }
    }
}

/// Multi-connection Unix domain socket server exposing a `VfsEngine` to the macOS FSKit `.appex`.
#[cfg(unix)]
pub struct VfsSocketServer {
    socket_path: PathBuf,
    engine: Arc<Mutex<VfsEngine>>,
    stop: Arc<AtomicBool>,
    accept_thread: Option<JoinHandle<()>>,
}

#[cfg(unix)]
impl VfsSocketServer {
    pub fn start(
        socket_path: impl AsRef<Path>,
        engine: VfsEngine,
        auth_token: String,
    ) -> io::Result<Self> {
        let socket_path = socket_path.as_ref().to_path_buf();
        if let Some(parent) = socket_path.parent() {
            std::fs::create_dir_all(parent)?;
        }
        let _ = std::fs::remove_file(&socket_path);
        let listener = UnixListener::bind(&socket_path)?;
        listener.set_nonblocking(true)?;

        let engine = Arc::new(Mutex::new(engine));
        let stop = Arc::new(AtomicBool::new(false));

        let engine_bg = Arc::clone(&engine);
        let stop_bg = Arc::clone(&stop);
        let accept_thread = thread::Builder::new()
            .name("vepo-vfs-accept".to_string())
            .spawn(move || {
                while !stop_bg.load(Ordering::Relaxed) {
                    match listener.accept() {
                        Ok((mut stream, _)) => {
                            let _ = stream.set_nonblocking(false);
                            let eng = Arc::clone(&engine_bg);
                            let tok = auth_token.clone();
                            let stop_conn = Arc::clone(&stop_bg);
                            let _ = thread::Builder::new()
                                .name("vepo-vfs-conn".to_string())
                                .spawn(move || {
                                    let mut authed = tok.is_empty();
                                    while !stop_conn.load(Ordering::Relaxed) {
                                        let (header_bytes, payload) = match read_frame(&mut stream)
                                        {
                                            Ok(f) => f,
                                            Err(_) => break,
                                        };
                                        let req: VfsRequest =
                                            match serde_json::from_slice(&header_bytes) {
                                                Ok(r) => r,
                                                Err(e) => {
                                                    let resp = VfsResponse::Error {
                                                        errno: libc::EINVAL,
                                                        message: format!("invalid JSON: {e}"),
                                                    };
                                                    if let Ok(jb) = serde_json::to_vec(&resp) {
                                                        let _ = write_frame(&mut stream, &jb, &[]);
                                                    }
                                                    continue;
                                                }
                                            };
                                        let (resp, out_payload) = dispatch_request(
                                            &eng,
                                            &tok,
                                            &mut authed,
                                            req,
                                            &payload,
                                        );
                                        if let Ok(jb) = serde_json::to_vec(&resp) {
                                            if write_frame(&mut stream, &jb, &out_payload).is_err()
                                            {
                                                break;
                                            }
                                        }
                                    }
                                });
                        }
                        Err(ref e) if e.kind() == io::ErrorKind::WouldBlock => {
                            thread::sleep(Duration::from_millis(5));
                        }
                        Err(_) => break,
                    }
                }
            })?;

        Ok(Self {
            socket_path,
            engine,
            stop,
            accept_thread: Some(accept_thread),
        })
    }

    pub fn socket_path(&self) -> &Path {
        &self.socket_path
    }

    #[cfg(target_os = "macos")]
    pub(crate) fn changed_paths(&self) -> Result<Vec<String>, crate::ProjectError> {
        VfsEngine::observe(&self.engine, VfsEngine::changed_paths)
    }

    pub(crate) fn try_capture_writes(
        &self,
    ) -> Result<(RawWriteSet, std::collections::BTreeSet<String>), crate::ProjectError> {
        VfsEngine::observe(&self.engine, VfsEngine::snapshot)
    }

    pub fn capture_writes(&self) -> RawWriteSet {
        self.engine.lock().unwrap().capture_writes()
    }

    pub fn stop(mut self) {
        self.stop_inner();
    }

    fn stop_inner(&mut self) {
        self.stop.store(true, Ordering::Relaxed);
        if let Some(handle) = self.accept_thread.take() {
            let _ = handle.join();
        }
        let _ = std::fs::remove_file(&self.socket_path);
    }
}

#[cfg(unix)]
impl Drop for VfsSocketServer {
    fn drop(&mut self) {
        self.stop_inner();
    }
}

/// Synchronous Unix-socket client for testing and CLI control commands (`vepo fskit switch`).
#[cfg(unix)]
pub struct VfsSocketClient {
    stream: UnixStream,
}

#[cfg(unix)]
impl VfsSocketClient {
    pub fn connect(socket_path: impl AsRef<Path>, auth_token: &str) -> io::Result<Self> {
        let stream = UnixStream::connect(socket_path)?;
        let mut client = Self { stream };
        let (resp, _) = client.call(
            &VfsRequest::Hello {
                auth_token: auth_token.to_string(),
            },
            &[],
        )?;
        match resp {
            VfsResponse::OkHello { .. } => Ok(client),
            VfsResponse::Error { message, .. } => {
                Err(io::Error::new(io::ErrorKind::PermissionDenied, message))
            }
            other => Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("unexpected hello response: {other:?}"),
            )),
        }
    }

    pub fn call(&mut self, req: &VfsRequest, payload: &[u8]) -> io::Result<(VfsResponse, Vec<u8>)> {
        let header =
            serde_json::to_vec(req).map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
        write_frame(&mut self.stream, &header, payload)?;
        let (resp_header, resp_payload) = read_frame(&mut self.stream)?;
        let resp: VfsResponse = serde_json::from_slice(&resp_header)
            .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
        Ok((resp, resp_payload))
    }
}

#[cfg(all(test, unix))]
mod tests {
    use super::*;
    use crate::vfs_engine::ROOT_INO;
    use vepo_core::CasStore;

    #[test]
    fn socket_roundtrip_auth_read_write_and_capture() {
        let dir = tempfile::tempdir().unwrap();
        std::fs::create_dir_all(dir.path().join("src")).unwrap();
        std::fs::write(dir.path().join("src/app.ts"), "export const x = 1;\n").unwrap();
        let cas = CasStore::open(dir.path().join(".vepo/objects")).unwrap();
        let view = VirtualView::new(dir.path(), &[], &cas);
        let engine =
            VfsEngine::new(dir.path(), "vepo-sock", "d0", &view, None, false, vec![]).unwrap();

        let sock_path = dir.path().join("test.sock");
        let server = VfsSocketServer::start(&sock_path, engine, "secret-tok".to_string()).unwrap();

        // Wrong token rejected
        assert!(VfsSocketClient::connect(&sock_path, "wrong").is_err());

        // Valid token succeeds
        let mut client = VfsSocketClient::connect(&sock_path, "secret-tok").unwrap();
        let (resp, _) = client
            .call(
                &VfsRequest::Lookup {
                    parent_ino: ROOT_INO,
                    name: "src".to_string(),
                },
                &[],
            )
            .unwrap();
        let src_ino = match resp {
            VfsResponse::OkAttr(a) => a.ino,
            other => panic!("unexpected: {other:?}"),
        };

        let (resp, _) = client
            .call(
                &VfsRequest::CreateFile {
                    parent_ino: src_ino,
                    name: "new.ts".to_string(),
                    mode: 0o644,
                },
                &[],
            )
            .unwrap();
        let new_ino = match resp {
            VfsResponse::OkAttr(a) => a.ino,
            other => panic!("unexpected: {other:?}"),
        };

        let (resp, _) = client
            .call(
                &VfsRequest::Write {
                    ino: new_ino,
                    offset: 0,
                },
                b"export const y = 2;\n",
            )
            .unwrap();
        assert!(matches!(resp, VfsResponse::OkWritten { written: 20 }));

        let (resp, bytes) = client
            .call(
                &VfsRequest::Read {
                    ino: new_ino,
                    offset: 0,
                    len: 64,
                },
                &[],
            )
            .unwrap();
        assert!(matches!(resp, VfsResponse::OkBytes { len: 20 }));
        assert_eq!(bytes, b"export const y = 2;\n");

        let captured = server.capture_writes();
        assert_eq!(captured.writes.len(), 1);
        assert_eq!(captured.writes[0].path, "src/new.ts");
        assert_eq!(
            captured.writes[0].content.as_deref(),
            Some(b"export const y = 2;\n".as_slice())
        );

        server.stop();
        assert!(!sock_path.exists());
    }
}
