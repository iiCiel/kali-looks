// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: the input menu of the macOS Tahoe menu bar. Shows the keyboard layout in use
// (EN, AR...) in the menu bar's own ink, white over the wallpaper like the other icons, and
// hides itself while there's only one layout. Click (or Alt+Shift) switches to the next one.
// Built on the menu bar button of "macOS Tahoe Shell for KDE" (Lester Cordero Murillo and
// contributors, GPL-3.0), so it matches the icons next to it.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.workspace.keyboardlayout as Keyboards
import org.kde.mac.tahoe.launcher as Native
import "../../../org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui" as Controls

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    compactRepresentation: null

    Keyboards.KeyboardLayout { id: kb }

    readonly property var layouts: kb.layoutsList || []
    readonly property var current: layouts.length > kb.layout ? layouts[kb.layout] : null
    readonly property var next: layouts.length > 1 ? layouts[(kb.layout + 1) % layouts.length] : null
    // "us" -> EN, "ara" -> AR; a name set in System Settings (Label) wins
    function tag(l) {
        if (!l) return "";
        if (l.displayName && l.displayName !== l.shortName) return l.displayName.toUpperCase();
        const map = { us: "EN", gb: "EN", ara: "AR", ar: "AR" };
        return map[l.shortName] || l.shortName.toUpperCase().slice(0, 3);
    }

    Plasmoid.status: layouts.length > 1 ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    toolTipMainText: current ? current.longName : i18n("Keyboard")
    toolTipSubText: next ? i18n("Click or press Alt+Shift for %1", next.longName) : ""

    fullRepresentation: Item {
        id: button
        visible: root.layouts.length > 1
        implicitWidth: visible ? Math.max(30, text.implicitWidth + 14) : 0
        implicitHeight: 30
        Layout.minimumWidth: implicitWidth
        Layout.maximumWidth: implicitWidth
        Layout.fillHeight: true
        Accessible.name: root.toolTipMainText
        Accessible.role: Accessible.Button

        Controls.PanelCapsule {
            pressed: pointer.pressed
            visible: pressed || pointer.containsMouse
        }
        Native.WallpaperInk {
            id: ink
            item: button
            base: Kirigami.Theme.textColor
            active: Plasmoid.location === PlasmaCore.Types.TopEdge
        }
        Text {
            id: text
            anchors.centerIn: parent
            text: root.tag(root.current)
            color: ink.foreground
            font.pixelSize: 12
            font.weight: Font.DemiBold
            font.family: "SF Pro Text"
        }
        MouseArea {
            id: pointer
            anchors.fill: parent
            hoverEnabled: true
            onPressed: kb.switchToNextLayout()
        }
    }
}
