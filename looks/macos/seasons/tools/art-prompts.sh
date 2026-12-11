#!/bin/bash
# How the Seasons and Pixel Quest art was made (ChatGPT image generation through the Codex CLI).
# Cut with ../../storybook/tools/cut-skin.sh, then 1920x1080 jpg wallpapers.
# Seasons and Pixel Quest art (kali-looks skins). Runs in stages; 6 at a time.
G=${GEN:-gen2.sh}   # see ../../adventure/tools/art-prompts.sh: codex exec with the image tool
A=${ART_DIR:-$HOME/skins-art}; SE=$A/seasons; QU=$A/quest; mkdir -p $SE/icons $SE/walls $QU/icons $QU/walls
LAY="Keep the top eighth plain sky (a menu bar sits there), keep the left third calm and open (widgets sit there), and keep the bottom fifth calm and simple (a row of app icons sits there); put the main scene in the middle and right."
SHEETBG="on a plain flat warm cream background"
SHEET="A sticker sheet of 6 separate icons arranged in a neat 3 by 2 grid $SHEETBG, with wide empty space between them, each one isolated with no frame or border, all six drawn at the same size and from the same straight-on front view so they work together as a computer icon set, bold simple readable shapes that still read when small:"
TILE="macOS-style rounded-square app tile (squircle)"
FRIEND6="(1) waving one paw hello, (2) asleep curled up, eyes closed, (3) holding a steaming mug with both paws, (4) holding a paper checklist with ticked boxes, (5) sitting and reading an open book, (6) holding a small glowing lantern"
# ---------------- Seasons ----------------
SST="Style: warm cozy storybook illustration, soft painterly watercolor and gouache, gentle natural colors, light paper grain, fine warm-brown outlines, soft light, calm and cozy. No text, no letters, no numbers, no logos, no UI."
SQ="Hazel, a small round fluffy red squirrel with a big curly tail, a cream belly, big sparkly dark eyes and a small knitted scarf in warm red and mustard stripes"
BUN="Clover, a small round fluffy cream bunny with long floppy ears, pink cheeks, big sparkly eyes and a tiny sage-green knitted scarf"
VALLEY="A wide 16:9 landscape desktop wallpaper: a peaceful little valley with a small stone cottage with a thatched roof and a smoking chimney under one huge old oak tree on the right, a gentle stream with an arched stone bridge, a wooden fence, rolling hills and distant mountains."
# ---------------- Pixel Quest ----------------
QST="Style: crisp 16-bit retro RPG pixel art like a classic 1990s console adventure game, a limited bright cheerful palette, clean visible square pixels, no blur and no soft gradients (pixel dithering only), charming and cozy. No text, no letters, no numbers, no logos, no UI."
KN="Sir Clank, a tiny chibi pixel-art knight with a big round silver helmet with a red plume, a red cape, a small round body and short legs"
SL="Jelly, a tiny round cute pixel-art green slime with a shiny highlight, big sparkly eyes and a happy smile"
QSHEET="A sticker sheet of 6 separate pixel-art icons arranged in a neat 3 by 2 grid on a plain flat light grey background, with wide empty space between them, each one isolated with no frame or border, all six drawn at the same size and from the same straight-on front view so they work together as a computer icon set, bold simple readable shapes:"
g() { $G "$@" & }
stage1() {   # day bases + some sheets
g $SE/walls spring_day "$VALLEY It is spring: the oak in fresh light-green leaves, cherry and apple trees in pink blossom, tulips and daffodils, lambs in the meadow, a soft blue sky with fluffy clouds, a little bird on the fence. $LAY $SST"
g $SE/walls allyear_day "A wide 16:9 landscape desktop wallpaper: one continuous peaceful valley with a small stone cottage under a huge old oak tree in the middle-right, a stream with a stone bridge, where the seasons change smoothly from left to right across the picture: spring blossoms, summer green, autumn orange leaves, then winter snow at the far right. $LAY $SST"
g $QU/walls village_day "A wide 16:9 landscape desktop wallpaper: a pixel-art fantasy village by a calm blue lake on the right, half-timbered houses with red roofs, a stone bridge, a little dock, pine forests, a white castle with towers on a hill, snowy mountains and fluffy white clouds in a bright blue sky. $LAY $QST"
g $QU/walls castle_day "A wide 16:9 landscape desktop wallpaper: a pixel-art royal castle gate on the right with a drawbridge over a moat, banners on tall towers, guards' torches, a cobblestone road with a small merchant cart, green hills and a bright sky with clouds. $LAY $QST"
g $QU/walls dungeon_day "A wide 16:9 landscape desktop wallpaper: a pixel-art mountain pass with a mysterious ancient stone dungeon entrance carved into a cliff on the right, glowing blue crystals at the door, a winding path, pine trees, a waterfall and a bright sky. Friendly and adventurous, not scary. $LAY $QST"
g $QU/walls port_day "A wide 16:9 landscape desktop wallpaper: a pixel-art seaside port town on the right with colorful houses on a hill, a lighthouse, wooden piers and two sailing ships with white sails, seagulls, a sparkling blue sea and a bright sky. $LAY $QST"
wait
}
stage2() {
g $QU/walls sky_day "A wide 16:9 landscape desktop wallpaper: pixel-art floating sky islands on the right with an ancient white temple, waterfalls falling into clouds, a small airship, birds and a bright blue sky with big fluffy clouds. $LAY $QST"
g $QU/walls inn_day "A wide 16:9 landscape desktop wallpaper: a pixel-art cozy wooden mountain inn on the right in a snowy pine forest, smoke from the chimney, a sign post with blank boards, a horse by the stable, snowy peaks and a pale blue winter sky. $LAY $QST"
g $SE/icons folders1 "$SHEET each one a closed warm kraft-paper file folder decorated with a small seasonal touch: (1) plain with one tiny leaf, (2) with a tiny cozy cottage on its front, (3) with a sheet of paper peeking out of the top, (4) with a big soft orange downward arrow on its front, (5) with a pink music note on its front, (6) with a little framed picture of a hill and sun on its front. $SST"
g $SE/icons folders2 "$SHEET (1) a kraft-paper folder with a small film reel on its front, (2) a kraft-paper folder with a tiny computer screen on its front, (3) an open kraft-paper folder seen from the front with papers and a pressed leaf inside, (4) an empty woven wicker basket, (5) the same wicker basket overflowing with crumpled paper and autumn leaves, (6) a kraft-paper folder with a small globe on its front. $SST"
g $SE/icons files1 "$SHEET each one a cream paper page with a folded top-right corner: (1) plain page with soft lines of writing, (2) page with a red ribbon bookmark and a pressed flower, (3) page showing a tiny landscape of a hill and sun, (4) a small wooden crate of apples tied with string (an archive), (5) page with green curly braces and lines (source code), (6) page with a pink music note. $SST"
g $SE/icons files2 "$SHEET (1) a cream paper page with an orange play triangle, (2) a cream paper page with a green table grid (spreadsheet), (3) a small wooden easel holding a chart (presentation), (4) a cream paper page with a small gear, (5) a cream paper page with a little yellow sparkle (unknown file), (6) a sturdy rounded wooden box with a small glowing light (a drive). $SST"
wait
}
stage3() {
g $SE/icons settings1 "$SHEET each icon is a $TILE filled with a soft seasonal color, with one simple object centered on it: (1) blossom-pink tile with a tiny framed landscape painting, (2) harvest-orange tile with a painter's palette, (3) cream tile with a feather quill and ink pot, (4) berry-red tile with a little brass bell, (5) frost-blue tile with three overlapping small wooden windows, (6) leaf-green tile with a small computer monitor. $SST"
g $SE/icons settings2 "$SHEET each icon is a $TILE filled with a soft seasonal color, with one simple object centered on it: (1) frost-blue tile with curved wifi waves above a small cloud, (2) harvest-orange tile with a little speaker with sound waves, (3) leaf-green tile with a battery with a sprout, (4) cream tile with a small keyboard, (5) blossom-pink tile with a computer mouse, (6) berry-red tile with two friendly round faces side by side. $SST"
g $SE/icons settings3 "$SHEET each icon is a $TILE filled with a soft seasonal color, with one simple object centered on it: (1) leaf-green tile with a small globe, (2) frost-blue tile with a radio antenna sending waves, (3) cream tile with a little printer printing a page, (4) harvest-orange tile with a magnifying glass, (5) blossom-pink tile with a paintbrush, (6) berry-red tile with an open book. $SST"
g $SE/icons dock "$SHEET each icon is a $TILE with one simple object centered on it: (1) cream tile with a smiling round face whose left half is blossom pink and right half autumn orange, (2) leaf-green tile with a neat 3 by 3 grid of small rounded squares in the four season colors, (3) frost-blue tile with a gear with a small sun in its center, (4) deep evergreen tile with a small cream prompt symbol made of a right-pointing chevron and an underscore, (5) harvest-orange tile with a down arrow dropping into a little basket, (6) leaf-green tile with an open notebook and a pencil. $SST"
g $SE/icons animals "$SHEET (1) a cream $TILE with the cute face of a smiling red squirrel filling it, (2) an empty woven wicker basket with a tiny field mouse sitting on its rim, (3) a cute raccoon peeking out happily from a wicker basket overflowing with crumpled paper and autumn leaves, (4) a deep evergreen $TILE with a small round owl in a scarf next to a cream prompt chevron and underscore, (5) a frost-blue $TILE with a little hedgehog holding a wrench beside a gear, (6) a leaf-green $TILE with a bunny writing in an open notebook with a pencil. $SST"
g $SE/icons roles "$SHEET each icon is a $TILE with one simple object centered on it: (1) frost-blue tile with a small open sketchbook showing a landscape (photos), (2) harvest-orange tile with a little wooden guitar (music), (3) cream tile with a small paper calendar page showing four tiny season symbols (a blossom, a sun, a leaf, a snowflake) and no numbers, (4) berry-red tile with a sealed envelope with a heart (mail), (5) leaf-green tile with a little striped market stall with fruit (store), (6) evergreen tile with a small theater stage with red curtains (video). $SST"
wait
}
stage4() {
g $SE/icons squirrel "A sticker sheet of 6 separate small spot illustrations arranged in a neat 3 by 2 grid $SHEETBG, with wide empty space between them, each one isolated with no frame or border, each showing $SQ: $FRIEND6. Hazel looks exactly the same in all six. $SST"
g $SE/icons bunny "A sticker sheet of 6 separate small spot illustrations arranged in a neat 3 by 2 grid $SHEETBG, with wide empty space between them, each one isolated with no frame or border, each showing $BUN: $FRIEND6. Clover looks exactly the same in all six. $SST"
g $QU/icons folders1 "$QSHEET (1) a closed wooden treasure chest with gold trim, (2) a closed treasure chest with a tiny house emblem, (3) a closed treasure chest with a rolled scroll sticking out, (4) a closed treasure chest with a big green down arrow on it, (5) a closed treasure chest with a music note on it, (6) a closed treasure chest with a small framed landscape painting on it. $QST"
g $QU/icons folders2 "$QSHEET (1) a treasure chest with a film reel on it, (2) a treasure chest with a tiny computer screen on it, (3) an open treasure chest full of scrolls and gold coins, (4) an empty wooden barrel with iron bands, (5) a wooden barrel overflowing with crumpled paper scrolls, (6) a treasure chest with a small globe on it. $QST"
g $QU/icons files1 "$QSHEET each one a paper scroll page: (1) plain page with lines of writing, (2) page with a red wax seal, (3) page with a tiny landscape painting, (4) a small wooden crate (an archive), (5) page with blue curly braces (source code), (6) page with a music note. $QST"
g $QU/icons files2 "$QSHEET (1) a page with a red play triangle, (2) a page with a green table grid (spreadsheet), (3) a small wooden easel with a chart (presentation), (4) a page with a small gear, (5) a page with a glowing gold star (unknown file), (6) an iron-bound strongbox with a glowing blue gem (a drive). $QST"
wait
}
stage5() {
QT="each icon is a small square pixel-art item tile with a dark stone-grey border and a colored background, with one item centered on it:"
g $QU/icons settings1 "$QSHEET $QT (1) blue tile with a framed landscape painting, (2) red tile with a painter's palette, (3) cream tile with a feather quill and ink pot, (4) purple tile with a golden bell, (5) teal tile with three small wooden windows, (6) green tile with a small computer monitor. $QST"
g $QU/icons settings2 "$QSHEET $QT (1) blue tile with wifi waves above a cloud, (2) orange tile with a horn speaker with sound waves, (3) green tile with a glowing lantern, (4) cream tile with a small keyboard, (5) teal tile with a computer mouse, (6) red tile with two little hero faces side by side, one with a helmet and one with a wizard hat. $QST"
g $QU/icons settings3 "$QSHEET $QT (1) green tile with a globe, (2) blue tile with a crystal tower sending waves, (3) cream tile with a printing press, (4) orange tile with a magnifying glass, (5) purple tile with a magic paintbrush, (6) teal tile with an open spell book. $QST"
g $QU/icons dock "$QSHEET $QT (1) cream tile with a big compass, (2) green tile with a 3 by 3 grid of small colorful map squares, (3) grey tile with a sword crossed over a shield with a gear, (4) dark navy tile with a glowing green prompt chevron and underscore, (5) orange tile with a down arrow into a wooden crate, (6) green tile with an open quest journal and a quill. $QST"
g $QU/icons animals "$QSHEET (1) cream tile with a smiling chibi knight's helmet face with a red plume, (2) an empty wooden barrel with a tiny pixel mouse sitting on the lid, (3) a goblin peeking out happily from a barrel overflowing with scrolls, (4) dark navy tile with a little wizard owl next to a green prompt chevron and underscore, (5) grey tile with a dwarf blacksmith with a hammer beside a gear, (6) green tile with a bard cat writing in a journal with a quill. $QST"
g $QU/icons roles "$QSHEET $QT (1) blue tile with a small painting of mountains (photos), (2) orange tile with a lute (music), (3) cream tile with a calendar page showing moon phases and no numbers, (4) red tile with a sealed letter (mail), (5) green tile with a merchant's shop stall (store), (6) purple tile with a small theater stage with red curtains (video). $QST"
wait
}
stage6() {
QF6="(1) waving hello, (2) asleep by a small campfire, eyes closed, (3) holding a steaming mug, (4) holding a quest scroll checklist with ticked boxes, (5) sitting and reading an open map, (6) holding a small glowing lantern"
g $QU/icons knight "A sticker sheet of 6 separate pixel-art sprites arranged in a neat 3 by 2 grid on a plain flat light grey background, with wide empty space between them, each one isolated, each showing $KN: $QF6. Sir Clank looks exactly the same in all six. $QST"
g $QU/icons slime "A sticker sheet of 6 separate pixel-art sprites arranged in a neat 3 by 2 grid on a plain flat light grey background, with wide empty space between them, each one isolated, each showing $SL: $QF6. Jelly looks exactly the same in all six. $QST"
R="Redraw the attached picture as the same place in"
K="keeping the exact same composition, cottage, oak tree, bridge, stream and hills in the same places. $LAY $SST"
g $SE/walls summer_day "$R summer, $K Summer: the oak in deep full green, sunflowers and wildflowers, tall golden grass, butterflies, a warm bright blue sky with big white clouds."
g $SE/walls autumn_day "$R autumn, $K Autumn: the oak in orange, red and golden leaves, fallen leaves on the ground, pumpkins by the cottage door, apples on the trees, a soft golden afternoon sky."
g $SE/walls winter_day "$R winter, $K Winter: everything covered in soft snow, the oak bare with snow on its branches, icicles on the roof, the stream partly frozen, a snowman by the fence, gently falling snow, a pale blue-grey winter sky."
g $SE paper "A seamless flat background texture of soft warm cream watercolor paper, very subtle grain, evenly lit, no objects, no borders, no text, nothing else in the picture."
wait
}
night_se() {
N="Redraw the attached picture as the same scene at night, keeping the exact same composition with everything in the same places. Change only the time of day: a deep soft indigo-blue night sky with small stars and a round cream moon, warm golden light glowing from the cottage windows,"
E="Keep it soft, warm and cozy, not dark or gloomy. Keep the top eighth plain sky, the left third calm and the bottom fifth calm. $SST"
g $SE/walls spring_night "$N fireflies over the blossoms. $E" $SE/walls/spring_day.png
g $SE/walls summer_night "$N fireflies over the meadow and the moon reflected in the stream. $E" $SE/walls/summer_day.png
g $SE/walls autumn_night "$N a glowing carved pumpkin lantern by the door and falling leaves in the moonlight. $E" $SE/walls/autumn_day.png
g $SE/walls winter_night "$N moonlit snow sparkling, the snowman with a small lantern and gently falling snow. $E" $SE/walls/winter_day.png
g $SE/walls allyear_night "$N each season's part glowing softly in the moonlight. $E" $SE/walls/allyear_day.png
g $QU paper "A seamless flat background texture of light warm stone-grey pixel-art tiles with very subtle dithering, evenly lit, no objects, no borders, no text, nothing else in the picture."
wait
}
night_qu() {
N="Redraw the attached pixel-art picture as the same scene at night, keeping the exact same composition with everything in the same places and the same crisp pixel-art style. Change only the time of day: a deep navy pixel night sky with pixel stars and a round moon,"
E="Keep it bright and cozy, not dark or gloomy. Keep the top eighth plain sky, the left third calm and the bottom fifth calm. $QST"
g $QU/walls village_night "$N warm lit windows in the houses and the castle, a small campfire by the lake, the moon reflected in the water. $E" $QU/walls/village_day.png
g $QU/walls castle_night "$N torches burning along the walls and gate, lit windows in the towers. $E" $QU/walls/castle_day.png
g $QU/walls dungeon_night "$N the blue crystals glowing brightly, fireflies along the path. $E" $QU/walls/dungeon_day.png
g $QU/walls port_night "$N the lighthouse beam shining, lit windows in the houses and lanterns on the ships, the moon reflected in the sea. $E" $QU/walls/port_day.png
g $QU/walls sky_night "$N glowing lanterns on the airship and in the temple, the clouds lit silver by the moon. $E" $QU/walls/sky_day.png
g $QU/walls inn_night "$N warm glowing inn windows, a lantern by the door and gently falling snow. $E" $QU/walls/inn_day.png
wait
}
for s in ${@:-stage1 stage2 stage3 stage4 stage5 stage6 night_se night_qu}; do echo "== $s $(date +%T)"; $s; done
echo "ALL DONE $(date +%T)"
