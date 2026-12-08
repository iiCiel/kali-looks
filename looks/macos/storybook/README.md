# Storybook (on macOS Tahoe)

Everything stays Mac (menu bar, Dock, Launchpad, Control Center, glass, window buttons);
Storybook dresses it in pastel storybook illustrations with Pip, the Command Center's robot.

- **Wallpaper:** Pip fishing on Lake Tahoe; in dark mode the same lake at night, Pip asleep.
- **Lock screen** and **start-up splash** (Pip, a greeting for the time of day, plum dots).
- **Colors** in every app: cream paper and plum (`StorybookLight`), dusky plum at night
  (`StorybookDark`). Tahoe's own Qt theme (Kvantum) is recolored, Finder's too, and the Tahoe
  light/dark switch picks the storybook versions.
- **Fonts:** Nunito for text, Fredoka for window titles (both SIL OFL, in `fonts/`).
- **Pip** on the desktop: tea in the morning, a wave by day, a book in the evening, a lantern
  late, asleep at night. Click him and he says something. Remove him like any widget.
- **Reminders** widget in plum, and Pip naps in an empty list.
- **Terminal:** a Storybook Konsole profile.

```
looks storybook off     # back to plain macOS Tahoe (your old wallpaper comes back)
looks storybook on
```

Runs before every Tahoe session (`tahoe-finish.py` → `storybook.py <tree>`) and once the
session is up (`storybook.py --live`). Not changed: the login screen (shared by every look),
GTK and Electron/Chromium apps (Firefox, Claude, Chrome draw their own windows).

## The art

Made with ChatGPT's image tool through the Codex CLI, in the storybook style (prompts end with
the same style line; Pip is described the same way every time). `tools/cut-stickers.py` cuts a
3×2 sticker sheet into transparent PNGs. `art/day.jpg` and `art/night.jpg` are 1920×1080.
