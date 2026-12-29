#!/usr/bin/env python3
"""kali-looks: a Dock icon's right-click menu as on a Mac.

  a running app    its windows (check mark on the one in front), its own actions (New
                   Window…), Options ▸ (Keep in Dock, Open at Login, Show in Finder),
                   Show All Windows, Hide, Quit
  not running      its own actions, Options ▸ (Remove from Dock, Open at Login, Show in
                   Finder), Open

Plasma's own entries (Pin to Task Manager, More, Configure, Show Panel Configuration,
Recent Files, Close) don't show; the divider's menu still opens the Dock's settings.
No icons in it either, as on a Mac.

  patch-dock-menu.py <macos-tahoe source tree>
Safe to run again. Runs after patch-dock-running.py.
"""
import re
import sys
from pathlib import Path

UI = "src/offline/plasmoids/org.kde.mac.tahoe.liquid.taskmanager/contents/ui"
MARK = "kali-looks: dock menu"

HELPERS = '''    // kali-looks: dock menu, as on a Mac
    readonly property url launcherUrl: get(TaskManager.AbstractTasksModel.LauncherUrlWithoutIcon)
    readonly property bool isLauncher: get(TaskManager.AbstractTasksModel.IsLauncher) === true
    readonly property bool isStartup: get(TaskManager.AbstractTasksModel.IsStartup) === true
    readonly property bool hasWindows: !isLauncher && !isStartup
    readonly property bool running: hasWindows || tasks.isRunningApp(launcherUrl)
    readonly property bool pinned: launcherUrl.toString() !== "" && !tasks.isBackgroundPin(launcherUrl)
        && Plasmoid.configuration.launchers.map(tasks.appIdOf).indexOf(tasks.appIdOf(launcherUrl)) >= 0

    function windowIndexes(): var {
        if (!hasWindows) {
            return [];
        }
        const count = get(TaskManager.AbstractTasksModel.IsGroupParent) ? tasksModel.rowCount(modelIndex) : 0;
        const list = [];
        for (let i = 0; i < count; ++i) {
            list.push(tasksModel.makeModelIndex(modelIndex.row, i));
        }
        return count > 0 ? list : [modelIndex];
    }

    function addWindows(before): void {
        const metrics = Qt.createQmlObject("import QtQuick; TextMetrics {}", menu);
        metrics.elide = Qt.ElideMiddle;
        metrics.elideWidth = LayoutMetrics.maximumContextMenuTextWidth();
        const windows = windowIndexes();
        windows.forEach(index => {
            const item = newMenuItem(menu);
            metrics.text = String(tasksModel.data(index, 0) || "").replace(/&/g, "&&");
            item.text = metrics.elidedText;
            item.checkable = true;
            item.checked = tasksModel.data(index, TaskManager.AbstractTasksModel.IsActive) === true;
            item.clicked.connect(() => tasksModel.requestActivate(index));
            menu.addMenuItem(item, before);
        });
        if (windows.length > 0) {
            menu.addMenuItem(newSeparator(menu), before);
        }
    }

'''

TAIL = '''
    // kali-looks: dock menu: Options, Show All Windows, Hide, Quit / Open
    PlasmaExtras.MenuItem {
        id: optionsMenuItem
        text: i18n("Options")
        visible: menu.launcherUrl.toString() !== "" && !menu.isStartup

        readonly property PlasmaExtras.Menu optionsMenu: PlasmaExtras.Menu {
            visualParent: optionsMenuItem.action

            PlasmaExtras.MenuItem {
                visible: menu.running
                text: i18n("Keep in Dock")
                checkable: true
                checked: menu.pinned
                onClicked: {
                    if (menu.pinned) {
                        tasksModel.requestRemoveLauncher(menu.launcherUrl);
                    } else if (tasks.isBackgroundPin(menu.launcherUrl)) {
                        tasks.keepInDock(menu.launcherUrl);
                    } else {
                        tasksModel.requestAddLauncher(menu.get(TaskManager.AbstractTasksModel.LauncherUrl));
                    }
                }
            }
            PlasmaExtras.MenuItem {
                visible: !menu.running
                text: i18n("Remove from Dock")
                onClicked: tasksModel.requestRemoveLauncher(menu.launcherUrl)
            }
            PlasmaExtras.MenuItem {
                text: i18n("Open at Login")
                checkable: true
                checked: tasks.isLoginItem(menu.launcherUrl)
                onClicked: tasks.dockAppCommand("login", menu.launcherUrl)
            }
            PlasmaExtras.MenuItem {
                text: i18n("Show in Finder")
                onClicked: tasks.dockAppCommand("show", menu.launcherUrl)
            }
        }
    }

    PlasmaExtras.MenuItem { separator: true; visible: optionsMenuItem.visible }

    PlasmaExtras.MenuItem {
        visible: menu.hasWindows
        text: i18n("Show All Windows")
        onClicked: tasks.activateWindowView(menu.get(TaskManager.AbstractTasksModel.WinIdList))
    }

    PlasmaExtras.MenuItem {
        readonly property bool allHidden: menu.hasWindows && menu.windowIndexes()
            .every(index => tasksModel.data(index, TaskManager.AbstractTasksModel.IsMinimized) === true)
        visible: menu.hasWindows
        text: allHidden ? i18n("Show") : i18n("Hide")
        onClicked: {
            const hide = !allHidden;
            menu.windowIndexes().forEach(index => {
                if ((tasksModel.data(index, TaskManager.AbstractTasksModel.IsMinimized) === true) !== hide) {
                    tasksModel.requestToggleMinimized(index);
                }
            });
        }
    }

    PlasmaExtras.MenuItem {
        visible: !menu.running && !menu.isStartup
        text: i18n("Open")
        onClicked: tasksModel.requestActivate(menu.modelIndex)
    }

    PlasmaExtras.MenuItem {
        id: quitAppItem
        visible: menu.running
        text: i18n("Quit")
        onClicked: {
            if (tasks.isRunningApp(menu.launcherUrl)) {
                tasks.quitApp(menu.launcherUrl); // the whole app, windows or not
            } else {
                tasksModel.requestClose(menu.modelIndex);
            }
        }
    }
}
'''

