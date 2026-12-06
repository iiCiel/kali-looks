# ChatGPT menu bar icon

The ChatGPT desktop app for Linux ([codex-desktop-linux](https://github.com/ilysenko/codex-desktop-linux),
installed in `/opt/codex-desktop`) shows a blank white square in the menu bar.

Why: on Linux the app loads its tray icon from `icon-chatgpt.png` (`icon.png` for
Codex-branded builds). The Linux build doesn't ship that file, so the app falls back to its
full app icon, a white rounded square with a faint logo, which at menu bar size is just white.

Where it looks: Electron treats an app whose binary is named `electron` as not packaged, and
this build's binary is `/opt/codex-desktop/electron`. So the app takes its developer path,
`resources/electron/src/icons/icon-chatgpt.png`, not `resources/icon-chatgpt.png`. The first
version of this fix (2026-12-05) only filled `resources/`, so the square stayed (fixed 2026-12-06).

`install.sh` puts the official monochrome tray glyph in both places (`chatgptTemplate@2x.png`
from the macOS app, made white to match the menu bar), so it sits next to Claude's icon like
any other. The files aren't owned by the package, so app updates keep them.

```bash
extras/chatgpt-tray/install.sh            # asks for your password once
extras/chatgpt-tray/install.sh --remove   # back to the app's own fallback
```

Then quit ChatGPT from its menu bar icon (Quit) and open it again.
