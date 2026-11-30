#!/bin/bash
# Builds the ctfmac image from scratch: Kasm's Kali desktop + kali-looks macOS (Xfce)
# + Claude app + Claude Code. Takes about 10 minutes and ~13 GB of disk.
#   ./build.sh            build ctfmac:latest
# Needs: docker, internet. Doesn't need root.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
BASE=kasmweb/kali-rolling-desktop:1.18.0
B=ctfmac-build
say() { printf '\n==> %s\n' "$*"; }
docker rm -f "$B" >/dev/null 2>&1 || true

say "Starting a Kasm Kali desktop to set up"
docker pull -q "$BASE" >/dev/null
docker run -d --name "$B" --shm-size=1g -e VNC_PW=ctfctf "$BASE" >/dev/null
for i in $(seq 1 60); do docker exec "$B" pgrep -x xfce4-session >/dev/null 2>&1 && break; sleep 2; done
sleep 8
asroot() { docker exec -u root "$B" bash -c "$1"; }
asuser() { docker exec "$B" bash -c "$1"; }

say "sudo, git, curl, QTerminal (kasm-user gets passwordless sudo inside the box)"
asroot 'apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq sudo git curl qterminal >/dev/null
        echo "kasm-user ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/kasm-user && chmod 440 /etc/sudoers.d/kasm-user'

# Runs a command inside the live Xfce session (needs its D-Bus and display)
asroot 'cat > /tmp/inx.sh <<"EOF"
#!/bin/bash
eval "$(tr "\0" "\n" < /proc/$(pgrep -x xfce4-session)/environ | grep -E "^(DBUS_SESSION_BUS_ADDRESS|DISPLAY|XDG_[A-Z_]+)=" | sed "s/^/export /;s/=/=\"/;s/$/\"/")"
export HOME=/home/kasm-user USER=kasm-user
exec "$@"
EOF
chmod 755 /tmp/inx.sh'

say "Firefox profile and QTerminal settings (so the look can theme them)"
asuser 'timeout 15 firefox --headless about:blank >/dev/null 2>&1 || true
        /tmp/inx.sh bash -c "qterminal >/dev/null 2>&1 & sleep 4; pkill -x qterminal; sleep 1"'

say "kali-looks macOS look (Xfce)"
asuser 'git clone -q --depth 1 https://github.com/iiCiel/kali-looks.git /tmp/kali-looks
        cd /tmp/kali-looks && /tmp/inx.sh ./looks/xfce/install.sh --no-login --no-boot-splash -y > /tmp/looks.log 2>&1 || { tail -30 /tmp/looks.log; exit 1; }
        tail -3 /tmp/looks.log
        # No GPU in Docker: picom with glx freezes the screen, so use xrender without blur
        sed -i "s/^backend = \"glx\";/backend = \"xrender\";  # ctfmac: no GPU in the container/; s/^vsync = true;/vsync = false;/; s/^blur-method *= *\"dual_kawase\"/blur-method = \"none\"/" ~/.config/cupertino-xfce/picom.conf'

say "Claude app (Anthropic apt repo)"
# uses the signing key from this computer's own Claude app install
[ -f /usr/share/keyrings/claude-desktop-archive-keyring.asc ] || { echo "Install the Claude app on this computer first (its apt key is reused)"; exit 1; }
docker cp /usr/share/keyrings/claude-desktop-archive-keyring.asc "$B":/usr/share/keyrings/
asroot 'echo "deb [arch=amd64,arm64 signed-by=/usr/share/keyrings/claude-desktop-archive-keyring.asc] https://downloads.claude.ai/claude-desktop/apt/stable stable main" > /etc/apt/sources.list.d/claude-desktop.list
        apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends claude-desktop gnome-keyring libayatana-appindicator3-1 bubblewrap socat >/dev/null
        # Chromium sandbox cannot start inside Docker
        rm /usr/bin/claude-desktop
        printf "#!/bin/sh\nexec /usr/lib/claude-desktop/claude-desktop --no-sandbox \"\$@\"\n" > /usr/bin/claude-desktop; chmod 755 /usr/bin/claude-desktop'
# an unlocked, empty keyring so the app never asks for a keyring password
asuser 'mkdir -p ~/.local/share/keyrings && chmod 700 ~/.local/share/keyrings
        printf "[keyring]\ndisplay-name=login\nctime=0\nmtime=0\nlock-on-idle=false\nlock-after=false\n" > ~/.local/share/keyrings/login.keyring
        echo -n login > ~/.local/share/keyrings/default; chmod 600 ~/.local/share/keyrings/*'

say "Claude Code"
asuser 'curl -fsSL https://claude.ai/install.sh | bash >/dev/null 2>&1
        for f in ~/.bashrc ~/.zshrc; do grep -q "ctfmac PATH" $f || echo "export PATH=\"\$HOME/.local/bin:\$PATH\"  # ctfmac PATH" >> $f; done
        ~/.local/bin/claude --version'

say "Claude in the Dock"
asuser 'printf "[PlankDockItemPreferences]\nLauncher=file:///usr/share/applications/com.anthropic.Claude.desktop\n" > ~/.config/plank/dock1/launchers/com.anthropic.Claude.dockitem
        # Plank appends a new launcher to the end of the Dock; wait for that, then set the order
        for i in $(seq 1 20); do /tmp/inx.sh dconf read /net/launchpad/plank/docks/dock1/dock-items | grep -q Claude && break; sleep 1; done
        /tmp/inx.sh dconf write /net/launchpad/plank/docks/dock1/dock-items "[\"thunar.dockitem\", \"cupertino-launchpad.dockitem\", \"firefox-esr.dockitem\", \"qterminal.dockitem\", \"org.xfce.mousepad.dockitem\", \"xfce-settings-manager.dockitem\", \"com.anthropic.Claude.dockitem\", \"zz-separator.dockitem\", \"zz-downloads.dockitem\", \"zz-trash.dockitem\"]"
        sleep 2; /tmp/inx.sh dconf read /net/launchpad/plank/docks/dock1/dock-items'

say "Saving the image"
asroot 'rm -rf /tmp/kali-looks /tmp/looks.log /tmp/inx.sh /home/kasm-user/.cache/sessions; apt-get clean; rm -rf /var/lib/apt/lists/*'
docker stop "$B" >/dev/null
docker commit "$B" ctfmac:base >/dev/null
docker rm "$B" >/dev/null
docker build -q -t ctfmac:latest "$D" >/dev/null
docker image prune -f >/dev/null
say "Done: ctfmac:latest"
docker images ctfmac
