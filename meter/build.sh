#!/bin/zsh
set -eu
cd "${0:A:h}/.."
app="三家额度.app"
mkdir -p "$app/Contents/MacOS" var runs
cat > "$app/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>CastMeter</string>
<key>CFBundleName</key><string>三家额度</string>
<key>CFBundleIdentifier</key><string>local.agentcast.quotameter</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.5</string>
<key>CFBundleVersion</key><string>6</string>
<key>LSUIElement</key><true/>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
EOF
swiftc -module-cache-path "$PWD/var/swift-cache" meter/main.swift meter/Handoff.swift -o "$app/Contents/MacOS/CastMeter"
codesign --force --sign - "$app"
