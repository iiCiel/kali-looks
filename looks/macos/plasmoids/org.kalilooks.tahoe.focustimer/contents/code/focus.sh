#!/bin/bash
# kali-looks: the menu bar Focus timer's link to the Command Center (github.com/iiCiel/command-center).
#   focus.sh state <last>   prints the timer file's stamp, then the file itself if the stamp isn't <last>
#   focus.sh pause|resume|stop|skip   presses that button of the Focus page
#   focus.sh open           brings up the Command Center window (starts it if needed)
# The server holds the clock in .data/focus.json; the widget only reads it, so nothing runs
# in the background. Buttons go through the server's own API with its token cookie, passed
# on stdin so it never shows up in a process list.
CC="${CC_DIR:-$HOME/Projects/command-center}"
F="$CC/.data/focus.json"
case "$1" in
  state)
    s=$(stat -c '%.9Y-%s' "$F" 2>/dev/null) || { echo none; exit 0; }
    echo "$s"
    [ "$s" = "$2" ] || cat "$F"
    ;;
  pause|resume|stop|skip)
    t=$(tr -d '\r\n ' < "$CC/.data/token" 2>/dev/null) || exit 1
    printf 'cookie = "cc=%s"\n' "$t" | curl -s -m 5 -K - -X POST -H 'Content-Type: application/json' \
      -d '{}' "http://127.0.0.1:${CC_PORT:-4317}/api/focus/$1"
    ;;
  open)
    setsid "$CC/launch.sh" >/dev/null 2>&1 < /dev/null &
    ;;
esac
