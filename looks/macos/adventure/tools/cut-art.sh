#!/bin/bash
# Cut the Adventure Tale sticker sheets (made with ChatGPT, see ../README.md) into the
# icons in art/icons and the desktop friend's pictures in art.
#   cut-art.sh <folder with the sheets>
S=$(cd "$(dirname "$0")/.." && pwd)
CUT=$S/../storybook/tools/cut-stickers.py
O=$S/art/icons
mkdir -p "$O"
cd "${1:?usage: cut-art.sh <folder with the sheets>}" || exit 1
cut() { [[ -f $1.png ]] || return; python3 "$CUT" "$1.png" 3x2 "$2" "$3" "$4" >/dev/null; }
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
python3 "$S/../storybook/tools/despeckle.py" "$O"/*.png
for f in "$O"/*.png; do
  magick "$f" -background none -gravity center -resize 248x248 -extent 256x256 "$f"
done
cut foxfriend juniper-wave,juniper-sleep,juniper-tea,juniper-list,juniper-read,juniper-lantern "$S/art" 360
cut dragonfriend ember-wave,ember-sleep,ember-tea,ember-list,ember-read,ember-lantern "$S/art" 360
python3 "$S/../storybook/tools/despeckle.py" "$S"/art/juniper-*.png "$S"/art/ember-*.png
ls "$O" | wc -l
