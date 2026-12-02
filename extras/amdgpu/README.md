# AMD: no freeze when unplugging a monitor

On AMD Ryzen AI laptops (display engine DCN 3.5 and newer, like the Yoga 7 14AKP10), unplugging an
external monitor can freeze the whole laptop until you hold the power button. The amdgpu driver
switches off the unplugged screen and waits for the display firmware (DMUB) to answer; it never
does, and Xorg/KWin hang behind it.

How to recognise it, after the forced restart:

```
journalctl -b -1 -k | grep -E "amdgpu_dm_crtc_vblank_control_worker|dmub_srv_wait_for_idle"
```

The fix turns off the laptop panel's self-refresh modes (PSR, PSR-SU and Panel Replay) with
`amdgpu.dcdebugmask=0x610` on the boot line. Cost: slightly shorter battery life.

## Install

```
extras/amdgpu/install.sh          # asks for your password, then reboot
extras/amdgpu/install.sh --remove # undo, then reboot
```

It does nothing on a laptop without AMD graphics. It writes
`/etc/default/grub.d/kali-looks-amdgpu.cfg` and runs `update-grub`.

Test after rebooting: `cat /sys/module/amdgpu/parameters/dcdebugmask` prints `1552`, and plugging
in and unplugging the monitor no longer freezes the laptop.

If it still freezes, also turn off the display engine's idle power states: change `MASK` in
`install.sh` to `0xE10` (adds 0x800, no IPS), run it again and reboot.
