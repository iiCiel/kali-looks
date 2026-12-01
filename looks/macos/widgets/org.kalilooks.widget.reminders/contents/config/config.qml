import QtQuick
import org.kde.plasma.configuration

ConfigModel {
    ConfigCategory {
        name: i18n("Reminders")
        icon: "view-task"
        source: "ConfigGeneral.qml"
    }
    // the Tahoe widget pack's own Appearance page (copied in at install, see tahoe-finish.py)
    ConfigCategory {
        name: i18n("Appearance")
        icon: "preferences-desktop-theme"
        source: "config/ConfigAppearance.qml"
    }
}
