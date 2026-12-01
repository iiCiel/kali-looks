// kali-looks: a desktop widget's right-click menu, in a Mac's order:
//   Edit "Name"…  |  ✓ Small / Medium / Large  |  [extra]  |  Edit Widgets…  Remove Widget
// (Plasma's own Configure, Remove and Enter Edit Mode items are hidden: Edit Widgets…
// opens the widget gallery and lets you move widgets, as on a Mac.)
import QtQuick
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

QtObject {
    id: menu

    property string title: ""
    property var sizes: ["small", "medium", "large"]
    property string current: "small"
    property bool configurable: true
    property var extra: []
    signal sizePicked(string size)

    function sizeIcon(s) { return menu.current === s ? "checkmark" : ""; }

    property list<QtObject> actions: [
        PlasmaCore.Action {
            text: i18n("Edit “%1”…", menu.title)
            visible: menu.configurable
            onTriggered: Plasmoid.internalAction("configure")?.trigger()
        },
        PlasmaCore.Action { isSeparator: true; visible: menu.configurable },
        PlasmaCore.Action {
            text: i18n("Small"); icon.name: menu.sizeIcon("small")
            visible: menu.sizes.indexOf("small") >= 0
            onTriggered: menu.sizePicked("small")
        },
        PlasmaCore.Action {
            text: i18n("Medium"); icon.name: menu.sizeIcon("medium")
            visible: menu.sizes.indexOf("medium") >= 0
            onTriggered: menu.sizePicked("medium")
        },
        PlasmaCore.Action {
            text: i18n("Large"); icon.name: menu.sizeIcon("large")
            visible: menu.sizes.indexOf("large") >= 0
            onTriggered: menu.sizePicked("large")
        },
        PlasmaCore.Action { isSeparator: true },
        PlasmaCore.Action {
            text: i18n("Edit Widgets…")
            onTriggered: Plasmoid.containment?.internalAction("add widgets")?.trigger()
        },
        PlasmaCore.Action {
            text: i18n("Remove Widget")
            onTriggered: Plasmoid.internalAction("remove")?.trigger()
        }
    ]

    Component.onCompleted: {
        // extra (Widget Style) goes after the sizes
        const all = Array.from(menu.actions);
        Plasmoid.contextualActions = all.slice(0, 5).concat(menu.extra, all.slice(5));
        for (const name of ["configure", "remove"]) {
            const a = Plasmoid.internalAction(name);
            if (a) a.visible = false;
        }
        const edit = Plasmoid.containment ? Plasmoid.containment.internalAction("edit mode") : null;
        if (edit) edit.visible = false;
    }
}
