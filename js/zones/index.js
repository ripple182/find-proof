// The five zones. js/zones/<id>.js: { look, env, build(E) }. The anomalies come from assets/creatures/<id>.json, built by art/.
import woods from './woods.js';
import swamp from './swamp.js';
import pines from './pines.js';
import frost from './frost.js';
import fields from './fields.js';
export const PACKS = { woods, swamp, pines, frost, fields };
export const ANOMALY = {}, CATALOG = {};
await Promise.all(Object.keys(PACKS).map(async z => { const r = await fetch(`assets/creatures/${z}.json`), list = r.ok ? await r.json() : []; PACKS[z].anomalies = CATALOG[z] = list; for (const a of list) { a.zone = z; ANOMALY[a.id] = a; } }));
