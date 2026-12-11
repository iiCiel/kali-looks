#!/bin/bash
# How the Adventure Tale art was made: ChatGPT image generation through the Codex CLI
# (gen2.sh <dir> <name> "<prompt>" [reference] runs: codex exec ... "Use your image generation
# tool to create ONE image and save it in this folder as NAME.png ..."). Day pictures first,
# then each night picture redrawn from its day one. Cut with cut-art.sh, then 1920x1080 jpg.
# Adventure Tale art: icon sheets, desktop friends, wallpapers (day), parchment
# usage: art-prompts.sh all   (GEN=path/to/gen2.sh, ART_DIR=where the pictures go)
A=${ART_DIR:-$HOME/adventure-art}; D=$A/icons; W=$A/walls; G=${GEN:-gen2.sh}
mkdir -p "$D" "$W"
STYLE="Style: warm hand-painted adventure storybook illustration, like the pictures in a classic illustrated adventure tale and an old explorer's map: soft watercolor washes in deep teal, forest green, sea blue, warm terracotta, burgundy and antique gold over warm parchment tones, light paper-grain texture, fine sepia-ink outlines, gentle golden light, charming, cozy and full of wonder, never dark or scary. No text, no letters, no numbers, no logos, no UI."
SHEET="A sticker sheet of 6 separate icons arranged in a neat 3 by 2 grid on a plain flat warm parchment-cream background, with wide empty space between them, each one isolated with no frame or border, all six drawn at the same size and from the same straight-on front view so they work together as a computer icon set, bold simple readable shapes that still read when small:"
TILE="macOS-style rounded-square app tile (squircle)"
LAY="Keep the top eighth plain sky (a menu bar sits there), keep the left third calm and open (widgets sit there), and keep the bottom fifth calm and simple (a row of app icons sits there); put the main scene in the middle and right."
FOX="Juniper, a small round fluffy orange fox kit with a cream chest and tail tip, big sparkly dark eyes, a little forest-green explorer's scarf and a tiny tan explorer hat with a small feather"
DRAGON="Ember, a small round friendly baby dragon, soft teal with a cream belly, tiny gold horns, little rounded wings and big sparkly eyes"
FRIEND6="(1) waving one paw hello, (2) asleep curled up on a small patchwork blanket, eyes closed, (3) holding a steaming mug of cocoa with both paws, (4) holding an unrolled parchment checklist with ticked boxes, (5) sitting and reading an unfolded treasure map, (6) holding a small glowing brass lantern"
g() { $G "$@" & }
batch1() {
g $D folders1 "$SHEET each one a closed file folder made of tan leather with small brass corner caps: (1) plain, (2) with a tiny cozy cottage emblem stamped in gold on its front, (3) with a rolled parchment scroll peeking out of the top, (4) with a big deep-teal downward arrow on its front, (5) with a gold music note on its front, (6) with a tiny watercolor landscape of a hill and sun pinned to its front. $STYLE"
g $D folders2 "$SHEET (1) a tan leather folder with a small film reel on its front, (2) a tan leather folder with a tiny brass-framed computer screen on its front, (3) an open tan leather folder seen from the front with parchment pages and a folded map inside, (4) an empty small wooden barrel with iron bands and a lid, (5) the same wooden barrel overflowing with crumpled parchment and an old map, (6) a tan leather folder with a small globe on its front. $STYLE"
g $D files1 "$SHEET each one an aged parchment page with a folded top-right corner: (1) plain page with lines of sepia ink handwriting, (2) page with a burgundy ribbon and a round wax seal, (3) page showing a tiny watercolor landscape of mountains, (4) a small wooden treasure chest with brass bands (an archive), (5) page with deep-teal curly braces and ink lines (source code), (6) page with a gold music note. $STYLE"
g $D files2 "$SHEET (1) a parchment page with a terracotta play triangle, (2) a parchment page with a forest-green ledger table grid (spreadsheet), (3) a small wooden easel holding a chart (presentation), (4) a parchment page with a small brass gear, (5) a parchment page with a small glowing gold star (unknown file), (6) a sturdy iron-bound strongbox with a small glowing teal gem on its front (a drive). $STYLE"
g $D settings1 "$SHEET each icon is a $TILE filled with a warm watercolor color, with one simple object centered on it: (1) deep teal tile with a tiny framed landscape painting, (2) terracotta tile with a painter's palette with dabs of color, (3) parchment tile with a feather quill and an ink pot, (4) burgundy tile with a little brass bell, (5) sea-blue tile with three overlapping small wooden-framed windows, (6) forest-green tile with a small brass-framed computer monitor. $STYLE"
g $D settings2 "$SHEET each icon is a $TILE filled with a warm watercolor color, with one simple object centered on it: (1) sea-blue tile with curved gold wifi waves above a small cloud, (2) terracotta tile with a brass horn speaker sending sound waves, (3) forest-green tile with a glowing brass lantern, (4) parchment tile with a small keyboard, (5) teal tile with a computer mouse, (6) burgundy tile with two friendly explorer faces side by side, one with a hat and one with a hood. $STYLE"
wait
}
batch2() {
g $D settings3 "$SHEET each icon is a $TILE filled with a warm watercolor color, with one simple object centered on it: (1) forest-green tile with a brass globe on a stand, (2) deep teal tile with a radio antenna tower sending small waves, (3) parchment tile with a little printing press printing a page, (4) terracotta tile with a brass magnifying glass, (5) burgundy tile with a paintbrush, (6) sea-blue tile with an open leather-bound book. $STYLE"
g $D dock "$SHEET each icon is a $TILE with one simple object centered on it: (1) parchment tile with a big brass compass rose, (2) deep teal tile with a neat 3 by 3 grid of small rounded map tiles in different warm colors, (3) slate-teal tile with two interlocking brass gears, (4) deep navy tile with a small gold prompt symbol made of a right-pointing chevron and an underscore, (5) terracotta tile with a down arrow dropping into a small wooden crate, (6) forest-green tile with an open journal and a feather quill. $STYLE"
g $D animals "$SHEET (1) a warm parchment $TILE with the cute face of a smiling orange fox wearing a tiny tan explorer hat, filling the tile, (2) an empty small wooden barrel with iron bands and a lid, with a tiny grey mouse in a red bandana sitting on the lid, (3) a cute raccoon in a little pirate hat peeking out happily from a wooden barrel overflowing with crumpled parchment and maps, (4) a deep navy $TILE with a small round owl wearing a captain's hat next to a gold prompt chevron and underscore, (5) a slate-teal $TILE with a little beaver holding a wrench beside brass gears, (6) a forest-green $TILE with a badger writing in an open journal with a feather quill. $STYLE"
g $D roles "$SHEET each icon is a $TILE with one simple object centered on it: (1) sea-blue tile with a small open watercolor sketchbook showing mountains (photos), (2) terracotta tile with a lute (music), (3) parchment tile with a small parchment calendar page showing moon phases and no numbers, (4) burgundy tile with a sealed letter with a gold wax seal (mail), (5) forest-green tile with a little striped merchant's market stall (store), (6) deep teal tile with a small theater stage with red curtains (video). $STYLE"
g $D foxfriend "A sticker sheet of 6 separate small spot illustrations arranged in a neat 3 by 2 grid on a plain flat warm parchment-cream background, with wide empty space between them, each one isolated with no frame or border, each showing $FOX: $FRIEND6. Juniper looks exactly the same in all six. $STYLE"
g $D dragonfriend "A sticker sheet of 6 separate small spot illustrations arranged in a neat 3 by 2 grid on a plain flat warm parchment-cream background, with wide empty space between them, each one isolated with no frame or border, each showing $DRAGON: $FRIEND6. Ember looks exactly the same in all six. $STYLE"
wait
}
batch3() {
g $W island_day "A wide 16:9 landscape desktop wallpaper: a treasure island adventure, a little wooden sailing ship with cream sails heading toward a lush tropical island on the right with palm trees, a rocky arch, a tiny lookout tower and a waterfall, a calm turquoise sea with gentle waves, seabirds, a warm golden morning sky with soft clouds. $LAY $STYLE"
g $W mountain_day "A wide 16:9 landscape desktop wallpaper: a winding mountain path leading up to a small castle with teal-roofed towers on a far peak on the right, pine forests, a tall waterfall, a little stone bridge, a tiny traveler with a backpack and walking stick on the path, soft misty valleys, a warm clear sky. $LAY $STYLE"
g $W dragon_day "A wide 16:9 landscape desktop wallpaper: a peaceful hidden valley with ancient overgrown stone ruins on the right, a friendly sleepy teal dragon curled on a small hill of gold coins among the ruins, wildflowers, a gentle river, distant blue mountains, a warm golden afternoon sky. $LAY $STYLE"
g $W skyship_day "A wide 16:9 landscape desktop wallpaper: a charming wooden airship with patched cream balloon sails and little propellers flying over soft clouds on the right, small floating lanterns, a distant town with spires on a hill far below, birds, a bright warm sky. $LAY $STYLE"
g $W forest_day "A wide 16:9 landscape desktop wallpaper: an old forest road through giant ancient trees, a colorful little caravan wagon pulled by a pony on the right, a mossy stone bridge over a stream, a wooden signpost with blank arrows, dappled golden sunlight, mushrooms and ferns. $LAY $STYLE"
g $W desert_day "A wide 16:9 landscape desktop wallpaper: a desert oasis adventure, a sandy-gold ancient temple with columns on the right, palm trees around a turquoise pool, a small camel caravan with colorful bags, soft sand dunes, a warm peach-and-gold sky. $LAY $STYLE"
wait
}
batch4() {
g $A paper "A seamless flat background texture of warm aged parchment paper, very subtle grain and soft faint stains, evenly lit, no objects, no borders, no text, nothing else in the picture, 16:9."
wait
}

