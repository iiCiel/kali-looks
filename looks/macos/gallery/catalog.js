// kali-looks: what the Mac-style widget gallery offers, grouped by app as on a Mac.
// Each widget: its plugin, its preview images (previews/<preview>-<size>.png), a name and
// a one-line description (Apple's own wording where the Mac has the same widget), and the
// sizes it really has (a single clock dial has no medium: it just floats in a wide card).
.pragma library

const PACK = "com.jaxparrow07.macoswidgets.";

var apps = [
    { id: "calendar", name: "Calendar", icon: "org.gnome.Calendar", widgets: [
        { plugin: PACK + "calendar", preview: "calendar", sizes: "SML", name: "Up Next",
          desc: "See your upcoming events and the month at a glance." } ] },
    { id: "clock", name: "Clock", icon: "clock", widgets: [
        { plugin: PACK + "city-1", preview: "city-1", sizes: "SML", name: "World Clock",
          desc: "See the time in cities around the world." },
        { plugin: PACK + "city-2", preview: "city-2", sizes: "SML", name: "World Clock",
          desc: "Up to four cities on clean dials without numbers." },
        { plugin: PACK + "city-3", preview: "city-3", sizes: "SL", name: "City",
          desc: "See the time in a city of your choice." },
        { plugin: PACK + "city-digital", preview: "city-digital", sizes: "SML", name: "City",
          desc: "The time in another city, in large digits." },
        { plugin: PACK + "clock-analog", preview: "clock-analog", sizes: "SL", name: "Clock",
          desc: "See the time on a classic dial." },
        { plugin: PACK + "clock-analog-2", preview: "clock-analog-2", sizes: "SL", name: "Clock",
          desc: "A dial with twelve hour marks and no numbers." },
        { plugin: PACK + "clock-analog-3", preview: "clock-analog-3", sizes: "SL", name: "Clock",
          desc: "A dial marked at twelve, three, six and nine." },
        { plugin: PACK + "clock-square", preview: "clock-square", sizes: "SML", name: "Digital Clock",
          desc: "See the time in large digits." },
        { plugin: PACK + "clock-glass-text", preview: "clock-glass-text", sizes: "SM", name: "Glass Clock",
          desc: "The time in digits made of Liquid Glass." },
        { plugin: PACK + "timer", preview: "timer", sizes: "SML", name: "Timer",
          desc: "Start a countdown, with quick presets." } ] },
    { id: "music", name: "Music", icon: "org.gnome.Music", widgets: [
        { plugin: PACK + "music", preview: "music", sizes: "SML", name: "Now Playing",
          desc: "See and control what's playing." } ] },
    { id: "photos", name: "Photos", icon: "photos", widgets: [
        { plugin: PACK + "photos", preview: "photos", sizes: "SML", name: "Featured Photo",
          desc: "See photos from a folder you choose." } ] },
    { id: "reminders", name: "Reminders", icon: "org.gnome.Todo", widgets: [
        { plugin: "org.kalilooks.widget.reminders", preview: "reminders", sizes: "SML", name: "List",
          desc: "Get quick access to one of your reminder lists.", sizeKey: "widgetSize" } ] },
    { id: "weather", name: "Weather", icon: "weather", widgets: [
        { plugin: PACK + "weather", preview: "weather", sizes: "SML", name: "Forecast",
          desc: "See the current weather conditions and forecast for a location." } ] }
];

// every plugin above (the "Other Widgets" list leaves these out)
var plugins = apps.reduce((all, a) => all.concat(a.widgets.map(w => w.plugin)), []);

function matches(app, widget, query) {
    if (!query) return true;
    const q = query.toLowerCase();
    return [app.name, widget.name, widget.desc].some(t => t.toLowerCase().indexOf(q) >= 0);
}
