#!/usr/bin/env python3
"""kali-looks: the menu bar's menus as on a real macOS 26 Tahoe.

  Apple menu        About This Mac, System Settings…, App Store, Recent Items ▸ (apps and
                    documents you used last, Clear Menu), Force Quit… (a window that lists
                    the running apps, instead of "click a window to kill it")
  the app's menu    About, Settings…, Services ▸, Hide, Hide Others, Show All, Quit
  Window            every app has it: Minimize, Zoom, Fill, Center, Move & Resize ▸,
                    Full Screen, Bring All to Front and the app's open windows
  apps with no menu of their own   File, Edit, View, Window and Help, not just Edit and View

  patch-mac-menus.py <macos-tahoe source tree>
Safe to run again. Runs after patch-finder-app-menu.py (it reuses its helpers).
"""
import sys
from pathlib import Path

DIR = "src/offline/plasmoids/org.kde.mac.tahoe.liquid.globalmenu"
MARK = "kali-looks: mac menus"

RECENTS = r'''
    // kali-looks: mac menus: Recent Items, from the same usage records KDE's own recent lists use
    {
        namespace KAStats = KActivities::Stats;
        using namespace KActivities::Stats;
        using namespace KActivities::Stats::Terms;
        auto *recent = menu->addMenu(icon("iconRecentItems", QStringLiteral("document-open-recent")), i18n("Recent Items"));
        recent->setFont(menu->font());
        auto header = [recent](const QString &text) { recent->addAction(text)->setEnabled(false); };
        // full-color icons: the theme's 16 px ones are outlines
        auto full = [](const QIcon &small) { return small.isNull() ? small : QIcon(small.pixmap(64, 64)); };
        header(i18n("Applications"));
        int apps = 0;
        const KAStats::ResultSet usedApps(UsedResources | RecentlyUsedFirst | Agent::any() | Activity::any()
                                          | Url::startsWith(QStringLiteral("applications:")) | Limit(30));
        QStringList seen;
        for (const auto &result : usedApps) {
            const QString id = result.resource().section(QLatin1Char(':'), 1);
            const KService::Ptr service = KService::serviceByStorageId(id);
            if (!service || service->noDisplay() || seen.contains(service->name())) continue;
            seen << service->name();
            const QString path = service->entryPath();
            recent->addAction(full(QIcon::fromTheme(service->icon())), service->name(), [path] {
                QProcess::startDetached(QStringLiteral("kstart"), {QStringLiteral("--application"), QFileInfo(path).completeBaseName()});
            });
            if (++apps == 10) break;
        }
        recent->addSeparator();
        header(i18n("Documents"));
        int docs = 0;
        QMimeDatabase mimes;
        const KAStats::ResultSet usedDocs(UsedResources | RecentlyUsedFirst | Agent::any() | Activity::any()
                                          | Type::files() | Url::startsWith(QStringLiteral("/")) | Limit(40));
        for (const auto &result : usedDocs) {
            const QFileInfo file(result.resource());
            if (!file.isFile() || file.fileName().startsWith(QLatin1Char('.')) || seen.contains(file.fileName())) continue;
            seen << file.fileName();
            const QString path = file.absoluteFilePath();
            QString label = file.fileName();
            recent->addAction(full(QIcon::fromTheme(mimes.mimeTypeForFile(file, QMimeDatabase::MatchExtension).iconName())),
                              label.replace(QLatin1Char('&'), QStringLiteral("&&")), [path] {
                QProcess::startDetached(QStringLiteral("xdg-open"), {path});
            });
            if (++docs == 10) break;
        }
        recent->addSeparator();
        auto *clear = recent->addAction(i18n("Clear Menu"), [] {
            KAStats::forgetResources(UsedResources | Agent::any() | Activity::any() | Url::startsWith(QStringLiteral("applications:")));
            KAStats::forgetResources(UsedResources | Agent::any() | Activity::any() | Type::files());
        });
        clear->setEnabled(apps + docs > 0);
    }
'''

APP_MENU_OLD = '''    auto* closeAction = m_windowMenu->addAction(i18n("Close %1", QString(info.value(QStringLiteral("name")).toString()).replace(QLatin1Char('&'), QStringLiteral("&&"))));
    closeAction->setEnabled(tasks->data(activeTask, TaskManager::AbstractTasksModel::IsClosable).toBool());
    connect(closeAction, &QAction::triggered, tasks, [tasks, activeTask]() {
        if (activeTask.isValid()) tasks->requestClose(activeTask);
    });
'''

