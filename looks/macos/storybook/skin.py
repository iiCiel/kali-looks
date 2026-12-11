"""kali-looks skin: Storybook. Pastel children's-book art, cream paper and plum.

Everything that makes Storybook Storybook; the machinery that puts a skin on the macOS
Tahoe look is storybook.py (shared with the other skins, e.g. ../adventure).
"""
from pathlib import Path

NAME = "storybook"
TITLE = "Storybook"
PREFIX = "Storybook"            # theme names: Storybook-Icons, StorybookLiquidKde-Light, StorybookLight...
DIR = Path(__file__).resolve().parent
BLURB = "Pastel storybook art, cream paper and plum, Mochi the kitten on the desktop"
PREVIEW = "meadow_day.jpg"      # what the look picker shows

# --- wallpapers -------------------------------------------------------------------------------
WALLPAPER = "StorybookMeadow"   # the one it puts up; the others are in the wallpaper picker
# package -> (day picture, night picture for dark mode, name)
WALLPAPER_PACKS = {
    "StorybookMeadow": ("meadow_day.jpg", "meadow_night.jpg", "Storybook: Picnic Meadow"),
    "Storybook": ("day.jpg", "night.jpg", "Storybook: Pip's Lake"),
    "StorybookNook": ("nook_day.jpg", "nook_night.jpg", "Storybook: Cats' Reading Nook"),
    "StorybookSeaside": ("seaside_day.jpg", "seaside_night.jpg", "Storybook: Seaside Village"),
    "StorybookMushroom": ("mushroom_day.jpg", "mushroom_night.jpg", "Storybook: Mushroom Glade"),
    "StorybookBalloons": ("balloons_day.jpg", "balloons_night.jpg", "Storybook: Lavender Balloons"),
    "StorybookWinter": ("winter_day.jpg", "winter_night.jpg", "Storybook: Snowy Pond"),
    "StorybookIslands": ("islands_day.jpg", "islands_night.jpg", "Storybook: Sky Islands"),
    "StorybookGarden": ("garden_day.jpg", "garden_night.jpg", "Storybook: Blossom Garden"),
}

# --- the desktop friend, splash and Reminders ---------------------------------------------------
FRIEND_ID = "org.kalilooks.storybook.pip"   # plasmoid (folder "pip" here)
FRIEND_DIR = "pip"
FRIEND_PICS = ("pip-*.png", "mochi-*.png")
SPLASH_ID = "org.kalilooks.storybook.splash"
SPLASH_PICS = ("paper.jpg", "mochi-wave.png", "mochi-sleep.png", "mochi-tea.png", "mochi-lantern.png")
EMPTY_LIST_PIC = "mochi-sleep.png"          # Reminders' empty list
REMINDERS_COLOR = "plum"

