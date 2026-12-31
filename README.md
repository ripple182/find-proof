# Find Proof
A 3D first-person game for the browser. You start at a ranger lodge in the woods, walk through an archway into one of five zones, take photos of friendly anomalies and monsters, sell them to Ranger Bob, upgrade your gear and fill your scrapbook.

Run `npm start`, then open http://localhost:5174 (no install needed, three.js is in `vendor/`).

- `js/data.js`: all tuning (zones, rarities, prices, gear, flasks, scrapbook bonus). Start here to change the game.
- `js/game.js`: the game loop, walking, camera, taking photos, saving.
- `js/zones/*.js`: one file per zone (look, scenery, 30 anomalies): `woods`, `swamp`, `pines`, `frost`, `fields`. `js/zones/index.js` puts them together.
- `js/lodge.js`: the lodge, the clearing and Ranger Bob. `js/arch.js`: the archways. `js/hands.js`: your arms with the lantern and the camera.
- `js/ui.js`, `style.css`: everything on the screen (joystick, buttons, shop, scrapbook, backpack, title).
- `js/audio.js`: all sound and music, made in code with WebAudio, no sound files.
- `js/kit.js`: simple shapes and `bake()`, which merges them so they draw fast. `js/fx.js`: particles.
- `js/update.js`: the "Update ready" button. Run `node tools/release.mjs` before publishing so players are told.
- `preview.html`: shows the anomalies of a zone, its scenery or the lodge without playing. The addresses are at the top of the file.
- `tools/shot.mjs`: screenshots of any page. `tools/icon.mjs`: draws the app icon. Both are only for development.

Play it at https://ripple182.github.io/find-proof/ . On an Android tablet, open that address in Chrome and choose Add to Home screen.

three.js (MIT) is in `vendor/`. The fonts Lilita One and Nunito (SIL Open Font License) are in `fonts/`.
