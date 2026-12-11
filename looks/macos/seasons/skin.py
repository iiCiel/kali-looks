"""kali-looks skin: Seasons. One little valley that follows the year: blossoms in spring,
sunflowers in summer, golden leaves in autumn, snow in winter. Cozy painted art, warm
cream paper and russet, Hazel the squirrel (or Clover the bunny) on the desktop.

The wallpaper changes with the date by itself (storybook.py --season, a daily timer)
while it's one of the valley pictures; one you pick yourself stays.
Put on the macOS Tahoe look by ../storybook/storybook.py (the shared skin machinery).
"""
import datetime
from pathlib import Path

NAME = "seasons"
TITLE = "Seasons"
PREFIX = "Seasons"
DIR = Path(__file__).resolve().parent
BLURB = "One cozy valley through the year: the wallpaper follows the season on its own"
PREVIEW = "allyear_day.jpg"

# --- wallpapers -------------------------------------------------------------------------------
WALLPAPER_PACKS = {
    "SeasonsSpring": ("spring_day.jpg", "spring_night.jpg", "Seasons: Spring Valley"),
    "SeasonsSummer": ("summer_day.jpg", "summer_night.jpg", "Seasons: Summer Valley"),
    "SeasonsAutumn": ("autumn_day.jpg", "autumn_night.jpg", "Seasons: Autumn Valley"),
    "SeasonsWinter": ("winter_day.jpg", "winter_night.jpg", "Seasons: Winter Valley"),
    "SeasonsAllYear": ("allyear_day.jpg", "allyear_night.jpg", "Seasons: All Year Round"),
}
# these follow the date; the all-year picture and anything else stays put
SEASONAL = ("SeasonsSpring", "SeasonsSummer", "SeasonsAutumn", "SeasonsWinter")


def wallpaper_now(day=None):
    m = (day or datetime.date.today()).month
    return ("SeasonsWinter", "SeasonsWinter", "SeasonsSpring", "SeasonsSpring", "SeasonsSpring",
            "SeasonsSummer", "SeasonsSummer", "SeasonsSummer", "SeasonsAutumn", "SeasonsAutumn",
            "SeasonsAutumn", "SeasonsWinter")[m - 1]


WALLPAPER = wallpaper_now()     # the one it puts up

# --- the desktop friend, splash and Reminders ---------------------------------------------------
FRIEND_ID = "org.kalilooks.seasons.friend"
FRIEND_DIR = "friend"
FRIEND_PICS = ("hazel-*.png", "clover-*.png")
SPLASH_ID = "org.kalilooks.seasons.splash"
SPLASH_PICS = ("paper.jpg", "hazel-wave.png", "hazel-sleep.png", "hazel-tea.png", "hazel-lantern.png")
EMPTY_LIST_PIC = "hazel-sleep.png"
REMINDERS_COLOR = "russet"

