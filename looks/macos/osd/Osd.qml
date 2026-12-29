/*
    SPDX-FileCopyrightText: 2014 Martin Klapetek <mklapetek@kde.org>
    SPDX-FileCopyrightText: 2026 David Edmundson <davidedmundson@kde.org>
    SPDX-License-Identifier: GPL-2.0-or-later

    kali-looks: the volume and brightness display as in macOS 26 Tahoe: a glass bar under
    the right end of the menu bar, not in the middle of the screen. Replaces Plasma's in
    the macOS Tahoe look only (mac-details.py).
*/
import QtQuick
import org.kde.plasma.workspace.osd

OsdWindow {
    id: win
    property alias timeout: osd.timeout
    property alias osdValue: osd.osdValue
    property alias osdMaxValue: osd.osdMaxValue
    property alias osdAdditionalText: osd.osdAdditionalText
    property alias icon: osd.icon
    property alias showingProgress: osd.showingProgress

    width: osd.implicitWidth + leftPadding + rightPadding
    height: osd.implicitHeight + topPadding + bottomPadding

    // Plasma centers it near the bottom each time it shows
    function place(): void {
        const right = Screen.virtualX + Screen.width - width - 14;
        const top = Screen.virtualY + 38;
        if (x !== right) x = right;
        if (y !== top) y = top;
    }
    onVisibleChanged: if (visible) { place(); Qt.callLater(place); }
    onXChanged: if (visible) Qt.callLater(place)
    onYChanged: if (visible) Qt.callLater(place)
    onWidthChanged: Qt.callLater(place)

    mainItem: OsdItem { id: osd }
}
