# LinOffice on more than one screen

`./install.sh` (as yourself, no password). Close every Office window first; it applies the next
time Word, Excel or another Office app opens.

[LinOffice](https://github.com/eylenburg/linoffice) runs the real Microsoft Office in a Windows
container and shows each app over FreeRDP RemoteApp. By default FreeRDP tells Windows about one
screen only, so a Word window dragged to another monitor gets pulled straight back onto that one.

- **Default:** adds `/multimon` to `RDP_FLAGS` in `~/.local/bin/linoffice/config/linoffice.conf`.
  Windows then sees every screen and Office windows stay where you drag them.
- **`./install.sh --one-screen`:** if `/multimon` makes Office windows black (a FreeRDP bug
  LinOffice's README warns about), use this instead. It sets `/monitors:<id>` for your primary
  screen (from `xfreerdp3 /list:monitor`), so Office opens and stays on that screen only.
- **`./install.sh --remove`:** takes both flags out again. The first run keeps a copy of the
  original config as `linoffice.conf.kali-looks.bak`.

Test: open a .docx, drag Word to another screen and let go; it stays there.

If a window still fights you, hold Alt (or Meta) and left-drag it: that's the most reliable way
to move RemoteApp windows.