APP_MENU_NEW = r'''    // kali-looks: mac menus: Settings…, Services, Hide, Hide Others, Show All, Quit
    const QString appName = QString(info.value(QStringLiteral("name")).toString()).replace(QLatin1Char('&'), QStringLiteral("&&"));
    const QString appId = activeTask.data(TaskManager::AbstractTasksModel::AppId).toString();
    m_windowMenu->addSeparator();
    if (QAction *own = appModel->settingsAction()) {
        auto *settings = m_windowMenu->addAction(i18n("Settings…"));
        settings->setShortcut(QKeySequence(Qt::CTRL | Qt::Key_Comma));
        connect(settings, &QAction::triggered, own, &QAction::trigger);
        m_windowMenu->addSeparator();
    }
    auto *services = m_windowMenu->addMenu(i18n("Services"));
    services->addAction(i18n("No Services Apply"))->setEnabled(false);
    m_windowMenu->addSeparator();
    auto forEachWindow = [tasks](const std::function<void(const QModelIndex &)> &fn) {
        for (int r = 0; r < tasks->rowCount(); ++r) {
            const QModelIndex idx = tasks->index(r, 0);
            const int children = tasks->rowCount(idx);
            for (int c = 0; c < children; ++c) fn(tasks->index(c, 0, idx));
            if (children == 0) fn(idx);
        }
    };
    auto isMine = [appId](const QModelIndex &idx) {
        return idx.data(TaskManager::AbstractTasksModel::AppId).toString() == appId;
    };
    auto setHidden = [tasks](const QModelIndex &idx, bool hidden) {
        if (idx.data(TaskManager::AbstractTasksModel::IsMinimized).toBool() != hidden
            && idx.data(TaskManager::AbstractTasksModel::IsMinimizable).toBool()) {
            tasks->requestToggleMinimized(idx);
        }
    };
    bool othersShown = false, anyHidden = false;
    forEachWindow([&](const QModelIndex &idx) {
        const bool hidden = idx.data(TaskManager::AbstractTasksModel::IsMinimized).toBool();
        anyHidden = anyHidden || hidden;
        othersShown = othersShown || (!hidden && !isMine(idx));
    });
    auto *hide = m_windowMenu->addAction(i18n("Hide %1", appName));
    connect(hide, &QAction::triggered, this, [forEachWindow, isMine, setHidden] {
        forEachWindow([&](const QModelIndex &idx) { if (isMine(idx)) setHidden(idx, true); });
    });
    auto *hideOthers = m_windowMenu->addAction(i18n("Hide Others"));
    hideOthers->setEnabled(othersShown);
    connect(hideOthers, &QAction::triggered, this, [forEachWindow, isMine, setHidden] {
        forEachWindow([&](const QModelIndex &idx) { if (!isMine(idx)) setHidden(idx, true); });
    });
    auto *showAll = m_windowMenu->addAction(i18n("Show All"));
    showAll->setEnabled(anyHidden);
    connect(showAll, &QAction::triggered, this, [forEachWindow, setHidden] {
        forEachWindow([&](const QModelIndex &idx) { setHidden(idx, false); });
    });
    m_windowMenu->addSeparator();
    auto *quit = m_windowMenu->addAction(i18n("Quit %1", appName));
    quit->setShortcut(QKeySequence(Qt::CTRL | Qt::Key_Q));
    connect(quit, &QAction::triggered, tasks, [tasks, forEachWindow, isMine] {
        // ask every window to close, so an app with unsaved work can still ask to save it
        QList<QPersistentModelIndex> mine;
        forEachWindow([&](const QModelIndex &idx) { if (isMine(idx)) mine << QPersistentModelIndex(idx); });
        for (const auto &idx : mine) if (idx.isValid()) tasks->requestClose(idx);
    });
'''

VIEW_OLD = '''            QMenu *windowView = nullptr;
            const auto viewLabel = i18n("&View").remove(QLatin1Char('&'));
            for (auto *action : m_menu->actions()) {
                const auto label = action->text().remove(QLatin1Char('&'));
                if (action->menu() && (label.compare(viewLabel, Qt::CaseInsensitive) == 0
                    || label.compare(QStringLiteral("View"), Qt::CaseInsensitive) == 0)) {
                    windowView = action->menu();
                    break;
                }
            }
            if (!windowView && m_tasksModel->activeTask().isValid()) {
                windowView = m_menu->addMenu(i18n("&View"));
                windowView->setProperty("tahoeLocalView", true);
            }
'''

