/* kali-looks: screenshot shortcuts that also work while a menu is open, as on a Mac.

   On X11 an open menu (a right-click menu, an app's menu) grabs the keyboard, so KDE's
   global shortcuts never see ⇧⌘3 / ⇧⌘4 / ⇧⌘5 / Print and no screenshot is taken. X
   still sends "raw" key events to anyone who asks, grab or not: this watches them and,
   only while a menu holds the keyboard, starts the same Spectacle action the shortcut
   would have (through kglobalaccel). Without a menu it does nothing, and KDE handles the
   key itself as usual.

   Runs in the macOS Tahoe session only (its autostart). Build:
     cc -O2 -o menu-shots menu-shots.c -lX11 -lXi                                      */
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/XKBlib.h>
#include <X11/keysym.h>
#include <X11/extensions/XInput2.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

enum { SHIFT = 1, SUPER = 2, CTRL = 4, ALT = 8 };

/* the macOS look's Spectacle shortcuts (kglobalshortcutsrc [services][org.kde.spectacle.desktop]) */
static const struct { KeySym sym; int mods; const char *action; } shots[] = {
    { XK_3, SUPER | SHIFT, "FullScreenScreenShot" },
    { XK_4, SUPER | SHIFT, "RectangularRegionScreenShot" },
    { XK_5, SUPER | SHIFT, "_launch" },
    { XK_Print, 0, "_launch" },
    { XK_Print, SHIFT, "FullScreenScreenShot" },
    { XK_Print, SUPER | SHIFT, "RectangularRegionScreenShot" },
};

static Display *dpy;
static Window root;
static Atom wm_type, menu_types[4];
static char down[256];

static int mods_down(void)
{
    static const struct { KeySym sym; int bit; } m[] = {
        { XK_Shift_L, SHIFT }, { XK_Shift_R, SHIFT }, { XK_Super_L, SUPER }, { XK_Super_R, SUPER },
        { XK_Control_L, CTRL }, { XK_Control_R, CTRL }, { XK_Alt_L, ALT }, { XK_Alt_R, ALT },
    };
    int mods = 0;
    for (size_t i = 0; i < sizeof m / sizeof *m; i++) {
        KeyCode kc = XKeysymToKeycode(dpy, m[i].sym);
        if (kc && down[kc])
            mods |= m[i].bit;
    }
    return mods;
}

/* a menu window is on screen */
static int menu_shown(void)
{
    Window r, p, *kids = NULL;
    unsigned int n = 0;
    int found = 0;
    if (!XQueryTree(dpy, root, &r, &p, &kids, &n))
        return 0;
    for (unsigned int i = 0; i < n && !found; i++) {
        XWindowAttributes wa;
        if (!XGetWindowAttributes(dpy, kids[i], &wa) || wa.map_state != IsViewable)
            continue;
        Atom type; int fmt; unsigned long count, left; unsigned char *data = NULL;
        if (XGetWindowProperty(dpy, kids[i], wm_type, 0, 8, False, XA_ATOM, &type, &fmt,
                               &count, &left, &data) == Success && data) {
            Atom *a = (Atom *)data;
            for (unsigned long j = 0; j < count && !found; j++)
                for (int k = 0; k < 4; k++)
                    if (a[j] == menu_types[k])
                        found = 1;
            XFree(data);
        }
    }
    if (kids)
        XFree(kids);
    return found;
}

/* someone else holds the keyboard (the menu): KDE's shortcut can't fire */
static int keyboard_taken(void)
{
    int r = XGrabKeyboard(dpy, root, False, GrabModeAsync, GrabModeAsync, CurrentTime);
    if (r == GrabSuccess) {
        XUngrabKeyboard(dpy, CurrentTime);
        XFlush(dpy);
        return 0;
    }
    return r == AlreadyGrabbed || r == GrabFrozen;
}

static void shoot(const char *action)
{
    if (fork() == 0) {
        setsid();
        execlp("qdbus6", "qdbus6", "org.kde.kglobalaccel", "/component/org_kde_spectacle_desktop",
               "org.kde.kglobalaccel.Component.invokeShortcut", action, (char *)NULL);
        _exit(127);
    }
}

int main(void)
{
    signal(SIGCHLD, SIG_IGN);
    if (!(dpy = XOpenDisplay(NULL))) {
        fprintf(stderr, "menu-shots: no display\n");
        return 1;
    }
    root = DefaultRootWindow(dpy);
    int opcode, ev, err, major = 2, minor = 2;
    if (!XQueryExtension(dpy, "XInputExtension", &opcode, &ev, &err) ||
        XIQueryVersion(dpy, &major, &minor) != Success) {
        fprintf(stderr, "menu-shots: X has no XInput 2.2\n");
        return 1;
    }
    wm_type = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE", False);
    menu_types[0] = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE_POPUP_MENU", False);
    menu_types[1] = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE_DROPDOWN_MENU", False);
    menu_types[2] = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE_MENU", False);
    menu_types[3] = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE_COMBO", False);

    unsigned char bits[XIMaskLen(XI_LASTEVENT)] = { 0 };
    XISetMask(bits, XI_RawKeyPress);
    XISetMask(bits, XI_RawKeyRelease);
    XIEventMask mask = { XIAllMasterDevices, sizeof bits, bits };
    XISelectEvents(dpy, root, &mask, 1);
    XFlush(dpy);

    for (;;) {
        XEvent e;
        XNextEvent(dpy, &e);   /* exits with the X server (end of the session) */
        if (e.type != GenericEvent || e.xcookie.extension != opcode || !XGetEventData(dpy, &e.xcookie))
            continue;
        XIRawEvent *raw = e.xcookie.data;
        int kc = raw->detail & 0xff;
        if (e.xcookie.evtype == XI_RawKeyRelease) {
            down[kc] = 0;
        } else if (e.xcookie.evtype == XI_RawKeyPress && !down[kc]) {
            down[kc] = 1;
            KeySym sym = XkbKeycodeToKeysym(dpy, kc, 0, 0);
            int mods = mods_down();
            for (size_t i = 0; i < sizeof shots / sizeof *shots; i++)
                if (shots[i].sym == sym && shots[i].mods == mods) {
                    if (menu_shown() && keyboard_taken())
                        shoot(shots[i].action);
                    break;
                }
        }
        XFreeEventData(dpy, &e.xcookie);
    }
}