# --- fonts --------------------------------------------------------------------------------------
BODY_FONT, TITLE_FONT = "Nunito", "Fredoka"
# Text: Nunito (SemiBold-ish 600 is Qt5 weight 63; Medium 500 is 57). Titles: Fredoka.
FONT_KEYS = {
    ("General", "font"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "menuFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "toolBarFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "taskbarFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "smallestReadableFont"): "Nunito,8,-1,5,57,0,0,0,0,0",
    ("WM", "activeFont"): "Fredoka,11,-1,5,63,0,0,0,0,0",
}

# --- Kvantum (draws every Qt app): Tahoe's own theme with these colors ---------------------------
# Light: cream paper, plum accent. Dark: dusky plum night.
KV_LIGHT = {
    "window.color": "#fbf3e6F2", "inactive.window.color": "#fbf3e6F2",
    "base.color": "#fffbf4F5", "inactive.base.color": "#fffbf4F5",
    "alt.base.color": "#fdf6ecF5", "inactive.alt.base.color": "#fdf6ecF5",
    "button.color": "#fffbf4", "light.color": "#fffbf4", "mid.light.color": "#f3e8d8",
    "dark.color": "#cdb9a0", "mid.color": "#eadcc8",
    "highlight.color": "#6b4fa0", "inactive.highlight.color": "#6b4fa0",
    "text.color": "#3b2a4a", "inactive.text.color": "#7a6488",
    "window.text.color": "#3b2a4a", "inactive.window.text.color": "#7a6488",
    "button.text.color": "#3b2a4a", "disabled.text.color": "#3b2a4a74",
    "tooltip.base.color": "#fffbf4F2", "tooltip.text.color": "#3b2a4a",
    "highlight.text.color": "#ffffff", "inactive.highlight.text.color": "#3b2a4a",
    "link.color": "#6b4fa0", "link.visited.color": "#8a4a8a",
}
KV_DARK = {
    "window.color": "#2a223aF0", "inactive.window.color": "#2a223aF0",
    "base.color": "#2e2540F2", "inactive.base.color": "#2e2540F2",
    "alt.base.color": "#3a2f4eF2", "inactive.alt.base.color": "#2e253fF2",
    "button.color": "#5e4d78", "light.color": "#56466e", "mid.light.color": "#514267",
    "dark.color": "#1f1829", "mid.color": "#3e3253",
    "highlight.color": "#b79ce6", "inactive.highlight.color": "#b79ce6",
    "text.color": "#f6ece2", "inactive.text.color": "#b8a8c4",
    "window.text.color": "#f6ece2", "inactive.window.text.color": "#b8a8c4",
    "button.text.color": "#f6ece2", "disabled.text.color": "#b8a8c4",
    "tooltip.base.color": "#3a2f4eF0", "tooltip.text.color": "#f6ece2",
    "highlight.text.color": "#221a30", "inactive.highlight.text.color": "#f6ece2",
    "link.color": "#c9b4f0", "link.visited.color": "#e4aad2",
}
# the theme's pictures (buttons, checkboxes, sliders, tabs): Mac blue becomes plum
SVG_LIGHT = {
    "#0860f2": "#6b4fa0", "#195edc": "#6b4fa0", "#315bef": "#6b4fa0", "#3484e2": "#6b4fa0",
    "#0852ce": "#5b4190", "#5294e2": "#8a6ebe", "#597bf2": "#8a6ebe", "#3daee9": "#8a6ebe",
    "#f5f5f5": "#fbf3e6", "#f2f2f2": "#f6ebdc", "#f9f9f9": "#fdf6ec", "#f6f6f6": "#faf0e2",
    "#f0f0f0": "#f5eadb", "#fefeff": "#fffbf4",
}
SVG_DARK = {
    "#315bef": "#b79ce6", "#195edc": "#9d80d0", "#195dda": "#9d80d0", "#3776e8": "#b79ce6",
    "#5294e2": "#c9b4f0", "#3daee9": "#c9b4f0", "#a0b4f8": "#b79ce6",
    "#2a2a2a": "#2a223a", "#333333": "#3a2f4e", "#242424": "#241c32", "#252525": "#251d33",
    "#4f4f4f": "#4d3f63", "#656565": "#5e4d78", "#3c3c3c": "#3e3253", "#202020": "#1f1829",
    "#5a5a5a": "#56466e", "#555555": "#514267", "#707070": "#6c5a86", "#393939": "#3a2f4e",
    "#2e2e2e": "#2e253f", "#dfdfdf": "#f0e4da", "#dedede": "#f6ece2",
}
# Tahoe's theme draws most surfaces as black or white at low opacity (grey glass).
# Storybook: the black tints become plum (so selections, hovers, buttons, fields and
# tabs turn lavender), the whites cream, and windows and menus become nearly opaque paper.
SVG_TINTS = {
    "light": [("fill:#000000", "fill:#5b3f96"), ("stop-color:#000000", "stop-color:#3b2763"),
              ("fill:#ffffff", "fill:#fffaf2"),
              ("fill:#ffffff;opacity:0.75", "fill:#fbf3e6;opacity:0.96"),
              ("fill:#fffaf2;opacity:0.75", "fill:#fbf3e6;opacity:0.96"),
              ("opacity:.55;fill:#fffaf2", "opacity:.97;fill:#fffaf2"),
              ("opacity:.55;display:inline;fill:#fffaf2", "opacity:.97;display:inline;fill:#fffaf2")],
    "dark": [("fill:#ffffff", "fill:#e7dbf7"), ("fill:#000000", "fill:#140c20"),
             ("stop-color:#000000", "stop-color:#140c20")],
}
TEXT_SWAPS = {
    "light": {"#333333": "#3b2a4a", "#242424": "#3b2763", "#666666": "#7a6488", "#343434": "#3b2763"},
    "dark": {"#dedede": "#f6ece2", "#bfbfbf": "#b8a8c4"},
}

# --- window decoration (title bar, buttons, frame, shadow) ----------------------------------
DECOR = {
    "Light": {
        "#ffffff": "#fbf3e6", "#f2f2f2": "#f6ebdc",                 # title bar, inactive
        "#000000": "#3b2763",                                       # frame line and shadow: plum
        "#fe6254": "#f2a2b0", "#cb4e43": "#c7768a",                 # close: rose
        "#fdc92d": "#ffd39a", "#caa124": "#d59d58",                 # minimize: peach
        "#28d33f": "#a9d6a0", "#20a932": "#6ea36a",                 # zoom: sage
        "#cecece": "#eadcc8", "#bababa": "#cdb9a0",                 # buttons of a window in the back
    },
    "Dark": {
        "#242424": "#2a223a", "#333333": "#3a2f4e", "#363636": "#3e3253",
        "#000000": "#140c20",
        "#e9524a": "#e88d9e", "#f1ae1b": "#f0bb7c", "#59c837": "#94c98b",
        "#5d5d5d": "#5e4d78",
    },
}
DECOR_TEXT = {
    "Light": {"ActiveTextColor": "59,39,99", "InactiveTextColor": "122,100,136"},
    "Dark": {"ActiveTextColor": "246,236,226", "InactiveTextColor": "184,168,196"},
}

# --- Plasma style (menu bar popups, Control Center frame, tooltips, dialogs, dock glass) -----
BLUES = ["#0860f2", "#3daee9", "#4b91f7", "#367af6", "#547fde", "#3a6cd9", "#1e92ff",
         "#93cee9", "#3daee6", "#0099e5", "#1d99f3"]
PLASMA_SWAPS = {
    "Light": {**{b: "#6b4fa0" for b in BLUES}, "#93cee9": "#d7c6ee",
              "#ffffff": "#fff6ea", "#eff0f1": "#fbf3e6", "#f2f2f2": "#f6ebdc", "#fcfcfc": "#fffbf4"},
    "Dark": {**{b: "#b79ce6" for b in BLUES},
             "#000000": "#1e1530", "#1d1d1f": "#241c32", "#232629": "#2a223a", "#31363b": "#3a2f4e",
             "#363636": "#3e3253", "#dfdfdf": "#f0e4da"},
}

# --- menu bar, Control Center, Launchpad QML ---------------------------------------------------
QML_ACCENTS = [("#008aff", "#6b4fa0"), ("#0a84ff", "#8a6ebe")]
TILE_LIGHT_RGB = "1, 0.975, 0.94"           # Control Center tiles in light mode (cream)
