import FSKit
import Foundation

@available(macOS 15.4, *)
@main
struct VepoFSExtension: UnaryFileSystemExtension {
    var fileSystem: FSUnaryFileSystem & FSUnaryFileSystemOperations {
        VepoFileSystem()
    }
}

@available(macOS 15.4, *)
final class VepoFileSystem: FSUnaryFileSystem, FSUnaryFileSystemOperations {
    func probeResource(
        resource: FSResource,
        replyHandler: @escaping (FSProbeResult?, Error?) -> Void
    ) {
        guard let blockDev = resource as? FSBlockDeviceResource else {
            replyHandler(.notRecognized, nil)
            return
        }
        var buf = Data(count: VepoSuperblock.imageSize)
        do {
            let n = try buf.withUnsafeMutableBytes { rawBuf in
                try blockDev.read(into: rawBuf, startingAt: 0, length: VepoSuperblock.imageSize)
            }
            guard n >= 16 else {
                replyHandler(.notRecognized, nil)
                return
            }
            let sb = try VepoSuperblock.decode(from: buf)
            let containerID = FSContainerIdentifier(uuid: UUID())
            replyHandler(.usable(name: sb.volume_name, containerID: containerID), nil)
        } catch {
            replyHandler(.notRecognized, nil)
        }
    }

    func loadResource(
        resource: FSResource,
        options: FSTaskOptions,
        replyHandler: @escaping (FSVolume?, Error?) -> Void
    ) {
        guard let blockDev = resource as? FSBlockDeviceResource else {
            replyHandler(nil, POSIXError(.EINVAL))
            return
        }
        var buf = Data(count: VepoSuperblock.imageSize)
        do {
            _ = try buf.withUnsafeMutableBytes { rawBuf in
                try blockDev.read(into: rawBuf, startingAt: 0, length: VepoSuperblock.imageSize)
            }
            let sb = try VepoSuperblock.decode(from: buf)
            let client = try VepoSocketClient(socketPath: sb.socket_path, authToken: sb.auth_token)
            let volume = VepoVolume(superblock: sb, client: client)
            containerStatus = .ready
            replyHandler(volume, nil)
        } catch {
            replyHandler(nil, error)
        }
    }

    func unloadResource(
        resource: FSResource,
        options: FSTaskOptions,
        replyHandler: @escaping (Error?) -> Void
    ) {
        containerStatus = .notReady(status: POSIXError(.ENXIO))
        replyHandler(nil)
    }
}
