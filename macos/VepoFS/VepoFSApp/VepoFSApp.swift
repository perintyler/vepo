import SwiftUI

@main
struct VepoFSApp: App {
    var body: some Scene {
        WindowGroup {
            VStack(alignment: .leading, spacing: 12) {
                Text("VepoFS (macOS 15.4+ FSKit)")
                    .font(.headline)
                Text("This host app registers the com.vepo.fs.extension FSKit module for `vepo --backend mac-fskit`.")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                Text("Enable VepoFS in System Settings > General > Login Items & Extensions > File System Extensions.")
                    .font(.footnote)
            }
            .padding(20)
            .frame(minWidth: 420, minHeight: 140)
        }
    }
}
