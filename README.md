# Find Proof
A realistic, eerie 3D first-person game for the browser. Scary like a good ghost story: nothing attacks, no blood. You start at a ranger lodge in the woods, walk through an archway into one of seven zones, or turn the red wheel of the old bunker and go down into the eighth, photograph the things that live there, sell the proof to Ranger Bob, upgrade your gear and fill your scrapbook.

Run `npm start`, then open http://localhost:5174 (no install needed, three.js is in `vendor/`).

- `js/data.js`: all tuning (zones, rarities, prices, gear, flasks, scrapbook bonus). Start here to change the game.
- `js/game.js`: the game loop, walking, camera, taking photos, saving.
- `js/zones/*.js`: one file per zone (light, fog, ground, scenery): `woods`, `swamp`, `pines`, `frost`, `fields`, `carnival`, `factory`, `rooms` (The Rooms Below, under the bunker). `js/zones/index.js` puts them together with the 30 anomalies of each zone from `assets/creatures/<zone>.json`.
- `js/lodge.js`: the lodge, the clearing and Ranger Bob. `js/arch.js`: the archways. `js/bunker.js`: the bunker with its wheel, door and stairs, and the foot of the stairs below. `js/hands.js`: your arms with the lantern and the camera.
- `js/ui.js`, `style.css`: everything on the screen (joystick, buttons, shop, scrapbook, backpack, title).
- `js/audio.js`: all sound and music, made in code with WebAudio, no sound files.
- `js/engine.js`: light, fog, ground, scenery, creatures and photos (the API is at the top of the file). It lowers the quality by itself on a slow tablet.
- `art/`: how the models are made. `BIBLE.md` lists all 240 anomalies and the rules, `COOKBOOK.md` shows how to make one, `python art/build.py <zone> [name]` builds them (needs Blender 5.2). `CREDITS.md` lists the sources.
- `js/update.js`: the "Update ready" button. Run `node tools/release.mjs` before publishing so players are told.
- `creature.html?zone=woods`: shows the anomalies of a zone without playing (`&day=1` for daylight).

Play it at https://ripple182.github.io/find-proof/ . On an Android tablet, open that address in Chrome and choose Add to Home screen.

three.js (MIT) is in `vendor/`. The fonts Special Elite (Apache 2.0) and Barlow Condensed (SIL Open Font License) are in `fonts/`. Photo textures and scenery are CC0, mostly from Poly Haven. The first, cartoon version is the git tag `cartoon-v1`.