# --- fonts --------------------------------------------------------------------------------------
# Text: Nunito (soft and round, shared with Storybook). Titles: Lora, a warm bookish serif.
BODY_FONT, TITLE_FONT = "Nunito", "Lora"
FONT_KEYS = {
    ("General", "font"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "menuFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "toolBarFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "taskbarFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "smallestReadableFont"): "Nunito,8,-1,5,57,0,0,0,0,0",
    ("WM", "activeFont"): "Lora,11,-1,5,63,0,0,0,0,0",
}

# --- Kvantum ------------------------------------------------------------------------------------
# Light: warm cream paper, russet accent (autumn leaves). Dark: a winter night, lantern amber.
KV_LIGHT = {
    "window.color": "#f8f1e4F2", "inactive.window.color": "#f8f1e4F2",
    "base.color": "#fffaf0F5", "inactive.base.color": "#fffaf0F5",
    "alt.base.color": "#fbf4e6F5", "inactive.alt.base.color": "#fbf4e6F5",
    "button.color": "#fffaf0", "light.color": "#fffaf0", "mid.light.color": "#efe3cf",
    "dark.color": "#c9b28e", "mid.color": "#e6d6bb",
    "highlight.color": "#b5562e", "inactive.highlight.color": "#b5562e",
    "text.color": "#3b2f24", "inactive.text.color": "#7d6b58",
    "window.text.color": "#3b2f24", "inactive.window.text.color": "#7d6b58",
    "button.text.color": "#3b2f24", "disabled.text.color": "#3b2f2474",
    "tooltip.base.color": "#fffaf0F2", "tooltip.text.color": "#3b2f24",
    "highlight.text.color": "#ffffff", "inactive.highlight.text.color": "#3b2f24",
    "link.color": "#b5562e", "link.visited.color": "#8f3b52",
}
KV_DARK = {
    "window.color": "#232a33F0", "inactive.window.color": "#232a33F0",
    "base.color": "#27303aF2", "inactive.base.color": "#27303aF2",
    "alt.base.color": "#313b47F2", "inactive.alt.base.color": "#2b3440F2",
    "button.color": "#4a5666", "light.color": "#435060", "mid.light.color": "#3e4a59",
    "dark.color": "#161b22", "mid.color": "#36414e",
    "highlight.color": "#f0a860", "inactive.highlight.color": "#f0a860",
    "text.color": "#f3ebdd", "inactive.text.color": "#aaa293",
    "window.text.color": "#f3ebdd", "inactive.window.text.color": "#aaa293",
    "button.text.color": "#f3ebdd", "disabled.text.color": "#aaa293",
    "tooltip.base.color": "#313b47F0", "tooltip.text.color": "#f3ebdd",
    "highlight.text.color": "#232a33", "inactive.highlight.text.color": "#f3ebdd",
    "link.color": "#f5bd80", "link.visited.color": "#e8a0a8",
}
SVG_LIGHT = {
    "#0860f2": "#b5562e", "#195edc": "#b5562e", "#315bef": "#b5562e", "#3484e2": "#b5562e",
    "#0852ce": "#9a4524", "#5294e2": "#cf7a4f", "#597bf2": "#cf7a4f", "#3daee9": "#cf7a4f",
    "#f5f5f5": "#f8f1e4", "#f2f2f2": "#f3eadb", "#f9f9f9": "#fbf4e6", "#f6f6f6": "#f9f2e6",
    "#f0f0f0": "#f1e7d6", "#fefeff": "#fffaf0",
}
SVG_DARK = {
    "#315bef": "#f0a860", "#195edc": "#d98f4c", "#195dda": "#d98f4c", "#3776e8": "#f0a860",
    "#5294e2": "#f5bd80", "#3daee9": "#f5bd80", "#a0b4f8": "#f0a860",
    "#2a2a2a": "#232a33", "#333333": "#313b47", "#242424": "#1f252d", "#252525": "#20262e",
    "#4f4f4f": "#4a5666", "#656565": "#566375", "#3c3c3c": "#36414e", "#202020": "#161b22",
    "#5a5a5a": "#4e5a6a", "#555555": "#4a5565", "#707070": "#64707f", "#393939": "#313b47",
    "#2e2e2e": "#2b3440", "#dfdfdf": "#efe6d6", "#dedede": "#f3ebdd",
}
SVG_TINTS = {
    "light": [("fill:#000000", "fill:#7a3a1c"), ("stop-color:#000000", "stop-color:#4e2612"),
              ("fill:#ffffff", "fill:#fffaf0"),
              ("fill:#ffffff;opacity:0.75", "fill:#f8f1e4;opacity:0.96"),
              ("fill:#fffaf0;opacity:0.75", "fill:#f8f1e4;opacity:0.96"),
              ("opacity:.55;fill:#fffaf0", "opacity:.97;fill:#fffaf0"),
              ("opacity:.55;display:inline;fill:#fffaf0", "opacity:.97;display:inline;fill:#fffaf0")],
    "dark": [("fill:#ffffff", "fill:#f3e6d0"), ("fill:#000000", "fill:#11151b"),
             ("stop-color:#000000", "stop-color:#11151b")],
}
TEXT_SWAPS = {
    "light": {"#333333": "#3b2f24", "#242424": "#2e241b", "#666666": "#7d6b58", "#343434": "#2e241b"},
    "dark": {"#dedede": "#f3ebdd", "#bfbfbf": "#aaa293"},
}

# --- window decoration: cream title bars; berry, amber and moss buttons ------------------------
DECOR = {
    "Light": {
        "#ffffff": "#f8f1e4", "#f2f2f2": "#f1e7d6",
        "#000000": "#3b2f24",
        "#fe6254": "#d9705a", "#cb4e43": "#a84a36",
        "#fdc92d": "#e8b04a", "#caa124": "#b5852e",
        "#28d33f": "#7aa65a", "#20a932": "#557d3c",
        "#cecece": "#e6d6bb", "#bababa": "#c9b28e",
    },
    "Dark": {
        "#242424": "#232a33", "#333333": "#313b47", "#363636": "#36414e",
        "#000000": "#0e1217",
        "#e9524a": "#e08a74", "#f1ae1b": "#f0a860", "#59c837": "#93bf74",
        "#5d5d5d": "#4a5666",
    },
}
DECOR_TEXT = {
    "Light": {"ActiveTextColor": "59,47,36", "InactiveTextColor": "125,107,88"},
    "Dark": {"ActiveTextColor": "243,235,221", "InactiveTextColor": "170,162,147"},
}

BLUES = ["#0860f2", "#3daee9", "#4b91f7", "#367af6", "#547fde", "#3a6cd9", "#1e92ff",
         "#93cee9", "#3daee6", "#0099e5", "#1d99f3"]
PLASMA_SWAPS = {
    "Light": {**{b: "#b5562e" for b in BLUES}, "#93cee9": "#f0cdb8",
              "#ffffff": "#fdf7ec", "#eff0f1": "#f8f1e4", "#f2f2f2": "#f3eadb", "#fcfcfc": "#fffaf0"},
    "Dark": {**{b: "#f0a860" for b in BLUES},
             "#000000": "#151a20", "#1d1d1f": "#1f252d", "#232629": "#232a33", "#31363b": "#313b47",
             "#363636": "#36414e", "#dfdfdf": "#efe6d6"},
}

QML_ACCENTS = [("#008aff", "#b5562e"), ("#0a84ff", "#cf7a4f")]
TILE_LIGHT_RGB = "1, 0.98, 0.94"
