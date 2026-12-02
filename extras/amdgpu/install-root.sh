#!/bin/bash
# Root part of the AMD unplug fix. Run through ./install.sh (it asks for your password).
#   install-root.sh <mask>   |   install-root.sh --remove
set -e
F=/etc/default/grub.d/kali-looks-amdgpu.cfg

if [ "$1" = --remove ]; then
  rm -f "$F"
else
  case "$1" in 0x[0-9a-fA-F]*) ;; *) echo "bad mask: $1"; exit 1 ;; esac
  mkdir -p /etc/default/grub.d
  {
    echo "# kali-looks extras/amdgpu: no freeze when an external monitor is unplugged (AMD DCN 3.5+)."
    echo "# Turns off the laptop panel's self-refresh (PSR, PSR-SU, Replay). Undo: extras/amdgpu/install.sh --remove"
    echo "GRUB_CMDLINE_LINUX_DEFAULT=\"\$GRUB_CMDLINE_LINUX_DEFAULT amdgpu.dcdebugmask=$1\""
  } > "$F"
  chmod 644 "$F"
fi

update-grub >/dev/null 2>&1 || update-grub
if grep -q "amdgpu.dcdebugmask" /boot/grub/grub.cfg; then
  echo "grub: amdgpu.dcdebugmask is on the boot line"
else
  echo "grub: amdgpu.dcdebugmask is not on the boot line"
fi
