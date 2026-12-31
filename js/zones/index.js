// The five zones. Each file: { look, buildScenery(), anomalies: [30] }
import woods from './woods.js';
import swamp from './swamp.js';
import pines from './pines.js';
import frost from './frost.js';
import fields from './fields.js';
export const PACKS = { woods, swamp, pines, frost, fields };
export const ANOMALY = {}, CATALOG = {};
for (const z in PACKS) CATALOG[z] = PACKS[z].anomalies.map(a => (a.zone = z, ANOMALY[a.id] = a, { id: a.id, name: a.name, rarity: a.rarity, kind: a.kind, blurb: a.blurb, zone: z }));
