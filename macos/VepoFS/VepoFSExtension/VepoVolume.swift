import FSKit
import Foundation

@available(macOS 15.4, *)
public final class VepoVolume: FSVolume, FSVolume.Operations, FSVolume.PathConfOperations, FSVolume.ReadWriteOperations {
    private let client: VepoSocketClient
    private let superblock: VepoSuperblock
    private let rootItem = VepoItem(ino: FSItem.Identifier.rootDirectory.rawValue)
    private let itemLock = NSLock()
    private var itemCache: [UInt64: VepoItem] = [:]
    private var dirVersion: UInt64 = 1

    public init(superblock: VepoSuperblock, client: VepoSocketClient) {
        self.superblock = superblock
        self.client = client
        let volID = FSVolume.Identifier(uuid: UUID())
        let volName = FSFileName(string: superblock.volume_name)
        super.init(volumeID: volID, volumeName: volName)
        self.itemCache[FSItem.Identifier.rootDirectory.rawValue] = self.rootItem
    }

    private func cachedItem(ino: UInt64) -> VepoItem {
        itemLock.lock()
        defer { itemLock.unlock() }
        if let existing = itemCache[ino] {
            return existing
        }
        let item = VepoItem(ino: ino)
        itemCache[ino] = item
        return item
    }

    private func bumpDirVersion() {
        itemLock.lock()
        dirVersion &+= 1
        itemLock.unlock()
    }

    private func currentDirVersion() -> UInt64 {
        itemLock.lock()
        defer { itemLock.unlock() }
        return dirVersion
    }

    // MARK: - FSVolume.PathConfOperations
    public var maximumLinkCount: Int { 1024 }
    public var maximumNameLength: Int { 255 }
    public var restrictsOwnershipChanges: Bool { false }
    public var truncatesLongNames: Bool { false }

    public var supportedVolumeCapabilities: FSVolume.SupportedCapabilities {
        let caps = FSVolume.SupportedCapabilities()
        caps.supportsSymbolicLinks = true
        caps.caseFormat = .sensitive
        caps.supportsPersistentObjectIDs = true
        caps.supportsFastStatFS = true
        return caps
    }

    public var volumeStatistics: FSStatFSResult {
        let res = FSStatFSResult(fileSystemTypeName: "vepo")
        if let (resp, _) = try? client.call(jsonObject: ["op": "stat_fs"]) {
            res.blockSize = Int(resp.block_size ?? 4096)
            res.ioSize = 65536
            res.totalBlocks = resp.total_blocks ?? 16 * 1024 * 1024
            res.freeBlocks = resp.free_blocks ?? 8 * 1024 * 1024
            res.availableBlocks = resp.avail_blocks ?? 8 * 1024 * 1024
            res.totalFiles = resp.total_files ?? 1_000_000
            res.freeFiles = resp.free_files ?? 999_000
        }
        return res
    }

    // MARK: - Lifecycle
    public func mount(options: FSTaskOptions) async throws {
        _ = try client.call(jsonObject: ["op": "ping"])
    }

    public func unmount() async {
        // Socket closes cleanly in VepoSocketClient.deinit when volume releases.
    }

    public func synchronize(flags: FSSyncFlags) async throws {}

    public func activate(options: FSTaskOptions) async throws -> FSItem {
        return rootItem
    }

    public func deactivate(options: FSDeactivateOptions) async throws {}

    public func reclaimItem(_ item: FSItem) async throws {
        if let vepoItem = item as? VepoItem, vepoItem.ino != FSItem.Identifier.rootDirectory.rawValue {
            evictItem(ino: vepoItem.ino)
        }
    }

    private func evictItem(ino: UInt64) {
        itemLock.lock()
        itemCache.removeValue(forKey: ino)
        itemLock.unlock()
    }

    // MARK: - Metadata & Lookup
    public func attributes(
        _ desiredAttributes: FSItem.GetAttributesRequest,
        of item: FSItem
    ) async throws -> FSItem.Attributes {
        guard let vepoItem = item as? VepoItem else { throw POSIXError(.ENOENT) }
        let (resp, _) = try client.call(jsonObject: [
            "op": "get_attr",
            "ino": vepoItem.ino,
        ])
        return VepoItem.toFSAttributes(from: resp)
    }