VIEW_NEW = '''            // kali-looks: mac menus: the window's own actions go in a Window menu, before Help
            QMenu *windowView = nullptr;
            QAction *helpAction = nullptr;
            for (auto *action : m_menu->actions()) {
                const auto label = action->text().remove(QLatin1Char('&'));
                if (!action->menu()) continue;
                if (label.compare(QStringLiteral("Window"), Qt::CaseInsensitive) == 0) windowView = action->menu();
                if (label.compare(QStringLiteral("Help"), Qt::CaseInsensitive) == 0) helpAction = action;
            }
            if (!windowView && m_tasksModel->activeTask().isValid()) {
                windowView = new QMenu(i18n("&Window"), m_menu);
                m_menu->insertMenu(helpAction, windowView);
                windowView->setProperty("tahoeLocalView", true);
            }
            if (windowView && windowView->property("tahoeLocalView").toBool()) {
                // some apps (Firefox) name their menus a moment later: Window goes before Help then
                auto place = [this, bar = QPointer<QMenu>(m_menu), window = QPointer<QMenu>(windowView)] {
                    if (!bar || !window || bar != m_menu) return;
                    const auto entries = bar->actions();
                    for (auto *entry : entries) {
                        if (entry->text().remove(QLatin1Char('&')).compare(QStringLiteral("Help"), Qt::CaseInsensitive) != 0) continue;
                        if (entries.indexOf(window->menuAction()) > entries.indexOf(entry)) {
                            bar->insertAction(entry, window->menuAction());
                            Q_EMIT modelNeedsUpdate();
                        }
                        return;
                    }
                };
                QTimer::singleShot(150, this, place);
                QTimer::singleShot(900, this, place);
            }
'''

GENERIC_OLD = '''    auto *view = m_genericMenu->addMenu(i18n("&View"));
    view->setProperty("tahoeWindowView", true);
    refreshWindowActions(view);
'''

GENERIC_NEW = r'''    // kali-looks: mac menus: apps with no menus of their own get the standard ones
    auto *view = m_genericMenu->addMenu(i18n("&View"));
    auto *fullScreen = view->addAction(i18n("Enter Full Screen"));
    connect(view, &QMenu::aboutToShow, fullScreen, [fullScreen, target] {
        fullScreen->setText(target.data(TaskManager::AbstractTasksModel::IsFullScreen).toBool()
            ? i18n("Exit Full Screen") : i18n("Enter Full Screen"));
        fullScreen->setEnabled(target.data(TaskManager::AbstractTasksModel::IsFullScreenable).toBool());
    });
    connect(fullScreen, &QAction::triggered, this, [this, target] {
        if (target.isValid()) m_tasksModel->requestToggleFullScreen(target);
    });
    auto *window = m_genericMenu->addMenu(i18n("&Window"));
    window->setProperty("tahoeWindowView", true);
    refreshWindowActions(window);
    auto *helpMenu = m_genericMenu->addMenu(i18n("&Help"));
    const QString helpName = target.data(TaskManager::AbstractTasksModel::AppName).toString();
    connect(helpMenu->addAction(i18n("%1 Help", QString(helpName).replace(QLatin1Char('&'), QStringLiteral("&&")))),
            &QAction::triggered, this, [helpName] {
        QUrl url(QStringLiteral("https://duckduckgo.com/"));
        QUrlQuery query;
        query.addQueryItem(QStringLiteral("q"), helpName + QStringLiteral(" help"));
        url.setQuery(query);
        QProcess::startDetached(QStringLiteral("xdg-open"), {url.toString(QUrl::FullyEncoded)});
    });
'''

FILE_OLD = '''    auto *edit = m_genericMenu->addMenu(i18n("&Edit"));
    auto addShortcut ='''
FILE_NEW = '''    auto *file = m_genericMenu->addMenu(i18n("&File"));
    auto *newWindow = file->addAction(i18n("New Window"));
    newWindow->setEnabled(target.data(TaskManager::AbstractTasksModel::CanLaunchNewInstance).toBool());
    connect(newWindow, &QAction::triggered, this, [this, target] {
        if (target.isValid()) m_tasksModel->requestNewInstance(target);
    });
    file->addSeparator();
    auto *closeWindow = file->addAction(i18n("Close Window"));
    closeWindow->setEnabled(target.data(TaskManager::AbstractTasksModel::IsClosable).toBool());
    connect(closeWindow, &QAction::triggered, this, [this, target] {
        if (target.isValid()) m_tasksModel->requestClose(target);
    });
    auto *edit = m_genericMenu->addMenu(i18n("&Edit"));
    auto addShortcut ='''

