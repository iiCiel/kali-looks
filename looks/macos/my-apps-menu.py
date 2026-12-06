#!/usr/bin/env python3
"""kali-looks: a "My Apps" folder in the app menu and Launchpad, for the apps you added.

Kali's menu files its hundreds of tools in sixteen numbered folders, and the apps you
installed yourself get lost among them. This adds a "My Apps" folder holding just
those: the list below, plus every app installed after the folder was first made (apt,
a .deb, Flatpak, or a launcher an app puts in ~/.local/share/applications). Apps that
aren't installed are left out by the menu itself.
It copies Kali's own menu layout into this look's config tree with the folder added,
so it runs before every Tahoe session to pick up Kali menu updates, and again whenever
an app is installed or removed (kali-looks-tahoe-myapps.path). It also adds the menu
entries some of these apps don't make themselves. Safe to run again.

  my-apps-menu.py <look config tree>
  my-apps-menu.py --live <look config tree>   (also refreshes the running menu)

The apps already there the first time are noted in BASELINE and aren't added on their
own; to put one of those in My Apps, add it to MY_APPS (desktop file names).
"""
import os
import re
import subprocess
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
    # pen apps from extras/tablet (installed before the My Apps baseline was taken)
    "com.github.flxzt.rnote.desktop", "com.github.xournalpp.xournalpp.desktop",
    "org.kde.krita.desktop",
]

KALI_MENU = Path("/etc/xdg/menus/applications-merged/kali-applications.menu")
HOME = Path.home()
APPS = HOME / ".local/share/applications"
DIRECTORY = HOME / ".local/share/desktop-directories/my-apps.directory"
BASELINE = HOME / ".local/share/kali-looks/my-apps-baseline.txt"


