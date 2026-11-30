#!/usr/bin/env python3
"""kali-looks: a "My Apps" folder in the app menu and Launchpad, for the apps you added.

Kali's menu files its hundreds of tools in sixteen numbered folders, and the apps you
installed yourself get lost among them. This adds a "My Apps" folder holding just
those (the list below; apps that aren't installed are left out by the menu itself).
It copies Kali's own menu layout into this look's config tree with the folder added,
so it runs before every Tahoe session to pick up Kali menu updates. It also adds the
menu entries some of these apps don't make themselves. Safe to run again.

  my-apps-menu.py <look config tree>

To change what's in My Apps, edit MY_APPS (desktop file names) and log in again.
"""
import re
import sys
from pathlib import Path

MY_APPS = [
    # apps and browsers
    "com.anthropic.Claude.desktop", "google-chrome.desktop", "discord.desktop",
    "codex-desktop.desktop", "steam.desktop", "start-tor-browser.desktop",
    "blender.desktop", "virt-manager.desktop", "mpv.desktop",
    "command-center.desktop", "Wallpaper Engine.desktop",
    # Office (LinOffice) and kali-looks' own tools
    "excel.desktop", "word.desktop", "powerpoint.desktop", "outlook.desktop",
    "onenote.desktop", "linoffice.desktop", "kali-looks-switch.desktop",
    "org.kde.mac-tahoe-liquid-kde.settings.desktop",
    # KDE apps and disk tools
    "org.kde.dolphin.desktop", "org.kde.konsole.desktop", "org.kde.kate.desktop",
    "org.kde.okular.desktop", "org.kde.gwenview.desktop", "org.kde.spectacle.desktop",
    "org.kde.kcalc.desktop", "org.kde.ark.desktop", "kdesystemsettings.desktop",
    "org.kde.plasma-systemmonitor.desktop", "org.kde.partitionmanager.desktop",
    "org.gnome.baobab.desktop", "qdirstat.desktop",
]

KALI_MENU = Path("/etc/xdg/menus/applications-merged/kali-applications.menu")
HOME = Path.home()
APPS = HOME / ".local/share/applications"
DIRECTORY = HOME / ".local/share/desktop-directories/my-apps.directory"


def write_if_changed(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text() == text:
        return False
    path.write_text(text)
    return True


def build_menu(kali):
    # first in Kali's top-level Layout, so menus that keep the layout list it first
    kali, n = re.subn(r"(<Menu>\s*<Name>Applications</Name>\s*<Layout>\n)",
                      r"\1    <Menuname>My Apps</Menuname>\n", kali, count=1)
    if not n:
        raise SystemExit("my apps: Kali's menu layout changed; not added")
    block = ("  <Menu>\n    <Name>My Apps</Name>\n    <Directory>my-apps.directory</Directory>\n"
             "    <Include>\n"
             + "".join(f"      <Filename>{a}</Filename>\n" for a in MY_APPS)
             + "    </Include>\n  </Menu>\n")
    end = kali.rstrip().rfind("</Menu>")
    return kali[:end] + block + kali[end:]


def blender_entry():
    # Blender's download (~/Applications/blender/<version>) brings no menu entry
    if any((d / "blender.desktop").exists() for d in (APPS, Path("/usr/share/applications"))):
        return None
    builds = sorted(HOME.glob("Applications/blender/blender-*/blender"))
    if not builds:
        return None
    b = builds[-1]
    return ("[Desktop Entry]\nType=Application\nName=Blender\n"
            "Comment=3D modeling, animation and rendering\n"
            f"Exec={b} %f\nIcon={b.parent / 'blender.svg'}\nTerminal=false\n"
            "Categories=Graphics;3DGraphics;\nMimeType=application/x-blender;\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cfg = Path(sys.argv[1]).expanduser()
    if not KALI_MENU.exists():
        sys.exit(f"my apps: {KALI_MENU} is missing (kali-menu not installed?)")
    done = []
    menu = build_menu(KALI_MENU.read_text())
    if write_if_changed(cfg / "menus/applications-merged/kali-applications.menu", menu):
        done.append("menu")
    if write_if_changed(DIRECTORY, "[Desktop Entry]\nType=Directory\nName=My Apps\nIcon=favorites\n"):
        done.append("folder")
    b = blender_entry()
    if b and write_if_changed(APPS / "blender.desktop", b):
        done.append("Blender entry")
    # LinOffice's launcher comes with an empty icon
    lo = APPS / "linoffice.desktop"
    if lo.exists():
        s = lo.read_text()
        fixed = re.sub(r"(?m)^Icon=\s*$", "Icon=applications-office", s)
        if fixed != s:
            lo.write_text(fixed)
            done.append("LinOffice icon")
    print("my apps: " + (", ".join(done) + " updated" if done else "up to date"))


if __name__ == "__main__":
    main()
