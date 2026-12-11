#!/bin/bash
# Cut a skin's ChatGPT sticker sheets into its icons (art/icons, 256 px) and its desktop
# friends' pictures (art/<name>-<pose>.png). Every skin's sheets use the same names and
# order (see ../../adventure/tools/art-prompts.sh); the friends' sheets hold six poses:
# wave, sleep, tea, list, read, lantern.
#   cut-skin.sh <skin folder> <folder with the sheets> <sheet>:<friend name> [<sheet>:<friend name>]
#   e.g. cut-skin.sh looks/macos/seasons ~/art/seasons/icons squirrel:hazel bunny:clover
T=$(cd "$(dirname "$0")" && pwd)
S=$(cd "${1:?usage: cut-skin.sh <skin folder> <sheets> <sheet>:<friend>...}" && pwd)
O=$S/art/icons
mkdir -p "$O"
cd "${2:?folder with the sheets}" || exit 1
shift 2
cut() { [[ -f $1.png ]] || { echo "missing $1.png"; return; }; python3 "$T/cut-stickers.py" "$1.png" 3x2 "$2" "$3" "$4" >/dev/null; }
cut folders1 folder,folder-home,folder-documents,folder-download,folder-music,folder-pictures "$O" 248
cut folders2 folder-videos,folder-desktop,folder-open,trash-empty-plain,trash-full-plain,folder-network "$O" 248
cut files1 file-text,file-pdf,file-image,file-archive,file-code,file-audio "$O" 248
cut files2 file-video,file-sheet,file-slides,file-exec,file-unknown,drive "$O" 248
cut settings1 set-wallpaper,set-colors,set-fonts,set-notify,set-windows,set-display "$O" 248
cut settings2 set-network,set-sound,set-power,set-keyboard,set-mouse,set-users "$O" 248
cut settings3 set-language,set-bluetooth,set-printer,set-search,set-themes,set-about "$O" 248
cut dock app-finder-face,app-launchpad,app-settings-gear,app-terminal-plain,app-download,app-notes-plain "$O" 248
cut animals app-finder,trash-empty,trash-full,app-terminal,app-settings,app-notes "$O" 248
cut roles role-photos,role-music,role-calendar,role-mail,role-store,role-video "$O" 248
python3 "$T/despeckle.py" "$O"/*.png
for f in "$O"/*.png; do
  magick "$f" -background none -gravity center -resize 248x248 -extent 256x256 "$f"
done
for pair in "$@"; do
  sheet=${pair%%:*}; who=${pair##*:}
  cut "$sheet" "$who-wave,$who-sleep,$who-tea,$who-list,$who-read,$who-lantern" "$S/art" 360
  python3 "$T/despeckle.py" "$S"/art/"$who"-*.png
done
echo "$(ls "$O" | wc -l) icons"
