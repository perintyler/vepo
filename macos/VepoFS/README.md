# VepoFS (macOS 15.4+ FSKit Extension)

Native macOS 15.4+ user-space filesystem extension (`com.vepo.fs.extension`) bridging Apple's `FSKit` (`FSUnaryFileSystem`) to `vepo`'s Rust `VfsEngine` over a Unix domain socket.

## Prerequisites
- **macOS 15.4+** (verified on macOS 15.8.3)
- **Xcode 16.3+** (macOS 15.4+ SDK) — `xcrun --show-sdk-version` must report `>= 15.4`
- **Apple Development signing identity** (`security find-identity -v -p codesigning`)
- **XcodeGen** (`brew install xcodegen`)

## Build & Register
```bash
cd macos/VepoFS
DEVELOPMENT_TEAM=<YOUR_TEAM_ID> ./build.sh
```

Then enable **VepoFS** in:
> **System Settings → General → Login Items & Extensions → File System Extensions**

## Verify
```bash
vepo fskit status
vepo run --backend mac-fskit <delta> -- ls -la
```

## Live In-Place Delta Switching
```bash
vepo fskit ls
vepo fskit switch <mount_id> <other-delta>
```
