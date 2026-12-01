# Cisco Packet Tracer's files

```bash
extras/packettracer/install.sh    # after installing Packet Tracer; no password needed
```

- **`.pkt` files are Packet Tracer's.** Wireshark also claims `*.pkt` (old EtherPeek
  captures) with the same weight, so a lab file came out as neither and showed Wireshark's
  "HEX" icon. `kali-looks-packettracer.xml` gives Packet Tracer's types more weight
  (`~/.local/share/mime`).
- **Packet Tracer's own file icons** for `.pkt` `.pka` `.pkz` `.pks` `.pksz`, as Windows shows
  them (`make-icons.py`). Cisco ships them only at 48 px; bigger sizes are smoothly enlarged.
  (Drawn small on a blank page, Mac-style, they looked like a broken preview.) Written into
  every icon theme the looks use (KDE tries shorter names like "application" in the theme before
  hicolor) and into hicolor. The artwork is taken from your installed
  Packet Tracer, so none of Cisco's artwork is kept in this repo.
- **Double-click opens them in Packet Tracer.**

The desktop keeps icons it already drew: if it still shows an old one after updating, log
out and in (or `systemctl --user restart plasma-plasmashell`).

Packet Tracer itself also needs `looks.sh install` (its Log in opens your browser: see
`lib/xdg-open`) and, in the Plasma looks, KDE's global menu registrar (its menus in the
menu bar: `lib/sessions.sh`, `appmenu_for_look`).
