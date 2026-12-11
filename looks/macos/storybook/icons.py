"""kali-looks skins: a skin's icon theme.

Builds ~/.local/share/icons/<PREFIX>-Icons (and -dark), e.g. Storybook-Icons, from the
skin's art/icons/*.png: every folder, file-type, drive and settings icon name the Tahoe icon
theme has gets the picture that fits it; anything without one falls through to Tahoe's own
icons (Inherits). Every skin draws the same set of pictures (same file names).
"""
import hashlib
import re
import shutil
import subprocess
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
ICONS = HOME / ".local/share/icons"
SKIN_NAMES = ("storybook", "adventure", "seasons", "quest")
SIZES = (16, 22, 24, 32, 48, 64, 96, 128, 256)


def parents(S):
    return {f"{S.PREFIX}-Icons": "MacTahoeLiquidKde-Icons", f"{S.PREFIX}-Icons-dark": "MacTahoeLiquidKde-Icons-dark"}


def stamp(S):
    return f".kali-looks-{S.NAME}"

# --- which picture each icon name gets -------------------------------------------------------
PLACES = [  # (regex on the name, picture); first match wins
    (r"trash.*full|user-trash-full", "trash-full"),
    (r"trash|emptytrash|edittrash", "trash-empty"),
    (r"home", "folder-home"),
    (r"desktop", "folder-desktop"),
    (r"download", "folder-download"),
    (r"music|sound|podcast|audio", "folder-music"),
    (r"video|movie|videocamera", "folder-videos"),
    (r"picture|image|photo|camera|paint|drawing|design|comic", "folder-pictures"),
    (r"document|text|txt|notes|book|templates|print|sign", "folder-documents"),
    (r"network|remote|cloud|share|gdrive|dropbox|onedrive|owncloud|nfs|smb|ftp|ssh|visiting|workgroup", "folder-network"),
    (r"open|drag-accept", "folder-open"),
    (r"^folder|^user-|_folder|folder_|-folder|^inode-directory", "folder"),
]
MIMES = [
    (r"directory", "folder"),
    (r"image|jpe?g|png|gif|svg|bmp|tiff?|psd|photoshop|ico$|webp|xcf|raw|illustrator|drawing", "file-image"),
    (r"audio|music|mp3|ogg|flac|wav|sound|playlist|midi|shorten", "file-audio"),
    (r"video|mp4|mkv|avi|webm|movie|mxf|flash|mpeg|quicktime|matroska", "file-video"),
    (r"pdf|epub|postscript|djvu|ebook|mobipocket", "file-pdf"),
    (r"zip|tar|rar|7z|gzip|bzip|xz|compress|archive|cpio|lzma|zst|deb$|-deb|rpm|package|apk|jar|iso|cab|lzip|lha|arj|ace|squashfs", "file-archive"),
    (r"spreadsheet|excel|calc|csv|xls|ods|numbers|table", "file-sheet"),
    (r"presentation|powerpoint|ppt|odp|impress|keynote|slides", "file-slides"),
    (r"script|source|code|java|python|javascript|json|xml|html|css|php|c\+\+|x-c$|-x-c-|csrc|chdr|ruby|perl|rust|golang|shell|makefile|sql|yaml|toml|diff|patch|typescript|kotlin|swift|lua|haskell|scala|vala|go$|cmake|qml", "file-code"),
    (r"executable|x-exec|binary|sharedlib|appimage|msix|appx|x-ms-dos|install|software|desktop|octet|object", "file-exec"),
    (r"text|document|word|rtf|markdown|odt|plain|note|readme|tex|wordprocessing|abiword|log|info", "file-text"),
    (r"unknown|blank|empty", "file-unknown"),
]
DEVICES = [
    (r"^drive-|^media-|harddisk|usb|removable", "drive"),
]
# names apps, the Dock and System Settings ask for
NAMED = {
    "app-finder": ["SKIN-dock-files", "org.kde.dolphin", "system-file-manager", "dolphin", "file-manager", "finder", "nautilus", "org.gnome.Nautilus", "thunar", "org.xfce.thunar", "pcmanfm"],
    "app-settings": ["SKIN-dock-settings", "preferences-system", "systemsettings", "org.kde.systemsettings", "preferences-desktop", "gnome-control-center", "xfce4-settings-manager", "system-settings", "preferences-other"],
    "app-terminal": ["utilities-terminal", "org.kde.konsole", "konsole", "terminal", "xterm", "org.xfce.terminal", "gnome-terminal", "org.gnome.Terminal", "kitty", "Alacritty", "qterminal"],
    "app-notes": ["SKIN-dock-notes", "accessories-text-editor", "org.kde.kate", "kate", "kwrite", "org.kde.kwrite", "gedit", "org.gnome.gedit", "mousepad", "org.xfce.mousepad", "text-editor", "org.gnome.TextEditor", "featherpad", "obsidian", "md.obsidian.Obsidian"],
    "app-launchpad": ["SKIN-launchpad"],
    "role-photos": ["SKIN-dock-photos", "org.kde.gwenview", "gwenview", "shotwell", "gnome-photos", "org.gnome.Loupe", "eog", "ristretto", "org.xfce.ristretto", "image-viewer", "multimedia-photo-viewer"],
    "role-music": ["SKIN-dock-music", "org.kde.elisa", "elisa", "rhythmbox", "org.gnome.Rhythmbox3", "audacious", "strawberry", "multimedia-audio-player"],
    "role-calendar": ["SKIN-dock-calendar", "org.kde.merkuro.calendar", "korganizer", "org.kde.korganizer", "office-calendar", "org.gnome.Calendar"],
    "role-mail": ["SKIN-dock-mail", "thunderbird", "org.mozilla.Thunderbird", "internet-mail", "kmail", "org.kde.kmail2", "evolution", "mail-client"],
    "role-store": ["SKIN-dock-store", "plasmadiscover", "org.kde.discover", "system-software-center", "org.gnome.Software"],
    "role-video": ["SKIN-dock-video", "mpv", "io.mpv.Mpv", "vlc", "org.videolan.VLC", "haruna", "org.kde.haruna", "smplayer", "totem", "multimedia-video-player", "celluloid"],
    "app-download": ["kget", "org.kde.kget", "transmission", "qbittorrent", "system-software-install", "org.kde.discover", "plasmadiscover"],
    "set-wallpaper": ["preferences-desktop-wallpaper", "preferences-desktop-desktop-wallpaper", "cs-backgrounds", "preferences-desktop-plasma"],
    "set-colors": ["preferences-desktop-color", "preferences-desktop-display-color", "cs-color", "kcolorchooser", "org.kde.kcolorchooser", "preferences-color"],
    "set-fonts": ["preferences-desktop-font", "preferences-desktop-font-installer", "applications-fonts", "cs-fonts", "font", "kfontview", "org.kde.kfontview"],
    "set-notify": ["preferences-desktop-notification", "preferences-desktop-notification-bell", "cs-notifications", "notifications", "preferences-system-notifications"],
    "set-windows": ["preferences-system-windows", "preferences-system-windows-actions", "preferences-system-windows-behavior", "preferences-system-windows-move", "preferences-system-windows-effect", "preferences-desktop-virtual", "preferences-system-tabbox", "preferences-desktop-effects", "cs-windows", "preferences-system-windows-effect-blur", "preferences-desktop-theme-windowdecorations", "preferences-system-windows-rules", "window-manager"],
    "set-display": ["preferences-desktop-display", "preferences-desktop-display-randr", "video-display", "cs-display", "display", "preferences-desktop-display-nightcolor", "preferences-desktop-screensaver", "preferences-desktop-gaming"],
    "set-network": ["preferences-system-network", "preferences-system-network-proxy", "preferences-system-network-connection", "network-wireless", "preferences-system-network-wireless", "cs-network", "networkmanager", "preferences-web-browser-shortcuts", "network-defaultroute"],
    "set-sound": ["preferences-desktop-sound", "audio-card", "multimedia-volume-control", "cs-sound", "preferences-desktop-multimedia", "audio-speakers", "pavucontrol", "org.pulseaudio.pavucontrol", "kmix"],
    "set-power": ["preferences-system-power", "preferences-system-power-management", "cs-power", "gnome-power-manager", "battery", "xfce4-power-manager-settings", "org.xfce.powermanager"],
    "set-keyboard": ["preferences-desktop-keyboard", "preferences-desktop-keyboard-shortcut", "preferences-desktop-keyboard-shortcuts", "input-keyboard", "cs-keyboard", "preferences-desktop-virtual-keyboard"],
    "set-mouse": ["preferences-desktop-mouse", "input-mouse", "input-touchpad", "preferences-desktop-touchpad", "cs-mouse", "input-tablet", "preferences-desktop-tablet", "input-touchscreen", "preferences-desktop-touchscreen", "preferences-desktop-cursors", "preferences-cursors"],
    "set-users": ["preferences-system-users", "system-users", "user-identity", "cs-user-accounts", "preferences-desktop-user", "preferences-desktop-user-password", "preferences-system-login", "system-config-users"],
    "set-language": ["preferences-desktop-locale", "config-language", "cs-language", "cs-region", "preferences-system-time", "preferences-desktop-time", "applications-education-language", "preferences-desktop-feedback"],
    "set-bluetooth": ["preferences-system-bluetooth", "preferences-bluetooth", "cs-bluetooth", "bluedevil", "blueman", "network-bluetooth", "preferences-system-bluetooth-battery"],
    "set-printer": ["printer", "preferences-devices-printer", "cs-printer", "printer-network", "system-config-printer", "preferences-print"],
    "set-search": ["preferences-system-search", "plasma-search", "krunner", "system-search", "baloo", "preferences-desktop-baloo", "org.kde.krunner"],
    "set-themes": ["preferences-desktop-theme", "preferences-desktop-theme-global", "preferences-desktop-theme-applications", "preferences-desktop-plasma-theme", "preferences-desktop-icons", "cs-themes", "preferences-system-splash", "preferences-desktop-color-scheme", "preferences-desktop-theme-applications", "preferences-desktop-emoticons", "kvantum", "preferences-desktop-filetype-association"],
    "set-about": ["help-about", "hwinfo", "preferences-system-about", "about", "documentinfo", "help-contents", "help-browser", "org.kde.kinfocenter", "kinfocenter", "preferences-desktop-accessibility", "preferences-desktop-activities", "preferences-system-session", "preferences-system-session-services", "preferences-kde-connect", "kdeconnect", "preferences-desktop-default-applications", "preferences-desktop-applications", "preferences-security", "preferences-system-privacy"],
    "drive": ["drive-harddisk", "drive-removable-media", "drive-removable-media-usb", "media-flash", "drive-harddisk-solidstate", "drive-harddisk-usb", "media-removable", "device-notifier", "partitionmanager"],
}