    public func setAttributes(
        _ newAttributes: FSItem.SetAttributesRequest,
        on item: FSItem
    ) async throws -> FSItem.Attributes {
        guard let vepoItem = item as? VepoItem else { throw POSIXError(.ENOENT) }
        var reqObj: [String: Any] = [:]
        if newAttributes.isValid(.size) {
            reqObj["size"] = newAttributes.size
        }
        if newAttributes.isValid(.mode) {
            reqObj["mode"] = newAttributes.mode
        }
        if newAttributes.isValid(.modifyTime) {
            reqObj["mtime_sec"] = Int64(newAttributes.modifyTime.tv_sec)
            reqObj["mtime_nsec"] = UInt32(max(0, newAttributes.modifyTime.tv_nsec))
        }
        let (resp, _) = try client.call(jsonObject: [
            "op": "set_attr",
            "ino": vepoItem.ino,
            "req": reqObj,
        ])
        return VepoItem.toFSAttributes(from: resp)
    }

    public func lookupItem(
        named name: FSFileName,
        inDirectory directory: FSItem
    ) async throws -> (FSItem, FSFileName) {
        guard let dir = directory as? VepoItem, let nameStr = name.string else {
            throw POSIXError(.EINVAL)
        }
        let (resp, _) = try client.call(jsonObject: [
            "op": "lookup",
            "parent_ino": dir.ino,
            "name": nameStr,
        ])
        guard let ino = resp.ino else { throw POSIXError(.ENOENT) }
        return (cachedItem(ino: ino), name)
    }

    public func enumerateDirectory(
        _ directory: FSItem,
        startingAt cookie: FSDirectoryCookie,
        verifier: FSDirectoryVerifier,
        attributes: FSItem.GetAttributesRequest?,
        packer: FSDirectoryEntryPacker
    ) async throws -> FSDirectoryVerifier {
        guard let dir = directory as? VepoItem else { throw POSIXError(.ENOTDIR) }
        let (resp, _) = try client.call(jsonObject: [
            "op": "read_dir",
            "dir_ino": dir.ino,
            "cookie": cookie.rawValue,
            "max_entries": 256,
        ])
        for entry in resp.entries ?? [] {
            let itemType: FSItem.ItemType = switch entry.kind {
            case "directory": .directory
            case "symlink": .symlink
            default: .file
            }
            let itemAttrs: FSItem.Attributes?
            if attributes != nil,
               let (attrResp, _) = try? client.call(jsonObject: ["op": "get_attr", "ino": entry.ino]) {
                itemAttrs = VepoItem.toFSAttributes(from: attrResp)
            } else {
                itemAttrs = nil
            }
            let packed = packer.packEntry(
                name: FSFileName(string: entry.name),
                itemType: itemType,
                itemID: FSItem.Identifier(rawValue: entry.ino) ?? .invalid,
                nextCookie: FSDirectoryCookie(rawValue: entry.next_cookie),
                attributes: itemAttrs
            )
            if !packed { break }
        }
        return FSDirectoryVerifier(rawValue: currentDirVersion())
    }

    // MARK: - Create / Remove / Rename / Symlinks
    public func createItem(
        named name: FSFileName,
        type: FSItem.ItemType,
        inDirectory directory: FSItem,
        attributes newAttributes: FSItem.SetAttributesRequest
    ) async throws -> (FSItem, FSFileName) {
        guard let dir = directory as? VepoItem, let nameStr = name.string else {
            throw POSIXError(.EINVAL)
        }
        let mode: UInt32 = newAttributes.isValid(.mode) ? newAttributes.mode : (type == .directory ? 0o755 : 0o644)
        let op = (type == .directory) ? "mkdir" : "create_file"
        let (resp, _) = try client.call(jsonObject: [
            "op": op,
            "parent_ino": dir.ino,
            "name": nameStr,
            "mode": mode,
        ])
        guard let ino = resp.ino else { throw POSIXError(.EIO) }
        bumpDirVersion()
        return (cachedItem(ino: ino), name)
    }

