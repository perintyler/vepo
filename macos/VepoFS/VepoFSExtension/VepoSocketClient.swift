import Darwin
import Foundation

public struct VfsAttrWire: Codable, Sendable {
    public let ino: UInt64
    public let parent_ino: UInt64
    public let kind: String
    public let size: UInt64
    public let mode: UInt32
    public let nlink: UInt32
    public let uid: UInt32
    public let gid: UInt32
    public let atime_sec: Int64
    public let atime_nsec: UInt32
    public let mtime_sec: Int64
    public let mtime_nsec: UInt32
    public let ctime_sec: Int64
    public let ctime_nsec: UInt32
}

public struct VfsDirEntryWire: Codable, Sendable {
    public let name: String
    public let ino: UInt64
    public let kind: String
    public let next_cookie: UInt64
}

public struct VfsStatFsWire: Codable, Sendable {
    public let volume_name: String
    public let block_size: UInt32
    public let total_blocks: UInt64
    public let free_blocks: UInt64
    public let avail_blocks: UInt64
    public let total_files: UInt64
    public let free_files: UInt64
    public let generation: UInt64
}

public struct VfsResponseWire: Codable, Sendable {
    public let status: String
    public let errno: Int32?
    public let message: String?
    public let ino: UInt64?
    public let parent_ino: UInt64?
    public let kind: String?
    public let size: UInt64?
    public let mode: UInt32?
    public let nlink: UInt32?
    public let uid: UInt32?
    public let gid: UInt32?
    public let atime_sec: Int64?
    public let atime_nsec: UInt32?
    public let mtime_sec: Int64?
    public let mtime_nsec: UInt32?
    public let ctime_sec: Int64?
    public let ctime_nsec: UInt32?
    public let entries: [VfsDirEntryWire]?
    public let eof: Bool?
    public let len: Int?
    public let written: UInt64?
    public let target: String?
    public let volume_name: String?
    public let block_size: UInt32?
    public let total_blocks: UInt64?
    public let free_blocks: UInt64?
    public let avail_blocks: UInt64?
    public let total_files: UInt64?
    public let free_files: UInt64?
    public let generation: UInt64?
    public let delta_id: String?
}

/// Thread-safe POSIX AF_UNIX client matching `crates/vepo-project/src/vfs_server.rs`.
/// Frame format: `[u32 header_len][JSON header][u32 payload_len][raw binary payload]`.
public final class VepoSocketClient: @unchecked Sendable {
    private let fd: Int32
    private let lock = NSLock()
    private let decoder = JSONDecoder()

    public init(superblock: VepoSuperblock) throws {
        let sock = socket(AF_UNIX, SOCK_STREAM, 0)
        guard sock >= 0 else {
            throw POSIXError(POSIXErrorCode(rawValue: errno) ?? .EIO)
        }
        // Retirement disconnects the client. A subsequent write must fail as
        // an ordinary operation, without taking down the extension process.
        var enabled: Int32 = 1
        guard setsockopt(sock, SOL_SOCKET, SO_NOSIGPIPE, &enabled,
                         socklen_t(MemoryLayout.size(ofValue: enabled))) == 0 else {
            let err = errno
            close(sock)
            throw POSIXError(POSIXErrorCode(rawValue: err) ?? .EIO)
        }
        var addr = sockaddr_un()
        addr.sun_family = sa_family_t(AF_UNIX)
        let pathBytes = Array(superblock.socket_path.utf8CString)
        let maxLen = MemoryLayout.size(ofValue: addr.sun_path)
        guard pathBytes.count <= maxLen else {
            close(sock)
            throw POSIXError(.ENAMETOOLONG)
        }
        withUnsafeMutableBytes(of: &addr.sun_path) { rawBuf in
            for (idx, byte) in pathBytes.enumerated() {
                rawBuf[idx] = UInt8(bitPattern: byte)
            }
        }
        let addrLen = socklen_t(MemoryLayout<sockaddr_un>.size)
        let rc = withUnsafePointer(to: &addr) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                Darwin.connect(sock, $0, addrLen)
            }
        }
        guard rc == 0 else {
            let err = errno
            close(sock)
            throw POSIXError(POSIXErrorCode(rawValue: err) ?? .ECONNREFUSED)
        }
        self.fd = sock

        // After initialization deinit owns the descriptor, including on a throw.
        let (resp, _) = try call(jsonObject: ["op": "hello", "auth_token": superblock.auth_token])
        guard resp.status == "ok_hello" else { throw POSIXError(.EACCES) }
        guard resp.delta_id == superblock.delta_id, resp.volume_name == superblock.volume_name else {
            throw POSIXError(.ESTALE)
        }
    }

    deinit {
        close(fd)
    }

    public func call(
        jsonObject: [String: Any],
        payload: Data = Data()
    ) throws -> (VfsResponseWire, Data) {
        let headerData = try JSONSerialization.data(withJSONObject: jsonObject)
        guard headerData.count <= 4 * 1024 * 1024, payload.count <= 64 * 1024 * 1024 else {
            throw POSIXError(.EIO)
        }
        lock.lock()
        var complete = false
        defer {
            // Never interpret the rest of a broken frame as the next response.
            if !complete { _ = shutdown(fd, SHUT_RDWR) }
            lock.unlock()
        }

        try writeUInt32LE(UInt32(headerData.count))
        try writeAll(headerData)
        try writeUInt32LE(UInt32(payload.count))
        if !payload.isEmpty {
            try writeAll(payload)
        }

        let respHeaderLen = Int(try readUInt32LE())
        guard respHeaderLen <= 4 * 1024 * 1024 else { throw POSIXError(.EIO) }
        let respHeader = try readExact(respHeaderLen)
        let respPayloadLen = Int(try readUInt32LE())
        guard respPayloadLen <= 64 * 1024 * 1024 else { throw POSIXError(.EIO) }
        let respPayload = respPayloadLen > 0 ? try readExact(respPayloadLen) : Data()

        let decoded = try decoder.decode(VfsResponseWire.self, from: respHeader)
        complete = true
        if decoded.status == "error" {
            let code = POSIXErrorCode(rawValue: decoded.errno ?? EIO) ?? .EIO
            throw POSIXError(code)
        }
        return (decoded, respPayload)
    }

    private func writeUInt32LE(_ value: UInt32) throws {
        var le = value.littleEndian
        let data = Data(bytes: &le, count: 4)
        try writeAll(data)
    }

    private func readUInt32LE() throws -> UInt32 {
        let data = try readExact(4)
        return data.withUnsafeBytes { $0.loadUnaligned(as: UInt32.self).littleEndian }
    }

    private func writeAll(_ data: Data) throws {
        try data.withUnsafeBytes { rawBuf in
            guard let base = rawBuf.baseAddress else { return }
            var written = 0
            while written < data.count {
                let n = Darwin.write(fd, base.advanced(by: written), data.count - written)
                if n == 0 { throw POSIXError(.EIO) }
                if n < 0 {
                    throw POSIXError(POSIXErrorCode(rawValue: errno) ?? .EIO)
                }
                written += n
            }
        }
    }

    private func readExact(_ count: Int) throws -> Data {
        var buf = Data(count: count)
        try buf.withUnsafeMutableBytes { rawBuf in
            guard let base = rawBuf.baseAddress else { return }
            var total = 0
            while total < count {
                let n = Darwin.read(fd, base.advanced(by: total), count - total)
                if n == 0 { throw POSIXError(.EIO) }
                if n < 0 {
                    throw POSIXError(POSIXErrorCode(rawValue: errno) ?? .EIO)
                }
                total += n
            }
        }
        return buf
    }
}