WINDOW_OLD = '''    add(i18n("Close Window"), Roles::IsClosable, &TaskManager::TasksModel::requestClose);
    add(i18n("Minimize"), Roles::IsMinimizable, &TaskManager::TasksModel::requestToggleMinimized);
    add(target.data(Roles::IsMaximized).toBool() ? i18n("Restore") : i18n("Zoom"),
        Roles::IsMaximizable, &TaskManager::TasksModel::requestToggleMaximized);
    add(target.data(Roles::IsFullScreen).toBool() ? i18n("Exit Full Screen") : i18n("Enter Full Screen"),
        Roles::IsFullScreenable, &TaskManager::TasksModel::requestToggleFullScreen);
}
'''
WINDOW_NEW = r'''    // kali-looks: mac menus: a Mac's Window menu. KWin moves and tiles the window in front.
    auto own = [](QAction *action) { action->setProperty("tahoeWindowAction", true); return action; };
    auto kwin = [this, target](QMenu *into, const QString &label, const QString &shortcut) {
        auto *action = into->addAction(label);
        action->setProperty("tahoeWindowAction", true);
        action->setEnabled(target.data(Roles::IsMovable).toBool());
        connect(action, &QAction::triggered, this, [this, target, shortcut] {
            if (target.isValid()) m_tasksModel->requestActivate(target);
            QTimer::singleShot(150, qApp, [shortcut] {
                auto call = QDBusMessage::createMethodCall(QStringLiteral("org.kde.kglobalaccel"), QStringLiteral("/component/kwin"),
                    QStringLiteral("org.kde.kglobalaccel.Component"), QStringLiteral("invokeShortcut"));
                call << shortcut;
                QDBusConnection::sessionBus().asyncCall(call);
            });
        });
    };
    add(i18n("Minimize"), Roles::IsMinimizable, &TaskManager::TasksModel::requestToggleMinimized);
    add(i18n("Zoom"), Roles::IsMaximizable, &TaskManager::TasksModel::requestToggleMaximized);
    own(menu->addSeparator());
    kwin(menu, i18n("Fill"), QStringLiteral("Window Maximize"));
    kwin(menu, i18n("Center"), QStringLiteral("MoveWindowToCenter"));
    own(menu->addSeparator());
    auto *arrange = menu->addMenu(i18n("Move && Resize"));
    own(arrange->menuAction());
    arrange->addAction(i18n("Halves"))->setEnabled(false);
    kwin(arrange, i18n("Left"), QStringLiteral("Window Quick Tile Left"));
    kwin(arrange, i18n("Right"), QStringLiteral("Window Quick Tile Right"));
    kwin(arrange, i18n("Top"), QStringLiteral("Window Quick Tile Top"));
    kwin(arrange, i18n("Bottom"), QStringLiteral("Window Quick Tile Bottom"));
    arrange->addSeparator();
    arrange->addAction(i18n("Quarters"))->setEnabled(false);
    kwin(arrange, i18n("Top Left"), QStringLiteral("Window Quick Tile Top Left"));
    kwin(arrange, i18n("Top Right"), QStringLiteral("Window Quick Tile Top Right"));
    kwin(arrange, i18n("Bottom Left"), QStringLiteral("Window Quick Tile Bottom Left"));
    kwin(arrange, i18n("Bottom Right"), QStringLiteral("Window Quick Tile Bottom Right"));
    add(target.data(Roles::IsFullScreen).toBool() ? i18n("Exit Full Screen") : i18n("Enter Full Screen"),
        Roles::IsFullScreenable, &TaskManager::TasksModel::requestToggleFullScreen);
    own(menu->addSeparator());

    const QString appId = target.data(Roles::AppId).toString();
    QList<QPersistentModelIndex> windows;
    for (int r = 0; r < m_tasksModel->rowCount(); ++r) {
        const QModelIndex idx = m_tasksModel->index(r, 0);
        const int children = m_tasksModel->rowCount(idx);
        for (int c = 0; c < children; ++c) windows << QPersistentModelIndex(m_tasksModel->index(c, 0, idx));
        if (children == 0) windows << QPersistentModelIndex(idx);
    }
    windows.removeIf([&appId](const QPersistentModelIndex &idx) {
        return !idx.data(Roles::IsWindow).toBool() || idx.data(Roles::AppId).toString() != appId;
    });
    connect(own(menu->addAction(i18n("Bring All to Front"))), &QAction::triggered, this, [this, windows, target] {
        for (const auto &idx : windows) if (idx.isValid() && !idx.data(Roles::IsMinimized).toBool()) m_tasksModel->requestActivate(idx);
        if (target.isValid()) m_tasksModel->requestActivate(target);
    });
    own(menu->addSeparator());
    for (const auto &idx : std::as_const(windows)) {
        const QString title = QFontMetrics(menu->font()).elidedText(idx.data(Qt::DisplayRole).toString(), Qt::ElideMiddle, 320);
        auto *action = own(menu->addAction(QString(title).replace(QLatin1Char('&'), QStringLiteral("&&"))));
        action->setCheckable(true);
        action->setChecked(idx.data(Roles::IsActive).toBool());
        connect(action, &QAction::triggered, this, [this, idx] {
            if (idx.isValid()) m_tasksModel->requestActivate(idx);
        });
    }
}

// kali-looks: mac menus: the app's own Settings / Preferences / Configure action, for its bold menu
QAction *AppMenuModel::settingsAction() const
{
    static const QRegularExpression names(QStringLiteral("^(Settings|Preferences|Options|Configure (?!Keyboard|Shortcuts|Toolbars|Language|Notifications|Editor).+)(\\.\\.\\.|…)?$"),
                                          QRegularExpression::CaseInsensitiveOption);
    std::function<QAction *(QMenu *, int)> find = [&](QMenu *in, int depth) -> QAction * {
        for (auto *action : in->actions()) {
            const QString text = action->text().remove(QLatin1Char('&'));
            if (!action->menu() && action->isEnabled() && names.match(text).hasMatch()) return action;
        }
        if (depth == 0) return nullptr;
        for (auto *action : in->actions()) {
            if (!action->menu()) continue;
            if (auto *hit = find(action->menu(), depth - 1)) return hit;
        }
        return nullptr;
    };
    return m_menu ? find(m_menu, 1) : nullptr;
}
'''