    public func createLink(
        to item: FSItem,
        named name: FSFileName,
        inDirectory directory: FSItem
    ) async throws -> FSFileName {
        throw POSIXError(.ENOTSUP)
    }

    public func createSymbolicLink(
        named name: FSFileName,
        inDirectory directory: FSItem,
        attributes newAttributes: FSItem.SetAttributesRequest,
        linkContents contents: FSFileName
    ) async throws -> (FSItem, FSFileName) {
        guard let dir = directory as? VepoItem,
              let nameStr = name.string,
              let targetStr = contents.string else {
            throw POSIXError(.EINVAL)
        }
        let (resp, _) = try client.call(jsonObject: [
            "op": "symlink",
            "parent_ino": dir.ino,
            "name": nameStr,
            "target": targetStr,
        ])
        guard let ino = resp.ino else { throw POSIXError(.EIO) }
        bumpDirVersion()
        return (cachedItem(ino: ino), name)
    }

    public func readSymbolicLink(_ item: FSItem) async throws -> FSFileName {
        guard let vepoItem = item as? VepoItem else { throw POSIXError(.ENOENT) }
        let (resp, _) = try client.call(jsonObject: [
            "op": "read_link",
            "ino": vepoItem.ino,
        ])
        guard let target = resp.target else { throw POSIXError(.EINVAL) }
        return FSFileName(string: target)
    }

    public func removeItem(
        _ item: FSItem,
        named name: FSFileName,
        fromDirectory directory: FSItem,
        replyHandler reply: @escaping ((any Error)?) -> Void
    ) {
        guard let dir = directory as? VepoItem, let nameStr = name.string else {
            reply(POSIXError(.EINVAL))
            return
        }
        do {
            _ = try client.call(jsonObject: [
                "op": "remove",
                "parent_ino": dir.ino,
                "name": nameStr,
            ])
            bumpDirVersion()
            reply(nil)
        } catch {
            reply(error)
        }
    }

    public func renameItem(
        _ item: FSItem,
        inDirectory sourceDirectory: FSItem,
        named sourceName: FSFileName,
        to destinationName: FSFileName,
        inDirectory destinationDirectory: FSItem,
        overItem: FSItem?,
        replyHandler reply: @escaping (FSFileName?, (any Error)?) -> Void
    ) {
        guard let srcDir = sourceDirectory as? VepoItem,
              let dstDir = destinationDirectory as? VepoItem,
              let oldName = sourceName.string,
              let newName = destinationName.string else {
            reply(nil, POSIXError(.EINVAL))
            return
        }
        do {
            _ = try client.call(jsonObject: [
                "op": "rename",
                "old_parent_ino": srcDir.ino,
                "old_name": oldName,
                "new_parent_ino": dstDir.ino,
                "new_name": newName,
            ])
            bumpDirVersion()
            reply(destinationName, nil)
        } catch {
            reply(nil, error)
        }
    }

    // MARK: - FSVolume.ReadWriteOperations
    public func read(
        from item: FSItem,
        at offset: off_t,
        length: Int,
        into buffer: FSMutableFileDataBuffer
    ) async throws -> Int {
        guard let vepoItem = item as? VepoItem else { throw POSIXError(.ENOENT) }
        let (_, payload) = try client.call(jsonObject: [
            "op": "read",
            "ino": vepoItem.ino,
            "offset": UInt64(max(0, offset)),
            "len": length,
        ])
        let copyLen = min(payload.count, buffer.length)
        buffer.withUnsafeMutableBytes { dst in
            payload.withUnsafeBytes { src in
                if let d = dst.baseAddress, let s = src.baseAddress, copyLen > 0 {
                    memcpy(d, s, copyLen)
                }
            }
        }
        return copyLen
    }

    public func write(
        contents: Data,
        to item: FSItem,
        at offset: off_t
    ) async throws -> Int {
        guard let vepoItem = item as? VepoItem else { throw POSIXError(.ENOENT) }
        let (resp, _) = try client.call(
            jsonObject: [
                "op": "write",
                "ino": vepoItem.ino,
                "offset": UInt64(max(0, offset)),
            ],
            payload: contents
        )
        return Int(resp.written ?? UInt64(contents.count))
    }
}
