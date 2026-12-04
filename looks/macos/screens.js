// kali-looks: on a Mac every screen has the menu bar (the Dock stays on the main one).
// Each screen of the Tahoe session that has no menu bar gets an exact copy of the main
// one: same items in the same order, same settings. Plasma desktop script
// (org.kde.PlasmaShell.evaluateScript), safe to run again. Prints "not ready" while
// Plasma is still placing its panels (run it again), and "... removed: <n>, added: <panel ids>" otherwise.
(function () {
  var MENU = "org.kde.mac.tahoe.liquid.globalmenu";
  var all = panels(), bars = [], away = [];
  for (var i = 0; i < all.length; i++) {
    var p = all[i];
    if (p.location != "top") continue;
    var ws = p.widgets();
    for (var k = 0; k < ws.length; k++) if (ws[k].type == MENU) { (p.screen < 0 ? away : bars).push(p); break; }
  }
  if (bars.length == 0) { print("not ready"); return; }
  var main = bars[0];
  for (var i = 1; i < bars.length; i++)
    if (bars[i].screen < main.screen || (bars[i].screen == main.screen && bars[i].id < main.id)) main = bars[i];

  // One menu bar per screen: when screens are renumbered, Plasma brings back a bar it
  // had kept for that number next to the one a screen already has. The oldest stays.
  // Bars kept for screens that aren't there now go too: a screen that comes back gets
  // a fresh copy of the main bar.
  var on = {}, removed = 0;
  for (var i = 0; i < bars.length; i++) {
    var p = bars[i], s = p.screen;
    if (!(s in on)) { on[s] = p; continue; }
    var stay = (on[s] === main || (p !== main && on[s].id < p.id)) ? on[s] : p;
    (stay === p ? on[s] : p).remove();
    on[s] = stay;
    removed++;
  }
  // (never the first menu bar of all, the one the others are copied from)
  var first = main;
  for (var i = 0; i < away.length; i++) if (away[i].id < first.id) first = away[i];
  for (var i = 0; i < away.length; i++) if (away[i] !== first) { away[i].remove(); removed++; }

  // every key of every group below <group>, as it is on the main bar
  function copyGroup(from, to, group, ids) {
    // the tray's own widgets live in its hidden containment: the copy has its own
    if (group.length == 1 && group[0] == "Applets") return;
    from.currentConfigGroup = group;
    var keys = from.configKeys, subs = from.configGroups;
    var vals = {};
    for (var k = 0; k < keys.length; k++) vals[keys[k]] = from.readConfig(keys[k]);
    to.currentConfigGroup = group;
    for (var key in vals) {
      // the tray's own hidden containment: the copy has made its own
      if (key == "SystrayContainmentId") continue;
      var v = vals[key];
      // Panel Colorizer lists the bar's widgets by id: point it at the copies
      if (key == "panelWidgets") v = String(v).replace(/"id":(\d+)/g, function (m, id) {
        return '"id":' + (ids[id] !== undefined ? ids[id] : id); });
      to.writeConfig(key, v);
    }
    for (var s = 0; s < subs.length; s++) copyGroup(from, to, group.concat([subs[s]]), ids);
  }
  function widgetsInOrder(panel) {
    var ws = panel.widgets(), byId = {};
    for (var k = 0; k < ws.length; k++) byId[ws[k].id] = ws[k];
    panel.currentConfigGroup = ["General"];
    var order = String(panel.readConfig("AppletOrder", "")).split(";"), out = [];
    for (var k = 0; k < order.length; k++) if (byId[order[k]]) { out.push(byId[order[k]]); delete byId[order[k]]; }
    for (var id in byId) out.push(byId[id]);
    return out;
  }

  var added = [];
  for (var s = 0; s < screenCount; s++) {
    if (on[s]) continue;
    var bar = new Panel("org.kde.panel");
    bar.screen = s;
    bar.location = "top";
    bar.lengthMode = main.lengthMode;
    bar.hiding = main.hiding;
    bar.floating = main.floating;
    bar.height = main.height;
    bar.opacity = main.opacity;
    var from = widgetsInOrder(main), to = [], ids = {};
    for (var k = 0; k < from.length; k++) {
      to.push(bar.addWidget(from[k].type));
      if (to[k]) ids[from[k].id] = to[k].id;
    }
    for (var k = 0; k < from.length; k++) {
      if (!to[k]) continue;
      from[k].currentConfigGroup = [];
      var top = from[k].configGroups;
      for (var g = 0; g < top.length; g++) copyGroup(from[k], to[k], [top[g]], ids);
      to[k].reloadConfig();
    }
    on[s] = true;
    added.push(bar.id);
  }
  // Wallpaper: a screen without one of its own gets the main screen's. (With none set,
  // Plasma paints its default, and the menu bar there can't read the wallpaper to pick
  // white text: it stayed black.)
  var ds = desktops(), g = ["Wallpaper", "org.kde.image", "General"], img = "", filled = 0;
  for (var d = 0; d < ds.length; d++)
    if (ds[d].screen == main.screen && ds[d].wallpaperPlugin == "org.kde.image") {
      ds[d].currentConfigGroup = g; img = String(ds[d].readConfig("Image") || "");
    }
  if (img != "") for (var d = 0; d < ds.length; d++) {
    if (ds[d].wallpaperPlugin != "org.kde.image") continue;
    ds[d].currentConfigGroup = g;
    if (String(ds[d].readConfig("Image") || "") != "") continue;
    ds[d].writeConfig("Image", img); ds[d].reloadConfig(); filled++;
  }
  // The Dock stays on the main screen, as on a Mac. Plasma keeps a panel on a screen
  // *number*, so after a screen is plugged in or Change Screen Priorities is used, the
  // Dock could end up on whichever screen now has its old number. Screen 0 is the one
  // first in Change Screen Priorities.
  var dockMoved = "";
  for (var i = 0; i < all.length; i++) {
    var p = all[i];
    if (p.location != "bottom" || p.screen == 0 || p.screen < 0) continue;
    var ws = p.widgets(), isDock = false;
    for (var k = 0; k < ws.length; k++) if (ws[k].type == "org.kde.mac.tahoe.liquid.icontasks") isDock = true;
    if (!isDock) continue;
    var from = p.screen;
    p.screen = 0;
    dockMoved = "Dock moved from screen " + from + " to the main one; ";
  }
  print(dockMoved + "main: " + main.id + ", wallpapers set: " + filled + ", removed: " + removed + ", added: " + added.join(","));
})();
