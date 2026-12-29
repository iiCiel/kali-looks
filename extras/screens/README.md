# Screens side by side

KDE saves where each screen goes for every set of monitors, but one resolution per screen for
all of them. Change the laptop's resolution and the places saved for other monitors no longer
fit: the laptop's screen lies over part of the monitor. There, a second small menu bar shows up
and maximized windows (Firefox, say) fill only part of the screen.

`./install.sh` fixes every saved layout and then watches: when a monitor is plugged in or a
resolution changes, screens that overlap are moved apart and ones left with a gap between them
are joined, keeping your arrangement. Mirrored screens are left alone. It isn't running between
changes (a systemd path unit). KDE looks only.

- `kali-looks-screens --check` says whether anything overlaps.
- The layouts as they were are in `~/.local/share/kscreen-backup`.
- Turn off: `systemctl --user stop kali-looks-screens.path` and delete
  `~/.local/share/systemd/user/default.target.wants/kali-looks-screens.path`.
