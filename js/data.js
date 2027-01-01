// All tuning lives here: zones, rarities, prices, upgrades. No three.js.
export const ZONE_R = 80;            // every zone is a flat disc with this radius
export const EYE = 2.6;              // eye height. A person is about 3 units tall.
export const ALIVE = 18;             // anomalies out at the same time in a zone
export const ZONES = [
  { id: 'woods', name: 'Whispering Woods', color: '#a9b98a', tip: 'The oaks are listening.' },
  { id: 'swamp', name: 'Misty Swamp', color: '#8fb3a2', tip: 'Something moves under the water.' },
  { id: 'pines', name: 'Deep Pine Woods', color: '#a3b4c6', tip: 'Not every trunk here is a tree.' },
  { id: 'frost', name: 'Frosty Pines', color: '#c9dbe6', tip: 'The tracks stop, but nobody came back.' },
  { id: 'fields', name: 'Hollow Fields', color: '#cda46a', tip: 'Nobody has farmed here for years.' },
  { id: 'carnival', name: 'Creepy Carnival', color: '#c07a6a', tip: 'The fair closed. The music did not stop.' },
  { id: 'factory', name: 'Abandoned Waste Factory', color: '#a3b05c', tip: 'They left in a hurry. Something stayed.' },
  { id: 'rooms', name: 'The Rooms Below', color: '#a9868c', tip: 'Somebody built our world again down here. They got it wrong.' },
];
export const ZONE = Object.fromEntries(ZONES.map(z => [z.id, z]));
export const RARITIES = ['common', 'rare', 'epic', 'legendary', 'secret'];
export const RARITY = {
  common: { name: 'Common', color: '#a9b98a', pay: 20, weight: 60 },
  rare: { name: 'Rare', color: '#7fa9c4', pay: 50, weight: 26 },
  epic: { name: 'Epic', color: '#a58bc4', pay: 140, weight: 10 },
  legendary: { name: 'Legendary', color: '#d6a63e', pay: 400, weight: 3.2 },
  secret: { name: 'Secret', color: '#c4483f', pay: 1500, weight: .9 },
};
export const STAR_PAY = [0, 1, 1.5, 2];   // by star count: 1 to 3
// Upgrades sold by Ranger Bob. levels[i] = {name, cost, v} ; v is the value the game uses.
export const GEAR = {
  camera: { name: 'Camera', what: 'Photos sell for', unit: 'x', levels: [
    { name: 'Old Box Camera', cost: 0, v: 1 }, { name: 'Pocket Camera', cost: 250, v: 1.5 }, { name: 'Ranger Camera', cost: 900, v: 2.2 }, { name: 'Night Camera', cost: 3000, v: 3.2 },
    { name: 'Pro Camera', cost: 9000, v: 4.5 }, { name: 'Spirit Camera', cost: 25000, v: 6.5 }, { name: 'Golden Camera', cost: 80000, v: 10 }] },
  lens: { name: 'Lens', what: 'Take photos from', unit: ' m', levels: [
    { name: 'Scratched Lens', cost: 0, v: 16 }, { name: 'Clean Lens', cost: 150, v: 20 }, { name: 'Long Lens', cost: 600, v: 24 }, { name: 'Zoom Lens', cost: 2200, v: 29 }, { name: 'Owl Lens', cost: 8000, v: 35 }, { name: 'Moon Lens', cost: 30000, v: 42 }] },
  lantern: { name: 'Lantern', what: 'Light reaches', unit: ' m', levels: [
    { name: 'Rusty Lantern', cost: 0, v: 16, luck: 1 }, { name: 'Camp Lantern', cost: 200, v: 20, luck: 1.3 }, { name: 'Brass Lantern', cost: 800, v: 25, luck: 1.7 }, { name: 'Firefly Lantern', cost: 3000, v: 30, luck: 2.2 }, { name: 'Ghost Lantern', cost: 10000, v: 36, luck: 3 }, { name: 'Star Lantern', cost: 35000, v: 44, luck: 4 }] },
  backpack: { name: 'Backpack', what: 'Holds', unit: ' photos', levels: [
    { name: 'Paper Bag', cost: 0, v: 5 }, { name: 'School Bag', cost: 120, v: 8 }, { name: 'Hiking Pack', cost: 450, v: 12 }, { name: 'Ranger Pack', cost: 1500, v: 16 }, { name: 'Big Trail Pack', cost: 5000, v: 22 }, { name: 'Explorer Pack', cost: 16000, v: 30 }, { name: 'Bottomless Pack', cost: 50000, v: 40 }] },
  boots: { name: 'Boots', what: 'Walk speed', unit: '', levels: [
    { name: 'Old Sneakers', cost: 0, v: 8 }, { name: 'Rubber Boots', cost: 100, v: 9.3 }, { name: 'Hiking Boots', cost: 400, v: 10.6 }, { name: 'Trail Boots', cost: 1400, v: 12 }, { name: 'Wolf Boots', cost: 4500, v: 13.5 }, { name: 'Wind Boots', cost: 14000, v: 15 }, { name: 'Rocket Boots', cost: 45000, v: 17 }] },
};
export const GEAR_IDS = Object.keys(GEAR);
export const FLASKS = {
  cocoa: { name: 'Hot Cocoa', cost: 60, secs: 60, color: '#ff8a5c', desc: 'Run much faster for 60 seconds.' },
  owl: { name: 'Owl Eye Tea', cost: 90, secs: 60, color: '#6fe3c1', desc: 'Shows where every anomaly is hiding for 60 seconds.' },
  lucky: { name: 'Lucky Cider', cost: 120, secs: 60, color: '#ffd23c', desc: 'Photos you take are worth double for 60 seconds.' },
};
export const FLASK_IDS = Object.keys(FLASKS), FLASK_MAX = 9;
export const PAGE_BONUS = { 10: 500, 20: 2500, 30: 10000 };   // coins for finding this many in one zone
export const fmt = n => { n = Math.floor(n || 0); if (n < 10000) return String(n).replace(/\B(?=(\d{3})+$)/g, ','); const u = [[1e9, 'B'], [1e6, 'M'], [1e3, 'K']].find(q => n >= q[0]); const v = n / u[0]; return (v >= 100 ? Math.floor(v) : Math.floor(v * 10) / 10) + u[1]; };
