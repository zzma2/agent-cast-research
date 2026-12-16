#!/bin/zsh
set -eu
cd "${0:A:h}/.."
app="Cast Meter.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources/en.lproj" var runs
plutil -lint meter/en.lproj/Localizable.strings
cp meter/en.lproj/Localizable.strings "$app/Contents/Resources/en.lproj/"
cat > "$app/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>CastMeter</string>
<key>CFBundleName</key><string>Cast Meter</string>
<key>CFBundleDisplayName</key><string>Cast Meter</string>
<key>CFBundleDevelopmentRegion</key><string>en</string>
<key>CFBundleLocalizations</key><array><string>en</string><string>zh-Hans</string><string>zh-Hant</string></array>
<key>CFBundleIdentifier</key><string>local.agentcast.quotameter</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>2.0</string>
<key>CFBundleVersion</key><string>11</string>
<key>LSUIElement</key><true/>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
EOF
swiftc -module-cache-path "$PWD/var/swift-cache" meter/main.swift meter/Activity.swift meter/Handoff.swift meter/Locale.swift -o "$app/Contents/MacOS/CastMeter"
codesign --force --sign - "$app"
