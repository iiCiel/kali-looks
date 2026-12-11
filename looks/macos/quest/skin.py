"""kali-looks skin: Pixel Quest. A 16-bit RPG: pixel-art villages, castles, dungeons and
sky islands, treasure-chest folders and item-tile icons, sandstone menus by day and a
navy RPG dialog with gold by night, pixel fonts, and Sir Clank the knight (or Jelly the
slime) on the desktop.

Put on the macOS Tahoe look by ../storybook/storybook.py (the shared skin machinery).
"""
from pathlib import Path

NAME = "quest"
TITLE = "Pixel Quest"
PREFIX = "Quest"
DIR = Path(__file__).resolve().parent
BLURB = "16-bit RPG pixel art, treasure-chest icons, Sir Clank the knight on the desktop"
PREVIEW = "village_day.jpg"

# --- wallpapers -------------------------------------------------------------------------------
WALLPAPER = "QuestVillage"
WALLPAPER_PACKS = {
    "QuestVillage": ("village_day.jpg", "village_night.jpg", "Pixel Quest: Lakeside Village"),
    "QuestCastle": ("castle_day.jpg", "castle_night.jpg", "Pixel Quest: The Castle Gate"),
    "QuestDungeon": ("dungeon_day.jpg", "dungeon_night.jpg", "Pixel Quest: The Crystal Dungeon"),
    "QuestPort": ("port_day.jpg", "port_night.jpg", "Pixel Quest: The Port Town"),
    "QuestSky": ("sky_day.jpg", "sky_night.jpg", "Pixel Quest: The Sky Temple"),
    "QuestInn": ("inn_day.jpg", "inn_night.jpg", "Pixel Quest: The Mountain Inn"),
}

# --- the desktop friend, splash and Reminders ---------------------------------------------------
FRIEND_ID = "org.kalilooks.quest.friend"
FRIEND_DIR = "friend"
FRIEND_PICS = ("clank-*.png", "jelly-*.png")
SPLASH_ID = "org.kalilooks.quest.splash"
SPLASH_PICS = ("paper.jpg", "clank-wave.png", "clank-sleep.png", "clank-tea.png", "clank-lantern.png")
EMPTY_LIST_PIC = "clank-sleep.png"
REMINDERS_COLOR = "royal"

# --- fonts --------------------------------------------------------------------------------------
# Text: Pixelify Sans (a pixel font made for reading). Titles: Silkscreen (blocky 8-bit capitals).
BODY_FONT, TITLE_FONT = "Pixelify Sans", "Silkscreen"
FONT_KEYS = {
    ("General", "font"): "Pixelify Sans,10,-1,5,50,0,0,0,0,0",
    ("General", "menuFont"): "Pixelify Sans,10,-1,5,50,0,0,0,0,0",
    ("General", "toolBarFont"): "Pixelify Sans,10,-1,5,50,0,0,0,0,0",
    ("General", "taskbarFont"): "Pixelify Sans,10,-1,5,50,0,0,0,0,0",
    ("General", "smallestReadableFont"): "Pixelify Sans,8,-1,5,50,0,0,0,0,0",
    ("WM", "activeFont"): "Silkscreen,10,-1,5,50,0,0,0,0,0",
}

