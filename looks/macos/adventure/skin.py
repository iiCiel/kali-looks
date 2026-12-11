"""kali-looks skin: Adventure Tale. An old explorer's storybook: parchment and sepia ink,
deep teal and antique gold, treasure-map icons, Juniper the fox (or Ember the dragon) on
the desktop, and six adventure wallpapers with night versions.

Put on the macOS Tahoe look by ../storybook/storybook.py (the shared skin machinery).
"""
from pathlib import Path

NAME = "adventure"
TITLE = "Adventure Tale"
PREFIX = "Adventure"
DIR = Path(__file__).resolve().parent
BLURB = "Parchment and ink, teal and gold, treasure maps, Juniper the fox on the desktop"
PREVIEW = "island_day.jpg"

# --- wallpapers -------------------------------------------------------------------------------
WALLPAPER = "AdventureIsland"
WALLPAPER_PACKS = {
    "AdventureIsland": ("island_day.jpg", "island_night.jpg", "Adventure: Treasure Island"),
    "AdventureMountain": ("mountain_day.jpg", "mountain_night.jpg", "Adventure: The Mountain Pass"),
    "AdventureDragon": ("dragon_day.jpg", "dragon_night.jpg", "Adventure: The Sleeping Dragon"),
    "AdventureSkyship": ("skyship_day.jpg", "skyship_night.jpg", "Adventure: The Sky Ship"),
    "AdventureForest": ("forest_day.jpg", "forest_night.jpg", "Adventure: The Old Forest Road"),
    "AdventureDesert": ("desert_day.jpg", "desert_night.jpg", "Adventure: The Desert Temple"),
}

# --- the desktop friend, splash and Reminders ---------------------------------------------------
FRIEND_ID = "org.kalilooks.adventure.friend"
FRIEND_DIR = "friend"
FRIEND_PICS = ("juniper-*.png", "ember-*.png")
SPLASH_ID = "org.kalilooks.adventure.splash"
SPLASH_PICS = ("paper.jpg", "juniper-wave.png", "juniper-sleep.png", "juniper-tea.png", "juniper-lantern.png")
EMPTY_LIST_PIC = "juniper-sleep.png"
REMINDERS_COLOR = "teal"

# --- fonts --------------------------------------------------------------------------------------
# Text: Alegreya Sans Medium (a bookish humanist sans). Titles: Cinzel (carved, map-title capitals).
BODY_FONT, TITLE_FONT = "Alegreya Sans", "Cinzel"
FONT_KEYS = {
    ("General", "font"): "Alegreya Sans,10,-1,5,57,0,0,0,0,0",
    ("General", "menuFont"): "Alegreya Sans,10,-1,5,57,0,0,0,0,0",
    ("General", "toolBarFont"): "Alegreya Sans,10,-1,5,57,0,0,0,0,0",
    ("General", "taskbarFont"): "Alegreya Sans,10,-1,5,57,0,0,0,0,0",
    ("General", "smallestReadableFont"): "Alegreya Sans,8,-1,5,57,0,0,0,0,0",
    ("WM", "activeFont"): "Cinzel,10,-1,5,63,0,0,0,0,0",
}

