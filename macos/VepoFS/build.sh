#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SDK_VER="$(xcrun --show-sdk-version 2>/dev/null || echo "0.0")"

python3 - "$SDK_VER" <<'PY'
import sys
ver = sys.argv[1].strip().split(".")
major = int(ver[0]) if len(ver) > 0 and ver[0].isdigit() else 0
minor = int(ver[1]) if len(ver) > 1 and ver[1].isdigit() else 0
if major < 15 or (major == 15 and minor < 4):
    print(f"ERROR: Active macOS SDK is {sys.argv[1]}, but FSKit requires macOS 15.4+ SDK (Xcode 16.3+).", file=sys.stderr)
    print("Install Xcode 16.3 or 16.4 (e.g. via Xcodes.app) and run: sudo xcode-select -s /Applications/Xcode-16.4.0.app", file=sys.stderr)
    sys.exit(1)
PY

echo "Building VepoFS with macOS SDK ${SDK_VER}..."
cd "$SCRIPT_DIR"

if command -v xcodegen >/dev/null 2>&1; then
    xcodegen generate --spec project.yml
    xcodebuild \
        -project VepoFS.xcodeproj \
        -scheme VepoFSApp \
        -configuration Release \
        -derivedDataPath build \
        ${DEVELOPMENT_TEAM:+DEVELOPMENT_TEAM="$DEVELOPMENT_TEAM"} \
        build
    APP_PATH="$SCRIPT_DIR/build/Build/Products/Release/VepoFS.app"
else
    echo "xcodegen not found — install with 'brew install xcodegen' or open project.yml in Xcode."
    exit 1
fi

INSTALL_DIR="${VEPO_FSKIT_INSTALL_DIR:-$HOME/Applications}"
mkdir -p "$INSTALL_DIR"
rm -rf "$INSTALL_DIR/VepoFS.app"
cp -R "$APP_PATH" "$INSTALL_DIR/VepoFS.app"
/System/Library/Frameworks/CoreServices.framework/Versions/Current/Frameworks/LaunchServices.framework/Versions/Current/Support/lsregister -f -R "$INSTALL_DIR/VepoFS.app" || true
if [ -d "$INSTALL_DIR/VepoFS.app/Contents/Extensions/VepoFSExtension.appex" ]; then
    pluginkit -a "$INSTALL_DIR/VepoFS.app/Contents/Extensions/VepoFSExtension.appex" || true
elif [ -d "$INSTALL_DIR/VepoFS.app/Contents/PlugIns/VepoFSExtension.appex" ]; then
    pluginkit -a "$INSTALL_DIR/VepoFS.app/Contents/PlugIns/VepoFSExtension.appex" || true
fi

echo ""
echo "Installed: $INSTALL_DIR/VepoFS.app"
echo "Next:"
echo "  1. Enable VepoFS in System Settings > General > Login Items & Extensions > File System Extensions"
echo "  2. Verify with: vepo fskit status"
