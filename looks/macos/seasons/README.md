# Seasons (on macOS Tahoe)

The macOS Tahoe look, still laid out like a Mac, dressed as one cozy little valley that
follows the year: a stone cottage under a huge oak, a stream and a stone bridge, painted
in soft watercolor. All the art is made with ChatGPT.

| Part | What it looks like |
|---|---|
| Wallpapers | **Spring Valley** (blossoms, lambs), **Summer Valley** (sunflowers), **Autumn Valley** (golden leaves, pumpkins), **Winter Valley** (snow, a snowman), and **All Year Round** (the four seasons in one picture). Each has a night version for dark mode (stars, a moon, the cottage windows lit). |
| Follows the date | The valley shows the season it is: winter in December to February, spring in March to May, summer in June to August, autumn in September to November. A daily timer (`kali-looks-skin-season.timer`, in the Tahoe session only) moves it on; it only touches the four valley pictures, so All Year Round or a wallpaper you picked yourself stays. |
| Icons | Kraft-paper folders with a seasonal touch, cream paper files, a crate of apples for archives, wicker baskets for the trash (a field mouse on the empty one, a raccoon in the leaves when it's full), watercolor tiles for System Settings, and the Dock: a squirrel for Finder, an owl in a scarf for Terminal, a hedgehog for Settings, a bunny for Notes. Apps that have their own brand keep it. (theme `Seasons-Icons` / `-dark`) |
| Windows | Warm cream title bars with berry, amber and moss buttons and Lora titles. Dark mode: a winter night in slate blue with lantern-amber highlights. |
| Controls | Russet (autumn-leaf) selections, checkboxes and sliders, cream menus. |
| Menu bar and Control Center | Cream tiles, Nunito text, russet where macOS uses blue. |
| Desktop friend | **Hazel** the squirrel (right-click to switch to **Clover** the bunny): a warm drink in the morning, a wave by day, a book in the evening, a lantern late, curled up asleep at night. |
| Also | Start-up splash with Hazel and a greeting for the season, the lock screen, Reminders in russet with Hazel asleep in an empty list, a Seasons Terminal, Nunito and Lora fonts (SIL OFL, in `fonts/`). |

Switch to it in **Control Center → Look** (or Launchpad → **Desktop Look**, or
`looks skin seasons`). The machinery is shared with the other skins: see
[Storybook's README](../storybook/README.md) ("How it works").

## The art

`tools/art-prompts.sh` has every prompt (Seasons and Pixel Quest). The four valley
pictures are one composition: spring was drawn first and summer, autumn and winter were
redrawn from it, so only the season changes; each night version is redrawn from its day
one. Icons and the friends come as 3×2 sticker sheets cut by
`../storybook/tools/cut-skin.sh`.