# --- Kvantum ------------------------------------------------------------------------------------
# Light: parchment with sepia ink, deep teal accent. Dark: a midnight voyage, lantern gold.
KV_LIGHT = {
    "window.color": "#f3e7ccF2", "inactive.window.color": "#f3e7ccF2",
    "base.color": "#fbf4e2F5", "inactive.base.color": "#fbf4e2F5",
    "alt.base.color": "#f6ecd4F5", "inactive.alt.base.color": "#f6ecd4F5",
    "button.color": "#fbf4e2", "light.color": "#fbf4e2", "mid.light.color": "#eadcbc",
    "dark.color": "#b89a6a", "mid.color": "#e0cfa8",
    "highlight.color": "#2f6b5c", "inactive.highlight.color": "#2f6b5c",
    "text.color": "#3a2a1a", "inactive.text.color": "#7a6650",
    "window.text.color": "#3a2a1a", "inactive.window.text.color": "#7a6650",
    "button.text.color": "#3a2a1a", "disabled.text.color": "#3a2a1a74",
    "tooltip.base.color": "#fbf4e2F2", "tooltip.text.color": "#3a2a1a",
    "highlight.text.color": "#ffffff", "inactive.highlight.text.color": "#3a2a1a",
    "link.color": "#2f6b5c", "link.visited.color": "#8a3b2e",
}
KV_DARK = {
    "window.color": "#1d2633F0", "inactive.window.color": "#1d2633F0",
    "base.color": "#212b39F2", "inactive.base.color": "#212b39F2",
    "alt.base.color": "#2a3545F2", "inactive.alt.base.color": "#242e3dF2",
    "button.color": "#3b4a60", "light.color": "#36455a", "mid.light.color": "#324154",
    "dark.color": "#121820", "mid.color": "#2c394b",
    "highlight.color": "#e0b25a", "inactive.highlight.color": "#e0b25a",
    "text.color": "#f1e6cf", "inactive.text.color": "#a8a08c",
    "window.text.color": "#f1e6cf", "inactive.window.text.color": "#a8a08c",
    "button.text.color": "#f1e6cf", "disabled.text.color": "#a8a08c",
    "tooltip.base.color": "#2a3545F0", "tooltip.text.color": "#f1e6cf",
    "highlight.text.color": "#1d2633", "inactive.highlight.text.color": "#f1e6cf",
    "link.color": "#e8c478", "link.visited.color": "#e39a7f",
}
SVG_LIGHT = {
    "#0860f2": "#2f6b5c", "#195edc": "#2f6b5c", "#315bef": "#2f6b5c", "#3484e2": "#2f6b5c",
    "#0852ce": "#245a4d", "#5294e2": "#4f8f7e", "#597bf2": "#4f8f7e", "#3daee9": "#4f8f7e",
    "#f5f5f5": "#f3e7cc", "#f2f2f2": "#efe2c4", "#f9f9f9": "#f6ecd4", "#f6f6f6": "#f4e9cf",
    "#f0f0f0": "#eee0c0", "#fefeff": "#fbf4e2",
}
SVG_DARK = {
    "#315bef": "#e0b25a", "#195edc": "#c99a44", "#195dda": "#c99a44", "#3776e8": "#e0b25a",
    "#5294e2": "#e8c478", "#3daee9": "#e8c478", "#a0b4f8": "#e0b25a",
    "#2a2a2a": "#1d2633", "#333333": "#2a3545", "#242424": "#1a222e", "#252525": "#1b232f",
    "#4f4f4f": "#3e4d63", "#656565": "#4b5b72", "#3c3c3c": "#2c394b", "#202020": "#121820",
    "#5a5a5a": "#435369", "#555555": "#3f4e63", "#707070": "#5a6a80", "#393939": "#2a3545",
    "#2e2e2e": "#242e3d", "#dfdfdf": "#efe2c4", "#dedede": "#f1e6cf",
}
# grey glass -> teal-tinted hovers and selections, parchment windows and menus
SVG_TINTS = {
    "light": [("fill:#000000", "fill:#2f5d52"), ("stop-color:#000000", "stop-color:#1f3d36"),
              ("fill:#ffffff", "fill:#fbf4e2"),
              ("fill:#ffffff;opacity:0.75", "fill:#f3e7cc;opacity:0.96"),
              ("fill:#fbf4e2;opacity:0.75", "fill:#f3e7cc;opacity:0.96"),
              ("opacity:.55;fill:#fbf4e2", "opacity:.97;fill:#fbf4e2"),
              ("opacity:.55;display:inline;fill:#fbf4e2", "opacity:.97;display:inline;fill:#fbf4e2")],
    "dark": [("fill:#ffffff", "fill:#efe2c4"), ("fill:#000000", "fill:#0e141c"),
             ("stop-color:#000000", "stop-color:#0e141c")],
}
TEXT_SWAPS = {
    "light": {"#333333": "#3a2a1a", "#242424": "#2a1e12", "#666666": "#7a6650", "#343434": "#2a1e12"},
    "dark": {"#dedede": "#f1e6cf", "#bfbfbf": "#a8a08c"},
}

# --- window decoration: parchment title bars; burgundy, gold and green buttons ------------------
DECOR = {
    "Light": {
        "#ffffff": "#f3e7cc", "#f2f2f2": "#ece0c2",
        "#000000": "#3a2a1a",
        "#fe6254": "#c0574a", "#cb4e43": "#8f3b31",                 # close: burgundy
        "#fdc92d": "#e2b552", "#caa124": "#a9822f",                 # minimize: antique gold
        "#28d33f": "#5f9e7f", "#20a932": "#3e7a5c",                 # zoom: forest green
        "#cecece": "#e0cfa8", "#bababa": "#b89a6a",
    },
    "Dark": {
        "#242424": "#1d2633", "#333333": "#2a3545", "#363636": "#2c394b",
        "#000000": "#0c1118",
        "#e9524a": "#d0705f", "#f1ae1b": "#e0b25a", "#59c837": "#78b394",
        "#5d5d5d": "#3b4a60",
    },
}
DECOR_TEXT = {
    "Light": {"ActiveTextColor": "42,30,18", "InactiveTextColor": "122,102,80"},
    "Dark": {"ActiveTextColor": "241,230,207", "InactiveTextColor": "168,160,140"},
}

BLUES = ["#0860f2", "#3daee9", "#4b91f7", "#367af6", "#547fde", "#3a6cd9", "#1e92ff",
         "#93cee9", "#3daee6", "#0099e5", "#1d99f3"]
PLASMA_SWAPS = {
    "Light": {**{b: "#2f6b5c" for b in BLUES}, "#93cee9": "#c4ddd3",
              "#ffffff": "#f8eed8", "#eff0f1": "#f3e7cc", "#f2f2f2": "#efe2c4", "#fcfcfc": "#fbf4e2"},
    "Dark": {**{b: "#e0b25a" for b in BLUES},
             "#000000": "#111823", "#1d1d1f": "#1a222e", "#232629": "#1d2633", "#31363b": "#2a3545",
             "#363636": "#2c394b", "#dfdfdf": "#efe2c4"},
}

QML_ACCENTS = [("#008aff", "#2f6b5c"), ("#0a84ff", "#4f8f7e")]
TILE_LIGHT_RGB = "0.98, 0.95, 0.875"        # Control Center tiles in light mode (parchment)
