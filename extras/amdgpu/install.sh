#!/bin/bash
# AMD laptops: stop the freeze when an external monitor is unplugged. Run as yourself: ./install.sh
# Asks for your password once. Takes effect after a reboot.   ./install.sh --remove  undoes it.
#
# On AMD Ryzen AI laptops (display engine DCN 3.5+, e.g. Yoga 7 14AKP10) the amdgpu driver can
# hang while switching off the unplugged monitor: it waits forever for the display firmware
# (DMUB) to answer, Xorg/KWin block on it, and the laptop freezes until it's powered off.
# Kernel log: hung task in amdgpu_dm_crtc_vblank_control_worker, Xorg stuck in
# dmub_srv_wait_for_idle <- link_set_dpms_off. The known workaround is turning off the
# laptop panel's self-refresh modes (PSR, PSR-SU, Panel Replay):
#   amdgpu.dcdebugmask=0x610   (0x10 PSR | 0x200 PSR-SU | 0x400 Replay)
# Cost: slightly shorter battery life on the laptop panel.
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
MASK=0x610

if [ "$1" = --remove ]; then
  pkexec bash "$D/install-root.sh" --remove
  echo "Removed. Reboot to go back to the driver's defaults."
  exit 0
fi

amd=no
for v in /sys/class/drm/card[0-9]/device/vendor; do
  [ "$(cat "$v" 2>/dev/null)" = 0x1002 ] && amd=yes
done
if [ "$amd" != yes ]; then echo "No AMD graphics here: nothing to do."; exit 0; fi

pkexec bash "$D/install-root.sh" "$MASK"
now=$(cat /sys/module/amdgpu/parameters/dcdebugmask 2>/dev/null || echo 0)
if [ "$now" = "$((MASK))" ]; then
  echo "Already active."
else
  echo "Installed. Reboot, then check: cat /sys/module/amdgpu/parameters/dcdebugmask  (should print $((MASK)))"
fi
