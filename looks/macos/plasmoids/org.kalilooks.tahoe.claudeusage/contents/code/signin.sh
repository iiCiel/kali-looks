#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# kali-looks: opens Claude Code's own sign-in in a terminal window. It opens the browser;
# the menu bar notices the new login by itself a few seconds after.
PATH="$HOME/.local/bin:$PATH"; export PATH
if [ "$1" = run ]; then
    echo "Signing Claude Code back in. Approve it in the browser."
    echo
    claude auth login && { echo; echo "Done. This window closes by itself."; sleep 3; exit 0; }
    echo; printf "That didn't work. Press Enter to close. "; read -r _
    exit 1
fi
command -v konsole >/dev/null || exec x-terminal-emulator -e sh "$0" run
exec konsole -e sh "$0" run
