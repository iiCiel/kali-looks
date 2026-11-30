#!/bin/bash
# Adds the `ctfmac` command to your shell and builds the image if it isn't there yet.
#   ./install.sh
set -e
D=$(cd "$(dirname "$0")" && pwd)
command -v docker >/dev/null || { echo "Install Docker first: sudo apt install docker.io && sudo usermod -aG docker \$USER (then log out and in)"; exit 1; }
mkdir -p "$HOME/ctf-loot"
LINE='ctfmac() { echo "ctfmac: open https://localhost:6901 (user kasm_user, password ctfctf). Ctrl+C here ends it and wipes everything except ~/ctf-loot."; docker run --rm -it --shm-size=1g -p 127.0.0.1:6901:6901 -e VNC_PW=ctfctf -e TZ="$(cat /etc/timezone 2>/dev/null || echo UTC)" -v "$HOME/ctf-loot:/home/kasm-user/loot" ctfmac; }'
for rc in "$HOME/.zshrc" "$HOME/.bashrc"; do
  [ -f "$rc" ] || continue
  if grep -q '^ctfmac() {' "$rc"; then
    grep -v '^ctfmac() {' "$rc" > "$rc.ctfmac-tmp" && cat "$rc.ctfmac-tmp" > "$rc" && rm -f "$rc.ctfmac-tmp"
  fi
  printf '%s\n' "$LINE" >> "$rc"
  echo "ctfmac command added to $rc"
done
if docker image inspect ctfmac:latest >/dev/null 2>&1; then
  echo "ctfmac image already built (rebuild any time with $D/build.sh)"
else
  "$D/build.sh"
fi
echo "Open a new terminal and run: ctfmac"