# --- Kvantum ------------------------------------------------------------------------------------
# Light: sandstone with navy ink and a royal-blue cursor. Dark: the classic navy RPG dialog
# box with a gold cursor.
KV_LIGHT = {
    "window.color": "#efe6cfF2", "inactive.window.color": "#efe6cfF2",
    "base.color": "#fbf6e8F5", "inactive.base.color": "#fbf6e8F5",
    "alt.base.color": "#f4ecd8F5", "inactive.alt.base.color": "#f4ecd8F5",
    "button.color": "#fbf6e8", "light.color": "#fbf6e8", "mid.light.color": "#e3d6b8",
    "dark.color": "#a8977a", "mid.color": "#d9caa8",
    "highlight.color": "#3348c8", "inactive.highlight.color": "#3348c8",
    "text.color": "#1e2140", "inactive.text.color": "#5d6080",
    "window.text.color": "#1e2140", "inactive.window.text.color": "#5d6080",
    "button.text.color": "#1e2140", "disabled.text.color": "#1e214074",
    "tooltip.base.color": "#fbf6e8F2", "tooltip.text.color": "#1e2140",
    "highlight.text.color": "#ffffff", "inactive.highlight.text.color": "#1e2140",
    "link.color": "#3348c8", "link.visited.color": "#9a3fb8",
}
KV_DARK = {
    "window.color": "#1b1f4bF0", "inactive.window.color": "#1b1f4bF0",
    "base.color": "#20255aF2", "inactive.base.color": "#20255aF2",
    "alt.base.color": "#2a3070F2", "inactive.alt.base.color": "#252b62F2",
    "button.color": "#3a4290", "light.color": "#343c85", "mid.light.color": "#2f3678",
    "dark.color": "#0f1230", "mid.color": "#283070",
    "highlight.color": "#f4c430", "inactive.highlight.color": "#f4c430",
    "text.color": "#f4f1e6", "inactive.text.color": "#a9abc9",
    "window.text.color": "#f4f1e6", "inactive.window.text.color": "#a9abc9",
    "button.text.color": "#f4f1e6", "disabled.text.color": "#a9abc9",
    "tooltip.base.color": "#2a3070F0", "tooltip.text.color": "#f4f1e6",
    "highlight.text.color": "#1b1f4b", "inactive.highlight.text.color": "#f4f1e6",
    "link.color": "#ffd866", "link.visited.color": "#ff9fb0",
}
SVG_LIGHT = {
    "#0860f2": "#3348c8", "#195edc": "#3348c8", "#315bef": "#3348c8", "#3484e2": "#3348c8",
    "#0852ce": "#2838a8", "#5294e2": "#5a6ee0", "#597bf2": "#5a6ee0", "#3daee9": "#5a6ee0",
    "#f5f5f5": "#efe6cf", "#f2f2f2": "#ebe1c8", "#f9f9f9": "#f4ecd8", "#f6f6f6": "#f1e8d2",
    "#f0f0f0": "#e9dec3", "#fefeff": "#fbf6e8",
}
SVG_DARK = {
    "#315bef": "#f4c430", "#195edc": "#d9a920", "#195dda": "#d9a920", "#3776e8": "#f4c430",
    "#5294e2": "#ffd866", "#3daee9": "#ffd866", "#a0b4f8": "#f4c430",
    "#2a2a2a": "#1b1f4b", "#333333": "#2a3070", "#242424": "#181c44", "#252525": "#191d46",
    "#4f4f4f": "#3a4290", "#656565": "#4650a0", "#3c3c3c": "#283070", "#202020": "#0f1230",
    "#5a5a5a": "#3e4696", "#555555": "#3a428e", "#707070": "#5058a8", "#393939": "#2a3070",
    "#2e2e2e": "#252b62", "#dfdfdf": "#eeeadb", "#dedede": "#f4f1e6",
}
SVG_TINTS = {
    "light": [("fill:#000000", "fill:#1e2a8a"), ("stop-color:#000000", "stop-color:#141c5e"),
              ("fill:#ffffff", "fill:#fbf6e8"),
              ("fill:#ffffff;opacity:0.75", "fill:#efe6cf;opacity:0.96"),
              ("fill:#fbf6e8;opacity:0.75", "fill:#efe6cf;opacity:0.96"),
              ("opacity:.55;fill:#fbf6e8", "opacity:.97;fill:#fbf6e8"),
              ("opacity:.55;display:inline;fill:#fbf6e8", "opacity:.97;display:inline;fill:#fbf6e8")],
    "dark": [("fill:#ffffff", "fill:#e8e4ff"), ("fill:#000000", "fill:#0a0c26"),
             ("stop-color:#000000", "stop-color:#0a0c26")],
}
TEXT_SWAPS = {
    "light": {"#333333": "#1e2140", "#242424": "#141633", "#666666": "#5d6080", "#343434": "#141633"},
    "dark": {"#dedede": "#f4f1e6", "#bfbfbf": "#a9abc9"},
}

# --- window decoration: stone title bars; red, gold and green buttons ---------------------------
DECOR = {
    "Light": {
        "#ffffff": "#efe6cf", "#f2f2f2": "#e9dec3",
        "#000000": "#1e2140",
        "#fe6254": "#d94a3d", "#cb4e43": "#a3352b",
        "#fdc92d": "#f4c430", "#caa124": "#b98f1c",
        "#28d33f": "#4caf50", "#20a932": "#2f7d33",
        "#cecece": "#d9caa8", "#bababa": "#a8977a",
    },
    "Dark": {
        "#242424": "#1b1f4b", "#333333": "#2a3070", "#363636": "#283070",
        "#000000": "#080a20",
        "#e9524a": "#e8604f", "#f1ae1b": "#f4c430", "#59c837": "#5fc463",
        "#5d5d5d": "#3a4290",
    },
}
DECOR_TEXT = {
    "Light": {"ActiveTextColor": "30,33,64", "InactiveTextColor": "93,96,128"},
    "Dark": {"ActiveTextColor": "244,241,230", "InactiveTextColor": "169,171,201"},
}

BLUES = ["#0860f2", "#3daee9", "#4b91f7", "#367af6", "#547fde", "#3a6cd9", "#1e92ff",
         "#93cee9", "#3daee6", "#0099e5", "#1d99f3"]
PLASMA_SWAPS = {
    "Light": {**{b: "#3348c8" for b in BLUES}, "#93cee9": "#c8d0f4",
              "#ffffff": "#f8f2e2", "#eff0f1": "#efe6cf", "#f2f2f2": "#ebe1c8", "#fcfcfc": "#fbf6e8"},
    "Dark": {**{b: "#f4c430" for b in BLUES},
             "#000000": "#10133a", "#1d1d1f": "#181c44", "#232629": "#1b1f4b", "#31363b": "#2a3070",
             "#363636": "#283070", "#dfdfdf": "#eeeadb"},
}

QML_ACCENTS = [("#008aff", "#3348c8"), ("#0a84ff", "#5a6ee0")]
TILE_LIGHT_RGB = "0.98, 0.965, 0.91"
