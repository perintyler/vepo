import FSKit
import Foundation

@available(macOS 15.4, *)
public final class VepoItem: FSItem, @unchecked Sendable {
    public let ino: UInt64

    public init(ino: UInt64) {
        self.ino = ino
        super.init()
    }

    public static func toFSAttributes(from resp: VfsResponseWire) -> FSItem.Attributes {
        let attrs = FSItem.Attributes()
        if let ino = resp.ino {
            attrs.fileID = FSItem.Identifier(rawValue: ino) ?? .invalid
        }
        if let parent = resp.parent_ino {
            attrs.parentID = FSItem.Identifier(rawValue: parent) ?? .parentOfRoot
        }
        if let kind = resp.kind {
            switch kind {
            case "directory":
                attrs.type = .directory
            case "symlink":
                attrs.type = .symlink
            default:
                attrs.type = .file
            }
        }
        if let size = resp.size {
            attrs.size = size
            attrs.allocSize = ((size + 4095) / 4096) * 4096
        }
        if let mode = resp.mode {
            attrs.mode = mode
        }
        if let nlink = resp.nlink {
            attrs.linkCount = nlink
        }
        if let uid = resp.uid {
            attrs.uid = uid
        }
        if let gid = resp.gid {
            attrs.gid = gid
        }
        if let sec = resp.atime_sec {
            attrs.accessTime = timespec(tv_sec: Int(sec), tv_nsec: Int(resp.atime_nsec ?? 0))
        }
        if let sec = resp.mtime_sec {
            attrs.modifyTime = timespec(tv_sec: Int(sec), tv_nsec: Int(resp.mtime_nsec ?? 0))
        }
        if let sec = resp.ctime_sec {
            attrs.changeTime = timespec(tv_sec: Int(sec), tv_nsec: Int(resp.ctime_nsec ?? 0))
        }
        return attrs
    }
}
