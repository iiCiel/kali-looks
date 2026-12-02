# Blackout (Black Screen)

A **Blackout** button in the macOS Tahoe Control Center (top right of the menu bar).
Click it and every screen turns pure black: on an OLED panel black pixels are off, so
nothing burns in while a long job (an internship run, a download) keeps going underneath.

- **Wake it:** click, tap, or press any key. Moving the mouse does *not* wake it, so a bumped
  desk keeps it black.
- **While it's black** the laptop won't sleep or auto-lock on idle (a logind `idle:sleep`
  inhibitor, released the moment you wake it), so the job isn't cut off. Closing the lid
  still does what it normally does.
- A short hint shows for 3 seconds, then fades to pure `#000000`.
- If a window pops up, the black is put back on top within 2 seconds.
- Nothing runs in the background until you click it.

Terminal: `blackscreen` (cover), `blackscreen off`, `blackscreen toggle`, `blackscreen status`.

Note: anything that takes screenshots of the desktop (computer-use agents) will only see black
while it's up. Browser automation (Playwright, the Claude/Command Center browser) is unaffected.

## Install

```
extras/blackscreen/install.sh
```

After `looks setup macos` rebuilds the Control Center, run it again (it's safe to re-run).
Test: Control Center → **Blackout** turns the screen black; a click brings everything back.
