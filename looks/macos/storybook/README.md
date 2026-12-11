# Storybook (on macOS Tahoe)

The macOS Tahoe look, still laid out like a Mac (menu bar, Dock, Launchpad, Control Center,
window buttons), redrawn as a pastel storybook. All the art is hand-drawn-style illustration
made with ChatGPT.

| Part | What it looks like |
|---|---|
| Wallpapers | **Picnic Meadow** (bunnies, a fox and a hedgehog under a lavender tree), **Pip's Lake**, **Cats' Reading Nook**, **Seaside Village**, **Mushroom Glade**, **Lavender Balloons**, **Snowy Pond**, **Sky Islands**, **Blossom Garden**. Each has a night version that comes up in dark mode. The meadow is put up; the others are in the wallpaper picker. |
| Icons | Storybook icons for every folder and Places item, about a thousand file types, drives, System Settings pages and the Dock: a cat for Finder, a bunny for Settings, an owl for Terminal, a hedgehog for Notes, flowers for Photos, a raccoon in the full trash (a mouse on the empty one). Apps that have their own brand keep it. (`icons.py`, theme `Storybook-Icons` / `-dark`) |
| Windows | Cream paper windows; title bars in cream with soft rose, peach and sage buttons, Fredoka titles in plum, and plum-tinted shadows. Dark mode: dusky plum. (`themes.py`) |
| Controls | Lavender selections and hovers, plum menu highlights, pill buttons, plum checkboxes and sliders, cream menus (Kvantum, recolored from Tahoe's). |
| Menu bar and Control Center | Cream tiles, Nunito text, plum where macOS uses blue; popups, tooltips and notifications in the storybook Plasma style. |
| Desktop friend | **Mochi** the kitten (right-click to switch to **Pip**): tea in the morning, a wave by day, a book in the evening, a lantern late, asleep at night. Click to hear from them. |
| Also | Start-up splash with Mochi, the lock screen, Reminders in plum with Mochi napping in an empty list, a storybook Terminal, Nunito and Fredoka fonts (SIL OFL, in `fonts/`). |

## Switching looks

Storybook is one of the macOS Tahoe look's skins, next to [Adventure Tale](../adventure),
[Seasons](../seasons), [Pixel Quest](../quest) and plain macOS Tahoe. Pick one in **Control Center → Look** (it opens Desktop Look,
`../look-picker.py`; right-click does the same), in Launchpad (**Desktop Look**), or:

```
looks skin storybook    # or adventure, seasons, quest, or tahoe (plain macOS Tahoe: your own wallpaper comes back)
looks skin              # which one is on
looks storybook on|off  # older names for skin storybook / skin tahoe
```

A switch takes about fifteen seconds: at the end the menu bar, Dock and window manager
restart once (open windows stay), so every font and icon is the new look's. Apps that were
already open with their own font engine (Claude, Discord, Chrome) show the new font after
you reopen them.

## How it works

`storybook.py` is the machinery every skin shares; a skin is a folder with a `skin.py`
(names, colors, fonts, wallpapers, friend: `skin.py` here, `../adventure/skin.py`...) and its
art; a skin with `SEASONAL` wallpapers (Seasons) also gets a daily timer that runs
`storybook.py --season`. `tools/cut-skin.sh` cuts any skin's sticker sheets. It runs before every Tahoe session (`tahoe-finish.py` → `storybook.py <tree>`) and
once the session is up (`storybook.py --live`); `storybook.py use <skin>` switches in a
running session. Everything a skin changes outside its own files is saved first and put
back when it comes off (the record is `~/.local/share/kali-looks/storybook.json`, the
choice `~/.local/share/kali-looks/skin`); a Tahoe reinstall is redone at the next login.
The light/dark switch in the Control Center picks the skin's versions. `icons.py` and
`themes.py` build a skin's icon theme, title bars and Plasma style from Tahoe's.

Not changed: the Apple logo (it's inside the compiled global menu), the login screen
(shared by every look), and apps that draw their own windows (Firefox, Chrome, Claude,
Electron apps).

## The art

Made with ChatGPT's image tool through the Codex CLI. Every prompt ends with the same style
line (soft children's storybook illustration, pastel lavender/lilac/blush/peach/sage/cream,
paper grain, thin warm-brown outlines, no text). Icons come as 3×2 sticker sheets cut by
`tools/cut-stickers.py`; wallpapers are 1920×1080 with a night redraw made from the day one.