def parent_names(parent):
    """Every icon name in the parent theme, by the folder it sits in (places, mimes...)."""
    out = {}
    root = ICONS / parent
    if not root.is_dir():
        root = Path("/usr/share/icons") / parent
    for f in root.glob("*/*/*"):
        if f.suffix not in (".svg", ".png") or "symbolic" in f.parent.name or "symbolic" in f.name:
            continue
        ctx = f.parent.parent.name.split("@")[0]
        out.setdefault(ctx, set()).add(f.stem)
    return out


def mapping(S, parent):
    art = S.DIR / "art/icons"
    names = parent_names(parent)
    m = {}
    for ctx, rules in (("places", PLACES), ("mimes", MIMES), ("devices", DEVICES)):
        for n in sorted(names.get(ctx, ())):
            low = n.lower()
            for rx, pic in rules:
                if re.search(rx, low):
                    m[n] = pic
                    break
    # the freedesktop names every app asks for, whether the parent has them or not
    base = {
        "folder": "folder", "folder-open": "folder-open", "user-home": "folder-home", "user-desktop": "folder-desktop",
        "folder-documents": "folder-documents", "folder-download": "folder-download", "folder-downloads": "folder-download",
        "folder-music": "folder-music", "folder-pictures": "folder-pictures", "folder-videos": "folder-videos",
        "user-trash": "trash-empty", "user-trash-full": "trash-full", "folder-network": "folder-network",
        "network-workgroup": "folder-network", "folder-remote": "folder-network", "inode-directory": "folder",
        "text-plain": "file-text", "text-x-generic": "file-text", "application-pdf": "file-pdf",
        "image-x-generic": "file-image", "audio-x-generic": "file-audio", "video-x-generic": "file-video",
        "package-x-generic": "file-archive", "application-x-archive": "file-archive", "application-zip": "file-archive",
        "text-x-script": "file-code", "text-x-python": "file-code", "application-x-executable": "file-exec",
        "x-office-document": "file-text", "x-office-spreadsheet": "file-sheet", "x-office-presentation": "file-slides",
        "application-octet-stream": "file-unknown", "unknown": "file-unknown", "text-markdown": "file-text",
        "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet": "file-sheet",
        "application-vnd.openxmlformats-officedocument.presentationml.presentation": "file-slides",
        "application-vnd.openxmlformats-officedocument.wordprocessingml.document": "file-text",
    }
    m.update(base)
    for pic, ns in NAMED.items():
        for n in ns:
            # every skin's names: a running Dock still asks for the last skin's until Plasma restarts
            for skin in SKIN_NAMES if n.startswith("SKIN-") else ("",):
                m[n.replace("SKIN-", skin + "-")] = pic
    return {n: p for n, p in m.items() if (art / f"{p}.png").is_file()}


