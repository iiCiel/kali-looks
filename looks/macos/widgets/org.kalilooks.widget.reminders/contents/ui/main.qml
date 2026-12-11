// kali-looks: the macOS Reminders widget for the Tahoe desktop.
//
// Laid out like the Mac's (small, medium and large; list icon, count and list name; a
// hollow circle you click to complete a reminder) on the same Liquid Glass card and
// colors as the Tahoe widget pack next to it (Calendar, Clock, Weather...): solid while
// the desktop is clear, glass while windows are open. It also does what a Mac widget
// can't: + (or a click under the list) adds a reminder, a click on one edits it, a
// right-click deletes it. Reminders live in ~/.local/share/kali-looks/reminders.json,
// shared by every Reminders widget on the same list.
//
// components/ and config/ come from the installed widget pack (tahoe-finish.py).
import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import QtCore
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import "components"

PlasmoidItem {
    id: root

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property string widgetSize: ["small", "medium", "large"].indexOf(Plasmoid.configuration.widgetSize) >= 0 ? Plasmoid.configuration.widgetSize : "medium"
    readonly property string listName: (Plasmoid.configuration.listName || "").trim() || "Reminders"
    readonly property var listColors: ({
        red: ["#ff3b30", "#ff453a"], orange: ["#ff9500", "#ff9f0a"], yellow: ["#ffcc00", "#ffd60a"],
        green: ["#34c759", "#30d158"], blue: ["#007aff", "#0a84ff"], purple: ["#af52de", "#bf5af2"],
        brown: ["#a2845e", "#ac8e68"], gray: ["#8e8e93", "#98989d"],
        teal: ["#2f6b5c", "#e0b25a"],     // Adventure Tale (looks/macos/adventure)
        russet: ["#b5562e", "#f0a860"],   // Seasons (looks/macos/seasons)
        royal: ["#3348c8", "#f4c430"],    // Pixel Quest (looks/macos/quest)
        plum: ["#6b4fa0", "#b79ce6"]      // Storybook's plum (looks/macos/storybook)
    })

    MacOSColors {
        id: colors
        styleMode: Plasmoid.configuration.styleMode
        autoStyle: Plasmoid.configuration.autoStyle
        appearance: Plasmoid.configuration.appearance
    }

    // --- storage --------------------------------------------------------------------
    readonly property string file: "$HOME/.local/share/kali-looks/reminders.json"
    readonly property string readCmd: "cat \"" + file + "\" 2>/dev/null; echo"
    property var store: ({ version: 1, lists: {} })
    property string lastText: ""
    property double quietUntil: 0      // ignore reads right after our own write
    property bool loaded: false
    property bool busy: false          // editing or a check-off pending: don't reload under it

    ListModel { id: items }            // the open reminders of this widget's list
    readonly property int openCount: items.count

    function list() {
        if (!store.lists) store.lists = {};
        if (!store.lists[listName]) store.lists[listName] = { items: [] };
        return store.lists[listName];
    }
    function rebuild() {
        const open = list().items.filter(r => !r.done);
        items.clear();
        for (const r of open) items.append({ uid: r.id, title: r.title });
    }
    function parse(text) {
        if (text === lastText) return;
        lastText = text;
        let s = null;
        try { s = text.trim() ? JSON.parse(text) : { version: 1, lists: {} }; } catch (e) { return; }
        if (!s || typeof s !== "object") return;
        if (!s.lists) s.lists = {};
        store = s;
        rebuild();
    }
    function save() {
        // ASCII only (\u escapes), so base64 needs no character set
        const json = JSON.stringify(store, null, 1).replace(/[\u007f-￿]/g,
            c => "\\u" + ("0000" + c.charCodeAt(0).toString(16)).slice(-4));
        lastText = "";
        quietUntil = Date.now() + 2000;
        io.connectSource("f=\"" + file + "\"; mkdir -p \"${f%/*}\" && printf %s '" + Qt.btoa(json)
                         + "' | base64 -d > \"$f.tmp\" && mv -f \"$f.tmp\" \"$f\"");
    }
    function find(uid) { return list().items.find(r => r.id === uid); }
    function add(title) {
        title = title.trim();
        if (!title) return;
        const r = { id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
                    title: title, done: false, created: Date.now() };
        list().items.push(r);
        items.append({ uid: r.id, title: r.title });
        save();
    }
    function rename(uid, title) {
        title = title.trim();
        const r = find(uid);
        if (!r) return;
        if (!title) { remove(uid); return; }
        if (r.title === title) return;
        r.title = title;
        for (let i = 0; i < items.count; ++i) if (items.get(i).uid === uid) items.setProperty(i, "title", title);
        save();
    }
    function complete(uid) {
        const r = find(uid);
        if (r) { r.done = true; r.completed = Date.now(); }
        for (let i = 0; i < items.count; ++i) if (items.get(i).uid === uid) { items.remove(i); break; }
        // completed reminders are kept 30 days, then dropped
        const cutoff = Date.now() - 30 * 24 * 3600 * 1000;
        list().items = list().items.filter(x => !x.done || (x.completed || 0) > cutoff);
        save();
    }
    function remove(uid) {
        list().items = list().items.filter(r => r.id !== uid);
        for (let i = 0; i < items.count; ++i) if (items.get(i).uid === uid) { items.remove(i); break; }
        save();
    }

    P5Support.DataSource {
        id: io
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source);
            if (source === root.readCmd) {
                root.loaded = true;
                if (!root.busy && Date.now() > root.quietUntil) root.parse(data.stdout || "");
            }
        }
    }
    Timer {
        interval: 3000; repeat: true; running: true; triggeredOnStart: true
        onTriggered: if (!root.busy || !root.loaded) io.connectSource(root.readCmd)
    }
    onListNameChanged: { lastText = ""; rebuild(); }

    // --- the right-click menu ----------------------------------------------------------
    WidgetStyle { id: kaliWidgetStyle }
    WidgetMenu {
        title: i18n("Reminders")
        current: root.widgetSize
        extra: kaliWidgetStyle.items
        onSizePicked: (s) => Plasmoid.configuration.widgetSize = s
    }

    // --- the widget ----------------------------------------------------------------------
    // Plasma snaps a desktop widget's box to its grid; the card keeps its exact size in its
    // top left corner. Sizes follow the widget pack's: a small widget is as big as the pack
    // places its own (208 px on a 1200 px-high screen), medium two of them side by side.
    fullRepresentation: Item {
        id: rep
        readonly property int unitSize: Math.min(208, Math.max(160, Math.floor(((Screen.height || 1080) - 188) / 3)))
        readonly property int gap: 16
        readonly property int cardW: root.widgetSize === "small" ? unitSize : unitSize * 2 + gap
        readonly property int cardH: root.widgetSize === "large" ? unitSize * 2 + gap : unitSize
        Layout.minimumWidth: cardW; Layout.preferredWidth: cardW; Layout.maximumWidth: cardW + 16
        Layout.minimumHeight: cardH; Layout.preferredHeight: cardH; Layout.maximumHeight: cardH + 16

        Item {
            id: card      // top left, so its edges line up with the widgets around it
            width: rep.cardW; height: rep.cardH

            // the design is in a Mac's points (small widget = 170 pt); u scales it
            readonly property real u: rep.unitSize / 170
            readonly property string size: root.widgetSize
            readonly property bool compact: size === "small"
            readonly property real padding: 16 * u
            readonly property real rowHeight: (compact ? 30 : 38) * u
            property bool adding: false

            readonly property bool faded: colors.isGlass
            readonly property color primary: colors.foreground
            readonly property color secondary: colors.musicSecondary
            readonly property color tertiary: Qt.rgba(primary.r, primary.g, primary.b, 0.3)
            readonly property color separator: faded
                ? (colors.glassIsLight ? Qt.rgba(0, 0, 0, 0.12) : Qt.rgba(1, 1, 1, 0.22))
                : (colors.isLight ? Qt.rgba(60/255, 60/255, 67/255, 0.18) : Qt.rgba(84/255, 84/255, 88/255, 0.65))
            readonly property color ring: faded ? Qt.rgba(primary.r, primary.g, primary.b, 0.75) : (colors.isLight ? "#c4c4c7" : "#8e8e93")
            readonly property color listColor: {
                const p = root.listColors[Plasmoid.configuration.listColor] || root.listColors.blue;
                return colors.isLight ? p[0] : p[1];
            }
            function tint(c) { return faded ? primary : c; }
            readonly property string textFont: "SF Pro Text"
            readonly property string roundedFont: "SF Pro Rounded"

            StyleFade { styleColors: colors }

            LiquidGlass {
                anchors.fill: parent
                radius: Plasmoid.configuration.cornerRadius
                roundness: Plasmoid.configuration.roundnessX10 / 10
                refractThickness: Plasmoid.configuration.refractThickness
                refractIOR: Plasmoid.configuration.refractIORx100 / 100
                refractScale: Plasmoid.configuration.refractScale
                tint: colors.glassTint
                tintAlpha: Plasmoid.configuration.tintAlphaPct / 100
                chromaStrength: Plasmoid.configuration.chromaStrengthPct / 100
                specStrength: Plasmoid.configuration.specStrengthPct / 100
                blurRadius: Plasmoid.configuration.blurRadiusPx
                blurAlgorithm: Plasmoid.configuration.blurAlgorithm
                realtimeRefraction: Plasmoid.configuration.realtimeRefraction
                fallbackOpacity: colors.glassFallbackOpacity
                solidMode: colors.isSolid
                solidColor: colors.solidBackground
            }

            HoverHandler { id: hover }

            // header -------------------------------------------------------------------
            ListIcon {
                id: icon
                visible: !card.compact
                u: card.u
                x: card.size === "large" ? card.width - card.padding - width : card.padding
                y: card.padding
                color: card.faded ? Qt.rgba(card.primary.r, card.primary.g, card.primary.b, 0.25) : card.listColor
                glyph: card.faded ? card.primary : "#ffffff"
            }
            Text {
                id: count
                text: root.openCount
                font.family: card.roundedFont
                font.weight: Font.Bold
                font.pixelSize: (card.compact ? 19 : 32) * card.u
                color: card.primary
                x: card.compact ? card.width - card.padding - width : card.padding
                y: card.compact ? 12 * card.u
                   : card.size === "large" ? 10 * card.u
                   : card.height - card.padding - nameLabel.height - height + 6 * card.u
            }
            Text {
                id: nameLabel
                text: root.listName
                font.family: card.textFont
                font.weight: Font.Bold
                font.pixelSize: (card.compact ? 13 : 16) * card.u
                color: card.tint(card.listColor)
                elide: Text.ElideRight
                width: card.compact ? card.width - 2 * card.padding - count.width - 30 * card.u
                       : card.size === "large" ? card.width - 3 * card.padding - icon.width
                       : list.x - card.padding - 6 * card.u
                x: card.padding
                y: card.compact ? count.y + count.baselineOffset - baselineOffset
                   : card.size === "large" ? count.y + count.height - 6 * card.u
                   : card.height - card.padding - height
            }
            // + : a new reminder (shown while the pointer is over the widget)
            AddButton {
                visible: opacity > 0
                opacity: hover.hovered || card.adding ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: 150 } }
                u: card.u
                tint: card.tint(card.listColor)
                x: card.compact ? count.x - width - 6 * card.u
                   : card.size === "large" ? icon.x - width - 10 * card.u
                   : icon.x + icon.width + 10 * card.u
                y: card.compact ? count.y + (count.height - height) / 2 : icon.y + (icon.height - height) / 2
                onClicked: list.startAdding()
            }
            Rectangle {        // the large widget's header rule
                visible: card.size === "large"
                x: card.padding; width: card.width - 2 * card.padding
                y: 86 * card.u; height: 1
                color: card.separator
            }

            // the reminders --------------------------------------------------------------
            ListView {
                id: list
                readonly property real leftEdge: card.size === "medium" ? 120 * card.u : card.padding
                x: leftEdge
                y: (card.compact ? 38 : card.size === "large" ? 90 : 3) * card.u
                width: card.width - leftEdge - (card.compact ? 12 : 12) * card.u
                // whole rows only: no half-cut reminder at the bottom (the rest scroll)
                height: Math.floor((card.height - y - (card.compact ? 6 : card.size === "large" ? 8 : 3) * card.u) / card.rowHeight) * card.rowHeight
                clip: true
                model: items
                boundsBehavior: Flickable.StopAtBounds
                interactive: contentHeight > height
                footer: newRow
                function startAdding() {
                    card.adding = true;
                    root.busy = true;
                    Qt.callLater(() => { list.positionViewAtEnd(); if (list.footerItem) list.footerItem.edit(); });
                }
                delegate: ReminderRow {
                    width: list.width
                    height: card.rowHeight
                    theme: card
                    compact: card.compact
                    label: title
                    last: index === items.count - 1 && !card.adding
                    onCompleted: root.complete(uid)
                    onRenamed: (t) => root.rename(uid, t)
                    onRemoved: root.remove(uid)
                    onBusyChanged: root.busy = busy || card.adding
                }
            }
            // clicking the empty space under the list starts a new reminder
            MouseArea {
                x: list.x
                width: list.width
                y: list.y + Math.max(0, list.contentHeight - list.contentY)
                height: Math.max(0, list.y + list.height - y)
                onClicked: list.startAdding()
            }
            Component {
                id: newRow
                ReminderRow {
                    width: list.width
                    height: card.adding ? card.rowHeight : 0
                    visible: card.adding
                    theme: card
                    compact: card.compact
                    last: true
                    isNew: true
                    onRenamed: (t) => {
                        root.add(t);
                        if (t.trim()) {      // like the Reminders app: Return starts the next one
                            Qt.callLater(() => { list.positionViewAtEnd(); edit(); });
                        } else {
                            card.adding = false; root.busy = false;
                        }
                    }
                    onCancelled: { card.adding = false; root.busy = false; }
                }
            }
            // A skin (looks/macos/storybook, adventure): its friend naps in an empty list. The
            // picture is there only while a skin is on; without it this is the Mac's "No Reminders".
            Image {
                id: napPip
                readonly property bool shown: status === Image.Ready && emptyText.visible
                    && list.height > 90 * card.u
                source: StandardPaths.writableLocation(StandardPaths.GenericDataLocation)
                    + "/kali-looks/storybook/mochi-sleep.png"
                visible: shown
                height: Math.min(64 * card.u, list.height * 0.45)
                width: height * 1.16
                fillMode: Image.PreserveAspectFit
                smooth: true; mipmap: true
                anchors.horizontalCenter: list.horizontalCenter
                anchors.bottom: emptyText.top
                anchors.bottomMargin: 6 * card.u
            }
            Text {
                id: emptyText
                visible: items.count === 0 && !card.adding && root.loaded
                text: napPip.status === Image.Ready ? i18n("Nothing here. Mochi is taking a nap.") : i18n("No Reminders")
                font.family: card.textFont
                font.pixelSize: (card.compact ? 12 : 13) * card.u
                color: card.secondary
                width: list.width - 16 * card.u
                wrapMode: Text.WordWrap
                horizontalAlignment: Text.AlignHCenter
                anchors.horizontalCenter: list.horizontalCenter
                anchors.verticalCenter: list.verticalCenter
                anchors.verticalCenterOffset: napPip.shown ? napPip.height / 2 : 0
            }
        }
    }
}
