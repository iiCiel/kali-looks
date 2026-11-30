#!/usr/bin/env python3
"""kali-looks: Launchpad tabs: My Apps right after Favorites, Kali's tools under one tab.

The Tahoe Launchpad lists every menu folder as a tab, sorted A-Z. That drops My Apps
(see my-apps-menu.py) at the far end, behind sixteen numbered Kali tabs ("01 -
Reconnaissance" ... "16 - Services and Other Tools"). This pins My Apps right after
Favorites and folds the numbered tabs into one "Kali Tools" tab whose dropdown lists
them; picking one shows just those tools ("Kali Tools > Reconnaissance"). Patches the
Launchpad's source before it's built, or an installed copy; safe to run again.

  patch-launcher-tabs.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.launcher/contents/ui"

# (file in contents/ui, upstream text, patched text)
EDITS = [
    ('AllAppsList.qml',
     'import org.kde.draganddrop 2.0\nimport org.kde.plasma.private.kicker as Kicker\n\nColumnLayout {\n',
     'import org.kde.draganddrop 2.0\nimport org.kde.plasma.private.kicker as Kicker\nimport org.kde.plasma.extras as PlasmaExtras\n\nColumnLayout {\n'),
    ('AllAppsList.qml',
     '\t\t\t});\n\t\t}\n\t\tallApps.allAppsModel = allAppsFound;\n\t\treturn categories;\n',
     '\t\t\t});\n\t\t}\n\t\t// Pin "My Apps" right after Favorites. rootModel sorts A-Z, which\n\t\t// otherwise drops it at the far end behind the numbered Kali tabs.\n\t\tvar mine = categories.findIndex(function (c) { return c.name === "My Apps"; });\n\t\tvar pinAt = (categories.length && categories[0].isFavorites) ? 1 : 0;\n\t\tif (mine > pinAt) {\n\t\t\tcategories.splice(pinAt, 0, categories.splice(mine, 1)[0]);\n\t\t}\n\t\tallApps.allAppsModel = allAppsFound;\n\t\treturn categories;\n'),
    ('AllAppsList.qml',
     '\tfunction syncSelection() {\n        if (main.tahoeStyle) {\n            const pos = slicedCategories.findIndex(c => c.modelIndex === selectedModelIndex);\n            if (pos < 0) selectedModelIndex = null;\n            categorySwitcher.currentIndex = pos;\n            currentModel = pos < 0 ? allAppsModel : modelForCategory(slicedCategories[pos]);\n            return;\n        }\n',
     '\tfunction syncSelection() {\n        if (main.tahoeStyle) {\n            const found = findSelection(selectedModelIndex);\n            if (found.pos < 0) selectedModelIndex = null;\n            categorySwitcher.currentIndex = found.pos;\n            currentModel = found.pos < 0 ? allAppsModel : modelForCategory(found.category);\n            return;\n        }\n'),
    ('AllAppsList.qml',
     '\t\t// Tahoe uses this list for its pills, including Favorites. The\n\t\t// categorized view already has a separate Favorites tab.\n\t\treturn appsCategoriesList.filter(function (c) {\n\t\t\treturn !c.isAllApps && !c.isSuggestions && (main.tahoeStyle || !c.isFavorites);\n\t\t});\n\t}\n\n',
     '\t\t// Tahoe uses this list for its pills, including Favorites. The\n\t\t// categorized view already has a separate Favorites tab.\n\t\tvar list = appsCategoriesList.filter(function (c) {\n\t\t\treturn !c.isAllApps && !c.isSuggestions && (main.tahoeStyle || !c.isFavorites);\n\t\t});\n\t\tif (!main.tahoeStyle) return list;\n\t\t// Fold Kali\'s numbered tabs ("01 - Reconnaissance" ... "16 - ...")\n\t\t// into one "Kali Tools" pill that opens a dropdown of them.\n\t\tvar out = [];\n\t\tvar kali = null;\n\t\tfor (var i = 0; i < list.length; i++) {\n\t\t\tvar c = list[i];\n\t\t\tif (/^\\d+\\s*-\\s*/.test(c.name)) {\n\t\t\t\tif (!kali) {\n\t\t\t\t\tkali = {\n\t\t\t\t\t\tname: "Kali Tools",\n\t\t\t\t\t\tmodelIndex: -2,\n\t\t\t\t\t\ticon: "kali-menu",\n\t\t\t\t\t\tisAllApps: false,\n\t\t\t\t\t\tisFavorites: false,\n\t\t\t\t\t\tisSuggestions: false,\n\t\t\t\t\t\tisGroup: true,\n\t\t\t\t\t\tgroupItems: []\n\t\t\t\t\t};\n\t\t\t\t\tout.push(kali);\n\t\t\t\t}\n\t\t\t\tkali.groupItems.push(c);\n\t\t\t} else {\n\t\t\t\tout.push(c);\n\t\t\t}\n\t\t}\n\t\treturn out;\n\t}\n\n\t// Finds the pill and the actual category for a selected modelIndex,\n\t// looking inside group pills too.\n\tfunction findSelection(sel) {\n\t\tfor (var p = 0; p < slicedCategories.length; p++) {\n\t\t\tvar c = slicedCategories[p];\n\t\t\tif (c.isGroup) {\n\t\t\t\tfor (var k = 0; k < c.groupItems.length; k++) {\n\t\t\t\t\tif (c.groupItems[k].modelIndex === sel) return { pos: p, category: c.groupItems[k] };\n\t\t\t\t}\n\t\t\t} else if (c.modelIndex === sel) {\n\t\t\t\treturn { pos: p, category: c };\n\t\t\t}\n\t\t}\n\t\treturn { pos: -1, category: null };\n\t}\n\n\treadonly property string activeGroupItemName: {\n\t\tvar found = findSelection(selectedModelIndex);\n\t\tif (found.pos < 0 || !slicedCategories[found.pos].isGroup) return "";\n\t\treturn found.category.name.replace(/^\\d+\\s*-\\s*/, "");\n\t}\n\n\tproperty var groupMenuActions: []\n\t// Keeps the launcher open while the Kali Tools dropdown has focus.\n\treadonly property bool groupMenuOpen: groupMenu.visible\n\n\tComponent {\n\t\tid: groupMenuItemComponent\n\t\tPlasmaExtras.MenuItem {}\n\t}\n\n\tTahoeOptionsMenu {\n\t\tid: groupMenu\n\t\tfitContents: true\n\t}\n\n\tfunction openGroupMenu(anchor, listIndex) {\n\t\tvar group = slicedCategories[listIndex];\n\t\tif (!group || !group.isGroup) return;\n\t\tvar old = groupMenuActions;\n\t\tvar made = [];\n\t\tfor (var k = 0; k < group.groupItems.length; k++) {\n\t\t\tvar item = group.groupItems[k];\n\t\t\tvar action = groupMenuItemComponent.createObject(allApps, {\n\t\t\t\ttext: item.name,\n\t\t\t\tcheckable: true,\n\t\t\t\tchecked: item.modelIndex === selectedModelIndex\n\t\t\t});\n\t\t\t(function (idx) {\n\t\t\t\taction.clicked.connect(function () { updateShowedModel(idx); });\n\t\t\t})(item.modelIndex);\n\t\t\tmade.push(action);\n\t\t}\n\t\tgroupMenuActions = made;\n\t\tgroupMenu.actions = made;\n\t\tfor (var j = 0; j < old.length; j++) old[j].destroy();\n\t\tgroupMenu.anchorItem = anchor;\n\t\tgroupMenu.openRelative();\n\t}\n\n'),
    ('AllAppsList.qml',
     '\t\tmodel: main.tahoeStyle ? slicedCategories : appsCategoriesList\n\t\tvisible: true\n\n\t\tComponent.onCompleted: {\n\t\t\tcategorySwitcher.categorySwitched.connect(updateShowedModel)\n\t\t}\n\t}\n',
     '\t\tmodel: main.tahoeStyle ? slicedCategories : appsCategoriesList\n\t\tvisible: true\n\t\tgroupSuffix: allApps.activeGroupItemName\n\n\t\tComponent.onCompleted: {\n\t\t\tcategorySwitcher.categorySwitched.connect(updateShowedModel)\n\t\t\tcategorySwitcher.groupClicked.connect(openGroupMenu)\n\t\t}\n\t}\n'),
    ('AppCategorySwitcher.qml',
     '\n    signal categorySwitched(int index)\n\n    ListView {\n',
     '\n    signal categorySwitched(int index)\n    // A group pill (e.g. "Kali Tools") opens a dropdown instead of switching.\n    signal groupClicked(Item pillItem, int listIndex)\n    // Short name of the sub-category picked inside the group, shown on its pill.\n    property string groupSuffix: ""\n\n    ListView {\n'),
    ('AppCategorySwitcher.qml',
     '                viewport: categorySwitcher\n                selected: categorySwitcher.currentIndex == del.index\n                text: del.model.name\n\n                // Emit on click only: currentIndex also moves when the\n                // category list rebuilds, and that must not switch views.\n                onClicked: {\n                    categorySwitcher.currentIndex = del.index\n                    scrollview.categorySwitched(del.model.modelIndex)\n',
     '                viewport: categorySwitcher\n                selected: categorySwitcher.currentIndex == del.index\n                text: del.model.isGroup\n                    ? del.model.name + (pill.selected && scrollview.groupSuffix ? " › " + scrollview.groupSuffix : "") + "  ▾"\n                    : del.model.name\n\n                // Emit on click only: currentIndex also moves when the\n                // category list rebuilds, and that must not switch views.\n                onClicked: {\n                    if (del.model.isGroup) {\n                        scrollview.groupClicked(pill, del.index)\n                        return\n                    }\n                    categorySwitcher.currentIndex = del.index\n                    scrollview.categorySwitched(del.model.modelIndex)\n'),
    ('MainView.qml',
     '\t}\n\tonPopupHasFocusChanged: root.checkDismissal()\n\treadonly property bool menuOpen: searchBar.menuOpen || clipboardView.menuOpen\n\n\tfunction focusSearch() {\n',
     '\t}\n\tonPopupHasFocusChanged: root.checkDismissal()\n\treadonly property bool menuOpen: searchBar.menuOpen || clipboardView.menuOpen || appList.groupMenuOpen\n\n\tfunction focusSearch() {\n'),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    texts = {}
    for rel, old, new in EDITS:
        texts.setdefault(rel, (ui / rel).read_text())
    patched = already = 0
    for rel, old, new in EDITS:
        s = texts[rel]
        if new in s:
            already += 1
        elif old in s:
            texts[rel] = s.replace(old, new, 1)
            patched += 1
        else:
            sys.exit(f"launcher tabs: {rel} changed upstream; not patched")
    for rel, s in texts.items():
        f = ui / rel
        if f.read_text() != s:
            f.write_text(s)
    print(f"launcher tabs: {patched} edits made, {already} already in place")


if __name__ == "__main__":
    main()
