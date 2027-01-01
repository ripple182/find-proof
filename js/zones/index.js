// The eight zones. js/zones/<id>.js: { look, env, build(E), home? }. home: 'stairs' = the way back is the foot of the bunker stairs, not an arch. The anomalies come from assets/creatures/<id>.json, built by art/.
import woods from './woods.js';
import swamp from './swamp.js';
import pines from './pines.js';
import frost from './frost.js';
import fields from './fields.js';
import carnival from './carnival.js';
import factory from './factory.js';
import rooms from './rooms.js';
export const PACKS = { woods, swamp, pines, frost, fields, carnival, factory, rooms };
export const ANOMALY = {}, CATALOG = {};
await Promise.all(Object.keys(PACKS).map(async z => { const r = await fetch(`assets/creatures/${z}.json`), list = r.ok ? await r.json() : []; PACKS[z].anomalies = CATALOG[z] = list; for (const a of list) { a.zone = z; ANOMALY[a.id] = a; } }));
