/*
    kali-looks: the Mac's widget gallery (right-click the desktop > Edit Widgets…).

    A sheet at the bottom of the screen, as on macOS Sonoma and later: Search Widgets and
    the apps on the left, each app's widgets on the right in the sizes they come in, a
    hint and Done at the bottom. Click a widget to put it on the desktop (Plasma finds it
    a free spot near the top left), or drag it where you want it. While the gallery is
    open the desktop is in Plasma's edit mode, so widgets can be moved and removed; Done
    (or Esc) closes both. KDE's other widgets are under Other Widgets.

    Replaces KDE's side panel (explorer/WidgetExplorer.qml) in the macOS Tahoe look's own
    copy of the Plasma shell; tahoe-finish.py installs it and points views/Desktop.qml here.
*/
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.plasma5support as P5Support
import org.kde.kwindowsystem
import org.kde.plasma.private.shell
import "gallery/catalog.js" as Catalog

Item {
    id: main

    property QtObject containment
    property PlasmaCore.Dialog sidePanel

    // what Desktop.qml reads from the item it shows
    property bool draggingWidget: false
    readonly property bool preventWindowHide: true      // stays open until Done, as on a Mac
    readonly property bool outputOnly: draggingWidget
    opacity: draggingWidget ? 0.25 : 1
    signal closed()

    // a Mac's proportions: about two thirds of the screen wide, half of it high
    readonly property rect screenRect: desktop ? desktop.screenGeometry : Qt.rect(0, 0, 1920, 1080)
    width: Math.round(Math.min(screenRect.width - 160, Math.max(900, screenRect.width * 0.66)))
    // (the Loader in Desktop.qml takes its height from implicitHeight)
    implicitHeight: Math.round(Math.min(screenRect.height - 200, Math.max(480, screenRect.height * 0.56)))

    // widget sizes on the desktop (as the Reminders widget and the pack's placement)
    readonly property int unitSize: Math.min(208, Math.max(160, Math.floor((screenRect.height - 188) / 3)))
    readonly property real previewScale: 0.5
    function sizeOf(s) {
        const u = unitSize, wide = u * 2 + 16;
        return s === "S" ? Qt.size(u, u) : s === "M" ? Qt.size(wide, u) : Qt.size(wide, wide);
    }

    property string current: "all"          // an app id, "all" or "other"
    property string query: ""

    readonly property color ink: Kirigami.Theme.textColor
    readonly property color softInk: Qt.rgba(ink.r, ink.g, ink.b, 0.55)
    readonly property color hairline: Qt.rgba(ink.r, ink.g, ink.b, 0.12)
    readonly property color accent: "#007aff"

    // --- KDE's widget backend: Other Widgets, and adding them ------------------------
    Component.onCompleted: {
        if (!root.widgetExplorer) {
            root.widgetExplorer = explorerComponent.createObject(root);
        }
        root.widgetExplorer.containment = main.containment;
        search.forceActiveFocus();
        // Plasma turns on its edit mode with the widget panel; a Mac's gallery doesn't
        // shrink the desktop or outline the menu bar and Dock (widgets still move by
        // press and hold, and right-click > Remove Widget removes them)
        Qt.callLater(() => { if (main.containment && main.containment.corona) main.containment.corona.editMode = false; });
    }
    Component.onDestruction: {
        // however it closes (Done, Esc, or Plasma closing it), editing ends with it
        if (main.containment && main.containment.corona) {
            main.containment.corona.editMode = false;
        }
        if (root.widgetExplorer) {
            root.widgetExplorer.widgetsModel.searchTerm = "";
            if (!pendingUninstallTimer.running) {
                root.widgetExplorer.destroy();
                root.widgetExplorer = null;
            }
        }
    }
    Component {
        id: explorerComponent
        WidgetExplorer { onShouldClose: main.close() }
    }

    function close() {
        // Done ends editing too (there's no Exit Edit Mode button while the gallery shows)
        if (main.containment && main.containment.corona) {
            main.containment.corona.editMode = false;
        }
        main.closed();
    }
    onVisibleChanged: if (!visible) KWindowSystem.showingDesktop = false

    QQC2.Action { shortcut: "Escape"; onTriggered: search.text ? search.text = "" : main.close() }

    // --- adding: Plasma's desktop scripting places it in the first free spot ----------
    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: (source, data) => disconnectSource(source)
    }
    function add(widget, s, x, y) {
        const sz = sizeOf(s);
        x = x === undefined ? 48 : x;
        y = y === undefined ? 28 : y;
        const screen = main.containment && main.containment.screen >= 0 ? main.containment.screen : 0;
        let js = "(function(){var d=Array.from(desktops()).find(function(d){return d.screen===" + screen + "});"
            + "if(!d)return;var w=d.addWidget(\"" + widget.plugin + "\"," + x + "," + y + "," + sz.width + "," + sz.height + ");";
        if (widget.sizeKey) {
            js += "if(w){w.currentConfigGroup=[\"General\"];w.writeConfig(\"" + widget.sizeKey + "\",\""
                + ({ S: "small", M: "medium", L: "large" })[s] + "\");}";
        }
        // the new widget takes the Widget Style the others have (right-click > Widget Style)
        js += "var ours=function(v){return v.type.indexOf(\"com.jaxparrow07.macoswidgets.\")===0||v.type===\"org.kalilooks.widget.reminders\";};"
            + "var o=w&&ours(w)&&Array.from(d.widgets()).find(function(v){return v.id!=w.id&&ours(v);});"
            + "if(o){o.currentConfigGroup=[\"General\"];var a=String(o.readConfig(\"autoStyle\",true))!==\"false\",m=Number(o.readConfig(\"styleMode\",0));"
            + "w.currentConfigGroup=[\"General\"];w.writeConfig(\"autoStyle\",a);w.writeConfig(\"styleMode\",m);}";
        js += "})()";
        shell.connectSource("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '" + js + "'");
    }

    // Plasma drops a dragged widget at its own default size: take it out and put it back
    // in the same spot at the size that was dragged (the Mac drops the size you picked)
    function resizeDropped(widget, s) {
        const sz = sizeOf(s);
        const screen = main.containment && main.containment.screen >= 0 ? main.containment.screen : 0;
        const find = "var d=Array.from(desktops()).find(function(d){return d.screen===" + screen + "});if(!d)return;"
            + "var ws=d.widgets(\"" + widget.plugin + "\");if(!ws.length)return;"
            + "var w=ws.reduce(function(a,b){return Number(b.id)>Number(a.id)?b:a;});";
        dropFix.pos = "";
        dropFix.widget = widget; dropFix.size = s;
        shell.connectSource("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '(function(){" + find
            + "var g=w.geometry;print(Math.round(g.x)+\",\"+Math.round(g.y));w.remove();})()'");
    }
    QtObject {
        id: dropFix
        property var widget
        property string size
        property string pos
    }
    Connections {
        target: shell
        function onNewData(source, data) {
            if (source.indexOf("w.remove()") < 0) return;
            dropFix.pos = (data.stdout || "").trim();
            if (/^-?\d+,-?\d+$/.test(dropFix.pos)) reAdd.restart();
        }
    }
    Timer {          // once Plasma has really let go of the old one, or it'd move the new one away
        id: reAdd
        interval: 700
        onTriggered: {
            const xy = dropFix.pos.split(",");
            main.add(dropFix.widget, dropFix.size, Number(xy[0]), Number(xy[1]));
        }
    }

    // --- the sheet -------------------------------------------------------------------
    // sidebar ------------------------------------------------------------------------
    Item {
        id: sidebar
        width: 230
        anchors { left: parent.left; top: parent.top; bottom: footer.top }

        PlasmaExtras.SearchField {
            id: search
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 14 }
            placeholderText: i18n("Search Widgets")
            onTextChanged: {
                main.query = text.trim();
                if (root.widgetExplorer) root.widgetExplorer.widgetsModel.searchTerm = main.query;
            }
            Keys.onDownPressed: apps.forceActiveFocus()
        }

        ListView {
            id: apps
            anchors { left: parent.left; right: parent.right; top: search.bottom; bottom: parent.bottom
                      topMargin: 10; leftMargin: 10; rightMargin: 10; bottomMargin: 10 }
            clip: true
            spacing: 2
            model: [{ id: "all", name: i18n("All Widgets"), icon: "view-app-grid-symbolic" }]
                .concat(Catalog.apps)
                .concat([{ id: "other", name: i18n("Other Widgets"), icon: "plasma" }])
            delegate: Rectangle {
                required property var modelData
                width: apps.width
                height: 34
                radius: 8
                readonly property bool selected: main.query.length === 0 && main.current === modelData.id
                color: selected ? Qt.rgba(main.ink.r, main.ink.g, main.ink.b, 0.10)
                     : rowHover.hovered ? Qt.rgba(main.ink.r, main.ink.g, main.ink.b, 0.05) : "transparent"
                HoverHandler { id: rowHover }
                TapHandler { onTapped: { main.current = modelData.id; content.contentY = 0; } }
                Kirigami.Icon {
                    id: appIcon
                    source: modelData.icon
                    width: 24; height: 24
                    anchors { left: parent.left; leftMargin: 8; verticalCenter: parent.verticalCenter }
                }
                Text {
                    text: modelData.name
                    color: main.ink
                    font.pixelSize: 13
                    elide: Text.ElideRight
                    anchors { left: appIcon.right; leftMargin: 10; right: parent.right; rightMargin: 8
                              verticalCenter: parent.verticalCenter }
                }
            }
        }
    }
    Rectangle {
        anchors { left: sidebar.right; top: parent.top; bottom: footer.top }
        width: 1
        color: main.hairline
    }

    // the widgets ----------------------------------------------------------------------
    Flickable {
        id: content
        anchors { left: sidebar.right; leftMargin: 1; right: parent.right; top: parent.top; bottom: footer.top }
        clip: true
        contentWidth: width
        contentHeight: sections.implicitHeight + 40
        boundsBehavior: Flickable.StopAtBounds
        QQC2.ScrollBar.vertical: QQC2.ScrollBar {}

        Column {
            id: sections
            x: 28
            y: 18
            width: content.width - 56
            spacing: 22

            Repeater {
                model: Catalog.apps
                delegate: Column {
                    id: section
                    required property var modelData
                    readonly property var app: modelData
                    readonly property var shown: app.widgets.filter(w => Catalog.matches(app, w, main.query))
                    // searching looks through every app, as on a Mac
                    visible: (main.query.length > 0 || main.current === "all" || main.current === app.id) && shown.length > 0
                    width: sections.width
                    spacing: 12

                    Text {
                        text: section.app.name
                        color: main.softInk
                        font.pixelSize: 13
                        font.weight: Font.DemiBold
                    }
                    Flow {
                        width: parent.width
                        spacing: 26
                        Repeater {
                            model: section.shown
                            delegate: Row {
                                id: kind
                                required property var modelData
                                readonly property var widget: modelData
                                readonly property real rowH: Math.max(...widget.sizes.split("").map(s => main.sizeOf(s).height)) * main.previewScale
                                spacing: 22
                                Repeater {
                                    model: kind.widget.sizes.split("")
                                    delegate: WidgetTile {
                                        required property string modelData
                                        widget: kind.widget
                                        size: modelData
                                        areaHeight: kind.rowH
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // Other Widgets: KDE's own, as icons
            Column {
                visible: main.current === "other" || main.query.length > 0
                width: sections.width
                spacing: 12
                Text {
                    text: i18n("Other Widgets")
                    color: main.softInk
                    font.pixelSize: 13
                    font.weight: Font.DemiBold
                }
                Flow {
                    width: parent.width
                    spacing: 10
                    Repeater {
                        model: root.widgetExplorer ? root.widgetExplorer.widgetsModel : null
                        delegate: OtherWidgetTile {}
                    }
                }
            }
        }
    }

    // footer -------------------------------------------------------------------------------
    Item {
        id: footer
        height: 56
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        Rectangle { anchors { left: parent.left; right: parent.right; top: parent.top } height: 1; color: main.hairline }
        Text {
            anchors { left: parent.left; leftMargin: 20; verticalCenter: parent.verticalCenter }
            text: i18n("Drag a widget to place it on the desktop, or click it to add it…")
            color: main.ink
            font.pixelSize: 13
            font.weight: Font.DemiBold
        }
        Rectangle {
            id: done
            anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter }
            width: Math.max(76, doneLabel.implicitWidth + 36); height: 30
            radius: height / 2
            color: doneArea.pressed ? Qt.darker(main.accent, 1.15) : main.accent
            Text {
                id: doneLabel
                anchors.centerIn: parent
                text: i18n("Done")
                color: "white"
                font.pixelSize: 13
                font.weight: Font.DemiBold
            }
            MouseArea { id: doneArea; anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: main.close() }
        }
    }

    // --- tiles -------------------------------------------------------------------------
    component WidgetTile: Column {
        id: tile
        property var widget
        property string size
        property real areaHeight
        readonly property size real: main.sizeOf(size)
        readonly property real pw: real.width * main.previewScale
        readonly property real ph: real.height * main.previewScale
        width: Math.max(pw, 176)
        spacing: 8

        Item {
            width: tile.width
            height: tile.areaHeight
            Image {
                id: preview
                anchors.centerIn: parent
                width: tile.pw; height: tile.ph
                source: Qt.resolvedUrl("gallery/previews/" + tile.widget.preview + "-"
                                       + ({ S: "small", M: "medium", L: "large" })[tile.size] + ".png")
                sourceSize: Qt.size(tile.real.width, tile.real.height)
                smooth: true; mipmap: true
                scale: tapArea.pressed ? 0.97 : hover.hovered ? 1.04 : 1
                Behavior on scale { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }

                // drag it onto the desktop (Plasma drops it where you let go)
                Drag.dragType: Drag.Automatic
                Drag.supportedActions: Qt.MoveAction | Qt.LinkAction
                Drag.mimeData: { "text/x-plasmoidservicename": tile.widget.plugin }
                Drag.onDragStarted: main.draggingWidget = true
                Drag.onDragFinished: (action) => {
                    main.draggingWidget = false;
                    if (action !== Qt.IgnoreAction) main.resizeDropped(tile.widget, tile.size);
                }
                DragHandler {
                    id: drag
                    target: null
                    onActiveChanged: if (active) {
                        preview.grabToImage(function (result) {
                            if (!drag.active) return;
                            preview.Drag.imageSource = result.url;
                            preview.Drag.active = drag.active;
                        });
                    } else {
                        preview.Drag.active = false;
                        preview.Drag.imageSource = "";
                    }
                }
                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                TapHandler { id: tapArea; onTapped: { main.add(tile.widget, tile.size); added.restart(); } }
                // a short "added" pulse
                Rectangle {
                    anchors.fill: parent
                    radius: 18
                    color: "white"
                    opacity: 0
                    SequentialAnimation on opacity {
                        id: added
                        running: false
                        NumberAnimation { to: 0.45; duration: 90 }
                        NumberAnimation { to: 0; duration: 260 }
                    }
                }
            }
        }
        Text {
            width: tile.width
            horizontalAlignment: Text.AlignHCenter
            text: tile.widget.name
            color: main.ink
            font.pixelSize: 13
            font.weight: Font.DemiBold
            elide: Text.ElideRight
        }
        Text {
            width: tile.width
            horizontalAlignment: Text.AlignHCenter
            text: tile.widget.desc
            color: main.softInk
            font.pixelSize: 12
            wrapMode: Text.WordWrap
            maximumLineCount: 2
            elide: Text.ElideRight
        }
    }

    component OtherWidgetTile: Rectangle {
        id: other
        required property string pluginName
        required property string name
        required property var decoration
        required property bool isSupported
        visible: isSupported && Catalog.plugins.indexOf(pluginName) < 0
        width: 116; height: 104
        radius: 12
        color: otherHover.hovered ? Qt.rgba(main.ink.r, main.ink.g, main.ink.b, 0.07) : "transparent"
        HoverHandler { id: otherHover; cursorShape: Qt.PointingHandCursor }
        TapHandler { onTapped: root.widgetExplorer.addApplet(other.pluginName) }
        Kirigami.Icon {
            source: other.decoration
            width: 48; height: 48
            anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 10 }
        }
        Text {
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 6 }
            height: 34
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignTop
            text: other.name
            color: main.ink
            font.pixelSize: 12
            wrapMode: Text.WordWrap
            maximumLineCount: 2
            elide: Text.ElideRight
        }
    }
}
