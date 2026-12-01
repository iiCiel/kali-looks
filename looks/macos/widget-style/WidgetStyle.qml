// kali-looks: "Widget Style" in a desktop widget's right-click menu, for every widget on
// the desktop at once, as a Mac's Desktop & Dock settings do it:
//   Automatic  solid on a clear desktop, glass while a window is open (the default)
//   Solid      always solid
//   Glass      always glass
// Installed into each widget's components/ by tahoe-finish.py. Use as:
//   WidgetStyle { id: kaliWidgetStyle }
//   Plasmoid.contextualActions: [...].concat(kaliWidgetStyle.list, ...)
import QtQuick
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support

Item {
    id: style
    visible: false

    readonly property bool has: Plasmoid.configuration.styleMode !== undefined
        && Plasmoid.configuration.autoStyle !== undefined
    // 0 Automatic, 1 Solid, 2 Glass
    readonly property int current: !has ? -1
        : Plasmoid.configuration.autoStyle ? 0
        : Plasmoid.configuration.styleMode === 1 ? 1 : 2

    function pick(mode) {
        const auto = mode === 0;
        const styleMode = mode === 2 ? 0 : 1;
        Plasmoid.configuration.autoStyle = auto;
        if (!auto) Plasmoid.configuration.styleMode = styleMode;
        // the other widgets, through Plasma's desktop scripting
        const js = "desktops().forEach(function(d){d.widgets().forEach(function(w){"
            + "if(w.type.indexOf(\"com.jaxparrow07.macoswidgets.\")!==0&&w.type!==\"org.kalilooks.widget.reminders\")return;"
            + "w.currentConfigGroup=[\"General\"];w.writeConfig(\"autoStyle\"," + auto + ");"
            + (auto ? "" : "w.writeConfig(\"styleMode\"," + styleMode + ");")
            + "})})";
        runner.connectSource("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '" + js + "'");
    }

    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }

    function mark(mode) { return style.current === mode ? "checkmark" : ""; }

    readonly property PlasmaCore.Action header: PlasmaCore.Action { isSeparator: true; text: i18n("Widget Style") }
    readonly property PlasmaCore.Action automatic: PlasmaCore.Action {
        text: i18n("Automatic"); icon.name: style.mark(0); onTriggered: style.pick(0)
    }
    readonly property PlasmaCore.Action solid: PlasmaCore.Action {
        text: i18n("Solid"); icon.name: style.mark(1); onTriggered: style.pick(1)
    }
    readonly property PlasmaCore.Action glass: PlasmaCore.Action {
        text: i18n("Glass"); icon.name: style.mark(2); onTriggered: style.pick(2)
    }
    readonly property PlasmaCore.Action end: PlasmaCore.Action { isSeparator: true }

    // with a separator after it (the pack's widgets) or without (ours have one already)
    readonly property var list: has ? [header, automatic, solid, glass, end] : []
    readonly property var items: has ? [header, automatic, solid, glass] : []
}