MAIN_NEW = '''    // kali-looks: dock menu: Open at Login and Show in Finder (looks dock-apps login | show)
    property var loginItems: []
    function isLoginItem(url: var): bool {
        return loginItems.indexOf(appIdOf(url)) >= 0;
    }
    function dockAppCommand(what: string, url: var): void {
        const id = appIdOf(url);
        if (/^[A-Za-z0-9._-]+$/.test(id)) {
            dockApps.connectSource(dockAppsProgram + what + " " + id);
        }
    }
    function quitApp(url: var): void {
'''


def must(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f"dock menu: {what} changed upstream; not patched")
    return text.replace(old, new, 1)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ui = Path(sys.argv[1]).expanduser() / UI
    menu, tasks = (ui / "ContextMenu.qml").read_text(), (ui / "main.qml").read_text()
    if MARK in menu:
        print("dock menu: already patched")
        return
    menu = must(menu, "    function show(): void {\n", HELPERS + "    function show(): void {\n", "ContextMenu.qml")
    # no recent files
    menu, n = re.subn(r"        \} else \{\n            sections\.push\(\{\n                title:  i18ndc\([^\n]*\"Recent Files\"\),\n.*?\}\);\n        \}\n",
                      "        }\n", menu, flags=re.S)
    if n != 1:
        sys.exit("dock menu: ContextMenu.qml's recent files changed upstream; not patched")
    menu = must(menu, "        sections.forEach(section => {\n", "        addWindows(startNewInstanceItem);\n        sections.forEach(section => {\n", "ContextMenu.qml")
    menu = must(menu, "                if (section.group !== \"actions\" || sections.length > 1) {",
                "                if (section.group !== \"actions\") {", "ContextMenu.qml")
    menu = must(menu, "                item.action.text = textMetrics.elidedText;\n",
                "                item.action.text = textMetrics.elidedText;\n                item.icon = \"\"; // a Dock menu has no icons\n", "ContextMenu.qml")
    menu = must(menu, '"action:inmenu", "Open New Window")\n        icon: "window-new"\n', '"action:inmenu", "Open New Window")\n', "ContextMenu.qml")
    menu = must(menu, "        visible: menu.get(TaskManager.AbstractTasksModel.CanLaunchNewInstance)\n",
                "        visible: menu.running && menu.get(TaskManager.AbstractTasksModel.CanLaunchNewInstance)\n", "ContextMenu.qml")
    # everything of Plasma's from the pin items down gives way to the Mac's
    start = menu.index("    PlasmaExtras.MenuItem {\n        id: launcherToggleAction\n")
    head = menu[:start]
    head = head.replace("!closeWindowItem.visible", "!menu.running")
    menu = head.rstrip("\n") + "\n\n    PlasmaExtras.MenuItem { separator: true }\n" + TAIL
    tasks = must(tasks, "    function quitApp(url: var): void {\n", MAIN_NEW, "main.qml")
    tasks = must(tasks, '            const ids = String(data["stdout"]).split("\\n").filter(s => s !== "");\n',
                 '            const lines = String(data["stdout"]).split("\\n").filter(s => s !== "");\n'
                 '            const ids = lines.filter(s => !s.startsWith("@login "));\n'
                 '            const login = lines.filter(s => s.startsWith("@login ")).map(s => s.slice(7));\n'
                 '            if (login.join(" ") !== tasks.loginItems.join(" ")) {\n'
                 '                tasks.loginItems = login;\n'
                 '            }\n', "main.qml")
    (ui / "ContextMenu.qml").write_text(menu)
    (ui / "main.qml").write_text(tasks)
    print("dock menu: patched (windows, Options, Show All Windows, Hide, Quit)")


if __name__ == "__main__":
    main()