# --- night versions, each redrawn from its day picture ---
night() {
N="Redraw the attached picture as the same scene at night, keeping the exact same composition with everything in the same places. Change only the time of day: a deep soft indigo-to-teal night sky with many small stars and a round golden moon,"
E="Keep it warm, soft and charming, not dark or gloomy. Keep the top eighth plain sky, the left third calm and the bottom fifth calm. $STYLE"
declare -A D
D[island]="the moon reflected on the calm sea, warm lantern light in the ship's windows and in the lookout tower, a few fireflies near the palms."
D[mountain]="warm lit windows in the castle towers, the traveler carrying a small glowing lantern on the path, the waterfall shining in the moonlight."
D[dragon]="the dragon still asleep on its gold, the gold softly glowing, fireflies among the ruins and wildflowers, the river shining in the moonlight."
D[skyship]="the airship's lanterns and windows glowing warmly, many small floating lanterns glowing in the sky, the distant town's windows lit far below."
D[forest]="the caravan's windows and its little lantern glowing warmly, the pony resting, fireflies along the road and over the stream, glowing mushrooms."
D[desert]="the temple lit by warm torches, the oasis pool reflecting the moon, the camels resting by a small campfire."
for n in island mountain dragon skyship forest desert; do
  $G $W ${n}_night "$N ${D[$n]} $E" $W/${n}_day.png &
done
wait
}
case $1 in 1) batch1;; 2) batch2;; 3) batch3;; 4) batch4;; night) night;; all) batch1; batch2; batch3; batch4; night;; esac
