#!/usr/bin/env bash
# kali-looks: builds the macOS Tahoe look's own KWin and Plasma plugins into
# ~/.local/share/kali-looks/qt-plugins (no password needed). mac-details.py points this
# look's KWin and Plasma there, ahead of /usr.
#
#   user-plugins.sh corners   round window corners for X11 (the Tahoe installer only builds
#                             the effect for Wayland, so windows kept square bottom corners)
#   user-plugins.sh menus     the menu bar and the Dock from the patched source, to update
#                             them without running the whole installer again
#   user-plugins.sh           both
set -euo pipefail
DATA=$HOME/.local/share/kali-looks
SRC=$DATA/src/macos-tahoe
OUT=$DATA/qt-plugins
WORK=${XDG_CACHE_HOME:-$HOME/.cache}/kali-looks/build
jobs=$(( $(nproc) > 8 ? 8 : $(nproc) ))
mkdir -p "$WORK" "$OUT"

corners() {
  local py=$SRC/src/scripts/steps/rounded_corners.py version sha tgz dir=$WORK/corners
  version=$(sed -n 's/^UPSTREAM_VERSION = "\(.*\)"/\1/p' "$py")
  sha=$(sed -n 's/^UPSTREAM_SHA256 = "\(.*\)"/\1/p' "$py")
  tgz=$WORK/rounded-corners-$version.tar.gz
  if ! echo "$sha  $tgz" | sha256sum -c --quiet 2>/dev/null; then
    curl -fsSL -o "$tgz" "https://github.com/matinlotfali/KDE-Rounded-Corners/archive/refs/tags/v$version.tar.gz"
    echo "$sha  $tgz" | sha256sum -c --quiet
  fi
  rm -rf "$dir"; mkdir -p "$dir/src"
  tar xzf "$tgz" -C "$dir/src" --strip-components 1
  # the Tahoe Shell's own changes to it (desktop left alone, glass follows the corners)
  python3 - "$SRC/src/scripts" "$dir/src" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from rounded_corners_compat import apply
apply(Path(sys.argv[2]))
PY
  cmake -S "$dir/src" -B "$dir/build" -DKWIN_X11=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr >"$dir/log" 2>&1
  nice cmake --build "$dir/build" -j"$jobs" >>"$dir/log" 2>&1
  install -Dm755 "$dir/build/bin/kwin-x11/effects/plugins/kwin4_effect_shapecorners.so" \
    "$OUT/kwin-x11/effects/plugins/kwin4_effect_shapecorners.so"
  echo "round corners for X11: built"
}

menus() {
  local p=$SRC/src/offline/plasmoids id
  for id in globalmenu taskmanager; do
    cmake -S "$p/org.kde.mac.tahoe.liquid.$id" -B "$WORK/$id" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr >"$WORK/$id.log" 2>&1
    nice cmake --build "$WORK/$id" -j"$jobs" >>"$WORK/$id.log" 2>&1
    install -Dm755 "$WORK/$id/bin/plasma/applets/org.kde.mac.tahoe.liquid.$id.so" \
      "$OUT/plasma/applets/org.kde.mac.tahoe.liquid.$id.so"
  done
  echo "menu bar and Dock: built"
}

case ${1:-all} in
  corners) corners ;;
  menus) menus ;;
  all) corners; menus ;;
  *) sed -n '2,12p' "$0"; exit 2 ;;
esac