def source_hash(S):
    art = S.DIR / "art/icons"
    h = hashlib.sha1()
    for f in sorted(art.glob("*.png")):
        h.update(f.name.encode()); h.update(f.read_bytes())
    h.update((HERE / "icons.py").read_bytes())
    return h.hexdigest()


def build(S):
    """(Re)builds both themes when the pictures or this file changed. Returns True if it did."""
    art = S.DIR / "art/icons"
    if not art.is_dir():
        return False
    want = source_hash(S)
    done = all((ICONS / t / stamp(S)).is_file() and (ICONS / t / stamp(S)).read_text() == want for t in parents(S))
    if done:
        return False
    for theme, parent in parents(S).items():
        root = ICONS / theme
        shutil.rmtree(root, ignore_errors=True)
        src = root / "_pictures"
        src.mkdir(parents=True)
        pics = sorted({p.stem for p in art.glob("*.png")})
        for s in SIZES:
            d = src / str(s)
            d.mkdir()
            for p in pics:
                subprocess.run(["magick", str(art / f"{p}.png"), "-filter", "Lanczos", "-resize", f"{s}x{s}",
                                "-unsharp", "0x0.6+0.6+0" if s <= 32 else "0x0", str(d / f"{p}.png")], check=True)
        m = mapping(S, parent)
        dirs = []
        for s in SIZES:
            d = root / f"{S.NAME}/{s}"
            d.mkdir(parents=True)
            dirs.append(f"{S.NAME}/{s}")
            for name, pic in m.items():
                (d / f"{name}.png").symlink_to(f"../../_pictures/{s}/{pic}.png")
        index = [
            "[Icon Theme]", f"Name={theme}", f"Comment=kali-looks {S.TITLE}: {S.TITLE.lower()} icons over macOS Tahoe's",
            f"Inherits={parent},hicolor,breeze", "Example=folder", "DisplayDepth=32",
            "DesktopDefault=48", "DesktopSizes=16,22,32,48,64,96,128,256", "ToolbarDefault=22",
            "ToolbarSizes=16,22,32,48", "MainToolbarDefault=22", "MainToolbarSizes=16,22,32,48",
            "SmallDefault=16", "SmallSizes=16,22,32,48", "PanelDefault=48", "PanelSizes=16,22,32,48,64,96,128,256",
            "DialogDefault=32", "DialogSizes=16,22,32,48,64,128,256", "", f"Directories={','.join(dirs)}", "",
        ]
        for s in SIZES:
            index += [f"[{S.NAME}/{s}]", f"Size={s}", "Type=Fixed", ""]
        (root / "index.theme").write_text("\n".join(index))
        subprocess.run(["gtk-update-icon-cache", "-f", "-q", str(root)], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        (root / stamp(S)).write_text(want)
    return True


def remove(S):
    for theme in parents(S):
        root = ICONS / theme
        if (root / stamp(S)).is_file():
            shutil.rmtree(root, ignore_errors=True)