def write_if_changed(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text() == text:
        return False
    path.write_text(text)
    return True


def app_dirs():
    """Where menu entries come from, in the menu's own order (first one wins)."""
    data_home = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
    dirs = [data_home] + [Path(d) for d in
                          (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":") if d]
    for d in (HOME / ".local/share/flatpak/exports/share", Path("/var/lib/flatpak/exports/share"),
              Path("/usr/local/share"), Path("/usr/share")):
        if d not in dirs:
            dirs.append(d)
    return [d / "applications" for d in dirs]


def entry_keys(path):
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return None
    m = re.search(r"(?ms)^\[Desktop Entry\][^\n]*\n(.*?)(?=^\[|\Z)", text)
    if not m:
        return None
    return dict(re.findall(r"(?m)^([A-Za-z0-9-]+)\s*=\s*(.*?)\s*$", m.group(1)))


def shown(keys):
    if not keys or keys.get("Type") != "Application":
        return False
    if keys.get("NoDisplay", "").lower() == "true" or keys.get("Hidden", "").lower() == "true":
        return False
    only = [s for s in keys.get("OnlyShowIn", "").split(";") if s]
    return (not only or "KDE" in only) and "KDE" not in keys.get("NotShowIn", "").split(";")


def menu_apps():
    """{desktop file name: path} for every app the menu shows."""
    apps = {}
    for d in app_dirs():
        try:
            files = sorted(d.glob("*.desktop"))
        except OSError:
            continue
        for f in files:
            if f.name not in apps:
                apps[f.name] = f
    return {n: f for n, f in apps.items() if shown(entry_keys(f))}


def package_owners():
    """{/usr/.../applications/x.desktop: package} from dpkg's file lists."""
    owners = {}
    for lst in Path("/var/lib/dpkg/info").glob("*.list"):
        pkg = lst.name[:-5].split(":")[0]
        try:
            for line in lst.read_text(errors="replace").splitlines():
                if "/applications/" in line and line.endswith(".desktop"):
                    owners[line] = pkg
        except OSError:
            pass
    return owners


def installed_by_you(new):
    """Of the apps that turned up since the baseline, the ones you installed. A package's
    app counts when you asked for the package (apt marks it manual); apps that arrive
    with updates or as another package's dependency don't. Kali's tool launchers name
    their package in X-Kali-Package. Flatpaks and launchers in your home always count."""
    if not new:
        return []
    r = subprocess.run(["apt-mark", "showmanual"], capture_output=True, text=True)
    manual = {p.split(":")[0] for p in r.stdout.split()} if r.returncode == 0 else None
    owners = package_owners()
    yours = []
    for name, path in new.items():
        if not str(path).startswith(("/usr/", "/opt/")):
            yours.append(name)
            continue
        pkg = owners.get(str(path)) or (entry_keys(path) or {}).get("X-Kali-Package")
        if pkg is None or manual is None or pkg in manual:
            yours.append(name)
    return sorted(yours)


def auto_apps():
    """Apps installed since My Apps was first made. The first run notes what's already
    there in BASELINE and adds none of it."""
    apps = menu_apps()
    if not BASELINE.exists():
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text("# kali-looks My Apps: apps already installed when the folder was made.\n"
                            "# Apps not listed here are added to My Apps when you install them.\n"
                            + "".join(n + "\n" for n in sorted(apps)))
        return []
    known = {l.strip() for l in BASELINE.read_text().splitlines() if l.strip() and not l.startswith("#")}
    return installed_by_you({n: p for n, p in apps.items() if n not in known and n not in MY_APPS})


def xml(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_menu(kali, apps):
    # first in Kali's top-level Layout, so menus that keep the layout list it first
    kali, n = re.subn(r"(<Menu>\s*<Name>Applications</Name>\s*<Layout>\n)",
                      r"\1    <Menuname>My Apps</Menuname>\n", kali, count=1)
    if not n:
        raise SystemExit("my apps: Kali's menu layout changed; not added")
    block = ("  <Menu>\n    <Name>My Apps</Name>\n    <Directory>my-apps.directory</Directory>\n"
             "    <Include>\n"
             + "".join(f"      <Filename>{xml(a)}</Filename>\n" for a in apps)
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


def watcher(cfg):
    """Builds My Apps again whenever an app is installed or removed. The unit lives in
    this look's own config, so it only runs in the Tahoe session, and it's a path watch:
    nothing keeps running."""
    unit_dir = cfg / "systemd/user"
    dirs = [HOME / ".local/share/applications", HOME / ".local/share/flatpak/exports/share/applications",
            Path("/var/lib/flatpak/exports/share/applications"), Path("/usr/local/share/applications"),
            Path("/usr/share/applications")]
    path_unit = ("[Unit]\nDescription=kali-looks: new apps go in My Apps\n\n[Path]\n"
                 + "".join(f"PathChanged={d}\n" for d in dirs)
                 + "Unit=kali-looks-tahoe-myapps.service\n\n[Install]\nWantedBy=default.target\n")
    service = ("[Unit]\nDescription=kali-looks: My Apps folder\n\n[Service]\nType=oneshot\n"
               # an install drops several files; wait for the last one
               "ExecStartPre=/bin/sleep 3\n"
               f"ExecStart=/usr/bin/python3 {Path(__file__).resolve()} --live {cfg}\n")
    changed = write_if_changed(unit_dir / "kali-looks-tahoe-myapps.path", path_unit)
    changed |= write_if_changed(unit_dir / "kali-looks-tahoe-myapps.service", service)
    link = unit_dir / "default.target.wants/kali-looks-tahoe-myapps.path"
    if not link.is_symlink():
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to("../kali-looks-tahoe-myapps.path")
        changed = True
    return changed


def main():
    live = sys.argv[1:2] == ["--live"]
    args = sys.argv[2:] if live else sys.argv[1:]
    if len(args) != 1:
        sys.exit(__doc__)
    cfg = Path(args[0]).expanduser()
    if not KALI_MENU.exists():
        sys.exit(f"my apps: {KALI_MENU} is missing (kali-menu not installed?)")
    done = []
    auto = auto_apps()
    menu = build_menu(KALI_MENU.read_text(), MY_APPS + auto)
    if write_if_changed(cfg / "menus/applications-merged/kali-applications.menu", menu):
        done.append("menu" + (f" (+ {', '.join(auto)})" if auto else ""))
    if not live and watcher(cfg):
        done.append("watcher")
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
    if live and done:
        # the running menu and Launchpad read KDE's app cache; build it again now
        subprocess.run(["kbuildsycoca6"], capture_output=True, check=False)
    print("my apps: " + (", ".join(done) + " updated" if done else "up to date"))


if __name__ == "__main__":
    main()
