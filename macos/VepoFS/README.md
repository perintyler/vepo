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

## Source and lifetime

Explicit runs and opt-in lazy Slots use the same pinned Git commit, Delta and private
writes. Host edits and host dependencies are unavailable inside this view. Use the
default execution backend for projects requiring setup or dependency mounts.
`vepo fskit ls` lists live mounts. To use a different Delta, finish the run or save
and close the Slot, then open its replacement. The `vepo fskit switch` request
remains available for legacy unpinned servers. Execution mounts reject it before
looking up the requested Delta.
