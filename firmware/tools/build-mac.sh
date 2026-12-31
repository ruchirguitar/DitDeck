#!/bin/bash
# DitDeck: compile only. Isolated cache, no writes to IDE packages or device.
set -eu
export LC_ALL=C
cd "$(dirname "$0")/../IW1RMM_CW_Encoder"
cli="${ARDUINO_CLI:-/Applications/Arduino IDE.app/Contents/Resources/app/lib/backend/resources/arduino-cli}"
base="$HOME/Library/Arduino15"
cache="$base/staging/packages"
work="${CW_BUILD_DIR:-$(mktemp -d /private/tmp/ditdeck.XXXXXXXX)}"
if [ -e "$work/IW1RMM_CW_Encoder" ] && { [ ! -f "$work/ready" ] || [ ! -f "$work/config.yaml" ] || [ -L "$work/IW1RMM_CW_Encoder" ]; }; then
 echo "Choose an empty build directory or reuse an isolated build cache" >&2
 exit 1
fi
echo "CW_BUILD_DIR=$work"
data="$work/data"
pkg="$data/packages/esp32"
sketch="$work/IW1RMM_CW_Encoder"
mkdir -p "$pkg/hardware/esp32" "$pkg/tools" "$sketch/include" "$work/downloads" "$work/user"
if [ ! -f "$work/ready" ]; then
 cp "$base"/*index.json "$data/"
 for name in builtin arduino; do ln -s "$base/packages/$name" "$data/packages/"; done
 for name in esp-x32 esp-rv32 mklittlefs mkspiffs; do ln -s "$base/packages/esp32/tools/$name" "$pkg/tools/"; done
 unzip -q "$cache/esp32-core-3.3.10.zip" -d "$work"
 mv "$work/esp32-core-3.3.10" "$pkg/hardware/esp32/3.3.10"
 unzip -q "$cache/esp32-libs-3.3.10.zip" -d "$work"
 mkdir -p "$pkg/tools/esp32-libs" "$pkg/tools/esptool_py/5.3.0"
 mv "$work/esp32-libs" "$pkg/tools/esp32-libs/3.3.10"
 tar -xzf "$cache/esptool-v5.3.0-macos-amd64.tar.gz" --strip-components=1 -C "$pkg/tools/esptool_py/5.3.0"
 unzip -q ../vendor/libraries.zip -d "$work"
 printf 'directories:\n  data: "%s"\n  downloads: "%s/downloads"\n  user: "%s/user"\nbuild_cache:\n  path: "%s/cache"\n' "$data" "$work" "$work" "$work" > "$work/config.yaml"
 touch "$work/ready"
fi
lib="$work/libraries"
rsync -a --delete --include='/include/' --include='*.ino' --include='*.cpp' --include='*.h' --exclude='*' ./ "$sketch/"
flags='-DCONFIG_BT_NIMBLE_MAX_CONNECTIONS=1 -DCONFIG_BT_NIMBLE_ROLE_CENTRAL_DISABLED -DCONFIG_BT_NIMBLE_ROLE_OBSERVER_DISABLED'
"$cli" compile --config-file "$work/config.yaml" --fqbn 'esp32:esp32:esp32:UploadSpeed=921600,CPUFreq=240,FlashFreq=40,FlashMode=dio,FlashSize=4M,PartitionScheme=huge_app,DebugLevel=none,PSRAM=disabled,LoopCore=1,EventsCore=1,EraseFlash=none,JTAGAdapter=default,ZigbeeMode=default' --library "$lib/lvgl" --library "$lib/NimBLE-Arduino" --library "$lib/TFT_eSPI" --library "$HOME/Documents/Arduino/libraries/XPT2046_Touchscreen" --library "$HOME/Documents/Arduino/libraries/DacESP32" --build-path "$work/build" --jobs 6 --build-property "compiler.c.extra_flags=$flags" --build-property "compiler.cpp.extra_flags=$flags" "$sketch"
cmp ../release/partitions.bin "$work/build/IW1RMM_CW_Encoder.ino.partitions.bin"
