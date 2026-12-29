# Shared by every script. Finds the project from the script's own place, so spaces and moves are fine.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLACE="$(dirname "$ROOT")"
APP_NAME="Vajra"
EXEC_NAME="Vajra"
APP="$PLACE/$APP_NAME.app"
BUNDLE="$ROOT/.build/bundle/$APP_NAME.app"
VERSION="$(cat "$ROOT/VERSION")"
ID="local.codemastery.app"
say()  { printf '%s\n' "$*"; }
fail() { printf 'Stopped: %s\n' "$*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || fail "$1 was not found. $2"; }
swift_tools() { xcode-select -p >/dev/null 2>&1 || fail "Apple's developer tools are missing. Install them with: xcode-select --install"; need swift "Install Xcode or the command line tools."; }
bundle_id() { /usr/bin/defaults read "$1/Contents/Info" CFBundleIdentifier 2>/dev/null || true; }
