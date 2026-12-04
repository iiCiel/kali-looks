# ChatGPT menu bar icon

The ChatGPT desktop app for Linux ([codex-desktop-linux](https://github.com/ilysenko/codex-desktop-linux),
installed in `/opt/codex-desktop`) shows a blank white square in the menu bar.

Why: on Linux the app loads its tray icon from `resources/icon-chatgpt.png` (`icon.png` for
Codex-branded builds). The Linux build doesn't ship that file, so the app falls back to its
full app icon, a white rounded square with a faint logo, which at menu bar size is just white.

`install.sh` puts the official monochrome tray glyph there (`chatgptTemplate@2x.png` from the
macOS app, made white to match the menu bar), so it sits next to Claude's icon like any other.
The file isn't owned by the package, so app updates keep it.

```bash
extras/chatgpt-tray/install.sh            # asks for your password once
extras/chatgpt-tray/install.sh --remove   # back to the app's own fallback
```

Then quit ChatGPT from its menu bar icon (Quit) and open it again.
