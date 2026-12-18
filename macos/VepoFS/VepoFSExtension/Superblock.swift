import Foundation

/// Binary superblock header matching `crates/vepo-project/src/mac_fskit.rs` (`VEPOFS01`).
public struct VepoSuperblock: Codable, Sendable {
    public let socket_path: String
    public let volume_name: String
    public let repo_root: String
    public let delta_id: String
    public let auth_token: String

    public static let magic = Data("VEPOFS01".utf8)
    public static let version: UInt32 = 1
    public static let imageSize: Int = 64 * 1024

    public static func decode(from data: Data) throws -> VepoSuperblock {
        guard data.count >= 16 else {
            throw POSIXError(.EINVAL)
        }
        guard data.prefix(8) == magic else {
            throw POSIXError(.EINVAL)
        }
        let ver = data.subdata(in: 8..<12).withUnsafeBytes { $0.loadUnaligned(as: UInt32.self).littleEndian }
        guard ver == version else {
            throw POSIXError(.ENOTSUP)
        }
        let payloadLen = Int(
            data.subdata(in: 12..<16).withUnsafeBytes { $0.loadUnaligned(as: UInt32.self).littleEndian }
        )
        guard 16 + payloadLen <= data.count else {
            throw POSIXError(.EINVAL)
        }
        let jsonSlice = data.subdata(in: 16..<(16 + payloadLen))
        return try JSONDecoder().decode(VepoSuperblock.self, from: jsonSlice)
    }
}
