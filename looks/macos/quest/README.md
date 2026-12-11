# Pixel Quest (on macOS Tahoe)

The macOS Tahoe look, still laid out like a Mac, dressed as a 16-bit RPG. All the art is
pixel art made with ChatGPT.

| Part | What it looks like |
|---|---|
| Wallpapers | **Lakeside Village** (a village by a lake below a white castle), **The Castle Gate**, **The Crystal Dungeon**, **The Port Town**, **The Sky Temple**, **The Mountain Inn**. Each has a night version for dark mode (a pixel moon and stars, torches and windows lit). The village is put up; the others are in the wallpaper picker. |
| Icons | Treasure chests for folders (a house on Home, a scroll on Documents, a green arrow on Downloads), scrolls for files (a wax seal on PDFs, a crate for archives), a strongbox with a gem for drives, barrels for the trash (a mouse on the empty one, a goblin when it's full), item tiles for System Settings, and the Dock: a knight for Finder, a wizard owl for Terminal, a dwarf blacksmith for Settings, a bard cat for Notes. Apps that have their own brand keep it. (theme `Quest-Icons` / `-dark`) |
| Windows | Sandstone title bars with red, gold and green buttons and Silkscreen titles. Dark mode: the classic navy RPG dialog box with a gold cursor. |
| Controls | Royal-blue selections by day, gold by night; sandstone menus. |
| Menu bar and Control Center | Pixelify Sans text, royal blue where macOS uses blue. |
| Desktop friend | **Sir Clank** the knight (right-click to switch to **Jelly** the slime): a warm mug in the morning, a wave by day, the map in the evening, a lantern late, asleep by the campfire at night. The speech bubble is an RPG dialog box. |
| Also | Start-up splash on the navy dialog with Sir Clank ("Good morning, hero!") and square loading pips, the lock screen, Reminders in royal blue with Sir Clank asleep in an empty list, a Pixel Quest Terminal, Pixelify Sans and Silkscreen fonts (SIL OFL, in `fonts/`). |

Switch to it in **Control Center → Look** (or Launchpad → **Desktop Look**, or
`looks skin quest`). Window and button shapes stay the Mac's; only colors, art and fonts
change. The machinery is shared with the other skins: see
[Storybook's README](../storybook/README.md) ("How it works").

## The art

`../seasons/tools/art-prompts.sh` has every prompt (Seasons and Pixel Quest). Icons and
the friends come as 3×2 sticker sheets cut by `../storybook/tools/cut-skin.sh`; each
night wallpaper is redrawn from its day one.
