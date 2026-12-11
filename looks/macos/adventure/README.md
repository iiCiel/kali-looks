# Adventure Tale (on macOS Tahoe)

The macOS Tahoe look, still laid out like a Mac (menu bar, Dock, Launchpad, Control Center,
window buttons), dressed as an old illustrated adventure book: parchment and sepia ink,
deep teal and antique gold, treasure-map icons. All the art is hand-painted-style
illustration made with ChatGPT.

| Part | What it looks like |
|---|---|
| Wallpapers | **Treasure Island** (a little ship sailing to a palm island with a rock arch, a lookout and a waterfall), **The Mountain Pass**, **The Sleeping Dragon**, **The Sky Ship**, **The Old Forest Road**, **The Desert Temple**. Each has a night version (stars, a golden moon, lanterns lit) that comes up in dark mode. Treasure Island is put up; the others are in the wallpaper picker. |
| Icons | Tan leather folders with brass corners, parchment pages for files (a wax seal for PDFs, a treasure chest for archives, curly braces for code), an iron-bound strongbox for drives, watercolor tiles for System Settings, and the Dock: a fox explorer for Finder, a captain owl for Terminal, a beaver with gears for Settings, a badger with a quill for Notes, a barrel with a pirate raccoon for the full trash (a mouse in a bandana on the empty one). Apps that have their own brand keep it. (theme `Adventure-Icons` / `-dark`) |
| Windows | Parchment windows; title bars in parchment with burgundy, gold and forest-green buttons and Cinzel titles in sepia ink. Dark mode: a midnight voyage in deep navy with lantern-gold accents. |
| Controls | Teal selections and hovers, teal checkboxes and sliders, parchment menus (Kvantum, recolored from Tahoe's). |
| Menu bar and Control Center | Parchment tiles, Alegreya Sans text, Cinzel for big numbers, teal where macOS uses blue. |
| Desktop friend | **Juniper** the fox explorer (right-click to switch to **Ember** the little dragon): cocoa in the morning, a wave by day, a map in the evening, a lantern late, asleep in a blanket at night. Click to hear from them. |
| Also | Start-up splash with Juniper ("Good morning, explorer"), the lock screen, Reminders in teal with Juniper asleep in an empty list, an Adventure Terminal, Alegreya Sans and Cinzel fonts (SIL OFL, in `fonts/`). |

Switch to it in **Control Center → Look** (or Launchpad → **Desktop Look**, or
`looks skin adventure`); `looks skin tahoe` goes back to plain macOS Tahoe and
`looks skin storybook` to [Storybook](../storybook). The machinery is shared with
Storybook: see its README ("How it works"). This folder is the skin: `skin.py` (names,
colors, fonts, wallpapers), `art/`, `fonts/`, the color schemes, `konsole/`, `friend/`
(the desktop friend) and `splash/`.

## The art

Made with ChatGPT's image tool through the Codex CLI (`tools/art-prompts.sh` has every
prompt). Every prompt ends with the same style line: warm hand-painted adventure
storybook illustration, watercolor washes in deep teal, forest green, sea blue,
terracotta, burgundy and antique gold over parchment, fine sepia-ink outlines, no text.
Icons and the friends come as 3×2 sticker sheets, cut by `tools/cut-art.sh` (which uses
Storybook's `cut-stickers.py`, then `tools/despeckle.py` for the specks a parchment
background leaves). Wallpapers are 1920×1080, each night version redrawn from its day one.