EDITS = [
    ("appmenuapplet.cpp", '#include <KLocalizedString>\n',
     '#include <KLocalizedString>\n#include <KService>\n#include <PlasmaActivities/Stats/Cleaning>\n'
     '#include <PlasmaActivities/Stats/ResultSet>\n#include <PlasmaActivities/Stats/Terms>\n#include <QMimeDatabase>\n'),
    ("appmenuapplet.cpp", 'i18n("About This Computer"), this', 'i18n("About This Mac"), this /* kali-looks: mac menus */'),
    ("appmenuapplet.cpp", 'QStringLiteral("plasma-discover") : storeCommand', 'QStringLiteral("kali-looks-app-store") : storeCommand'),
    ("appmenuapplet.cpp", 'i18n("App Store…")', 'i18n("App Store")'),
    ("appmenuapplet.cpp",
     '''    menu->addSeparator();

    menu->addAction(icon("iconForceQuit", QStringLiteral("dialog-cancel")), i18n("Force Quit…"),
        []() { runCommand(QStringLiteral("qdbus6 org.kde.KWin /KWin slotKillWindow || xkill")); });
''',
     "    menu->addSeparator();\n" + RECENTS + '''
    menu->addSeparator();

    auto *forceQuit = menu->addAction(icon("iconForceQuit", QStringLiteral("dialog-cancel")), i18n("Force Quit…"),
        []() { runCommand(QStringLiteral("$HOME/.local/bin/kali-looks-force-quit || qdbus6 org.kde.KWin /KWin slotKillWindow")); });
    forceQuit->setShortcut(QKeySequence(Qt::ALT | Qt::META | Qt::Key_Escape));
    forceQuit->setShortcutContext(Qt::WidgetShortcut);
'''),
    ("appmenuapplet.cpp", APP_MENU_OLD, APP_MENU_NEW),
    ("appmenumodel.cpp", VIEW_OLD, VIEW_NEW),
    ("appmenumodel.cpp", FILE_OLD, FILE_NEW),
    ("appmenumodel.cpp", GENERIC_OLD, GENERIC_NEW),
    ("appmenumodel.cpp", WINDOW_OLD, WINDOW_NEW),
    # the Apple menu's own style: a clock for Recent Items, and an arrow on items with a submenu
    ("systemmenustyle.h",
     'QStringLiteral("system-lock-screen"), QStringLiteral("user-identity")};\n',
     'QStringLiteral("system-lock-screen"), QStringLiteral("user-identity"),\n'
     '            QStringLiteral("document-open-recent")}; // kali-looks: mac menus\n'),
    ("systemmenustyle.h",
     '            painter->drawLine(QPointF(2.6, 9.7), QPointF(13.4, 9.7));\n        } else {\n',
     '            painter->drawLine(QPointF(2.6, 9.7), QPointF(13.4, 9.7));\n'
     '        } else if (name == QLatin1String("document-open-recent")) {\n'
     '            painter->setPen(QPen(color, 1.15, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));\n'
     '            painter->drawEllipse(QPointF(8, 8), 5.4, 5.4);\n'
     '            painter->drawPolyline(QPolygonF{QPointF(8, 4.9), QPointF(8, 8.2), QPointF(5.9, 8.2)});\n'
     '        } else {\n'),
    ("systemmenustyle.h",
     '        if (!shortcut.isEmpty()) {\n            const QRect shortcutRect',
     '        if (item->menuItemType == QStyleOptionMenuItem::SubMenu) {\n'
     '            const qreal x = item->direction == Qt::RightToLeft ? rect.left() + 16 * scale : rect.right() - 16 * scale;\n'
     '            const qreal d = (item->direction == Qt::RightToLeft ? -1 : 1) * 2.1 * scale;\n'
     '            const qreal y = rect.center().y() + 0.5;\n'
     '            painter->setPen(QPen(foreground, 1.5 * scale, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));\n'
     '            painter->setBrush(Qt::NoBrush);\n'
     '            painter->drawPolyline(QPolygonF{QPointF(x - d, y - 4 * scale), QPointF(x + d, y), QPointF(x - d, y + 4 * scale)});\n'
     '        }\n'
     '        if (!shortcut.isEmpty()) {\n            const QRect shortcutRect'),
    # About This Mac has one button; the theme's own version line stays under it
    ("qml/AboutWindow.qml", "                        id: reportButton\n", "                        id: reportButton\n                        visible: false // kali-looks\n"),
    ("qml/AboutWindow.qml", "                        id: copyButton\n", "                        id: copyButton\n                        visible: false // kali-looks\n"),
    ("CMakeLists.txt", "find_package(PlasmaActivities)\n", "find_package(PlasmaActivities)\nfind_package(PlasmaActivitiesStats REQUIRED)\n"),
    ("CMakeLists.txt", "    PW::LibTaskManager\n    dbusmenuqt\n", "    PW::LibTaskManager\n    Plasma::Activities\n    Plasma::ActivitiesStats\n    dbusmenuqt\n"),
]
INCLUDES = "#include <QApplication>\n#include <QDBusConnection>\n#include <QDBusMessage>\n#include <QFontMetrics>\n#include <QProcess>\n" \
           "#include <QRegularExpression>\n#include <QTimer>\n#include <QUrlQuery>\n#include <functional>\n"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1]).expanduser() / DIR
    names = {e[0] for e in EDITS} | {"appmenumodel.h"}
    files = {n: (d / n).read_text(encoding="utf-8") for n in names}
    if MARK in files["appmenumodel.cpp"]:
        print("mac menus: already patched")
        return
    for name, old, new in EDITS:
        if files[name].count(old) != 1:
            sys.exit(f"mac menus: {name} changed upstream ({old.strip()[:50]!r}); not patched")
        files[name] = files[name].replace(old, new, 1)
    first = files["appmenumodel.cpp"].index("#include <")
    files["appmenumodel.cpp"] = files["appmenumodel.cpp"][:first] + INCLUDES + files["appmenumodel.cpp"][first:]
    anchor = "void refreshWindowActions(QMenu *menu);"
    h = files["appmenumodel.h"]
    if h.count(anchor) != 1:
        sys.exit("mac menus: appmenumodel.h changed upstream; not patched")
    files["appmenumodel.h"] = h.replace(anchor, anchor + "\n    /// kali-looks: mac menus: the app's own settings action, if its menus have one\n    QAction *settingsAction() const;", 1)
    for n, text in files.items():
        (d / n).write_text(text, encoding="utf-8")
    print("mac menus: patched (Apple menu, app menu, Window menu, standard menus)")


if __name__ == "__main__":
    main()
