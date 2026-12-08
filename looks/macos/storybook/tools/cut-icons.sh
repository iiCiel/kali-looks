#!/bin/bash
# cut every sheet into square transparent 256px icons in the repo's art/icons
S=$(cd "$(dirname "$0")/.." && pwd)
O=$S/art/icons
mkdir -p $O
cd "${1:?usage: cut-icons.sh <folder with the sheets>}"
cut() { [[ -f $1.png ]] || return; python3 $S/tools/cut-stickers.py $1.png 3x2 "$2" $O 248 >/dev/null; }
cut folders1 folder,folder-home,folder-documents,folder-download,folder-music,folder-pictures
cut folders2 folder-videos,folder-desktop,folder-open,trash-empty-plain,trash-full-plain,folder-network
cut files1 file-text,file-pdf,file-image,file-archive,file-code,file-audio
cut files2 file-video,file-sheet,file-slides,file-exec,file-unknown,drive
cut settings1 set-wallpaper,set-colors,set-fonts,set-notify,set-windows,set-display
cut settings2 set-network,set-sound,set-power,set-keyboard,set-mouse,set-users
cut settings3 set-language,set-bluetooth,set-printer,set-search,set-themes,set-about
cut dock app-finder-face,app-launchpad,app-settings-gear,app-terminal-plain,app-download,app-notes-plain
cut animals app-finder,trash-empty,trash-full,app-terminal,app-settings,app-notes
cut roles role-photos,role-music,role-calendar,role-mail,role-store,role-video
# square 256x256, centered
for f in $O/*.png; do
  magick "$f" -background none -gravity center -resize 248x248 -extent 256x256 "$f"
done
ls $O | wc -l
