# assets/env/: 92 files, 14.6 MB (made by art/env_scan.py, then art/env.py)
y up, foot on y = 0, one mesh per file with 1-3 materials: instance the primitives (each tree is 2 draws, mangroves 3).
Untextured materials with a BIBLE name (`bark wood stone straw snow ice mud fur black`) get the shared photo material; they have UVs (about 0.3 repeats per unit) and vertex colour (tint x shade). `foliage_*` are alpha-cut cards with their own photo texture (MASK; both sides are modelled with the same normal, so keep material.side = FrontSide; normals point out of the crown): keep the map, let them sway in the shader. `scan_*` are Poly Haven scans with own WebP colour and normal map: leave them as they are. `collide` = radius around the centre (0 = walk through, or put your own box). index.json: name -> r, h, tris, collide.
Every tree has `<name>_far` (use beyond about 35 units; same trunk place, height and width; the oaks', dead trees' and mangroves' branches differ, so swap in the fog).

name | size x, y, z | triangles | collider | file | use
oak_a | 16.6 x 16.6 x 12.7 | 5508 | 1.2 | 230 KB | old oak, brown leaves; woods
oak_a_far | 17.6 x 16.5 x 14.2 | 778 | 0 | 67 KB | far version, beyond about 35 units
oak_b | 20.9 x 21.2 x 19.3 | 6770 | 1.45 | 275 KB | biggest oak, landmark; woods
oak_b_far | 21.2 x 21.1 x 14.6 | 642 | 0 | 62 KB | far version, beyond about 35 units
oak_c | 13.6 x 15.4 x 12.0 | 5496 | 0.8 | 229 KB | younger oak, fills gaps; woods
oak_c_far | 13.0 x 15.4 x 15.1 | 642 | 0 | 62 KB | far version, beyond about 35 units
pine_a | 9.2 x 26.6 x 9.6 | 3524 | 0.75 | 221 KB | tall bare trunk, crown on top; pines
pine_a_far | 9.5 x 26.6 x 9.4 | 384 | 0 | 111 KB | far version, beyond about 35 units
pine_b | 6.7 x 23.6 x 6.6 | 2632 | 0.65 | 186 KB | thinner pine, higher crown; pines
pine_b_far | 6.5 x 23.6 x 6.7 | 304 | 0 | 107 KB | far version, beyond about 35 units
pine_c | 8.5 x 20.6 x 8.3 | 3376 | 0.7 | 243 KB | dark spruce, branches low; pines, woods edge
pine_c_far | 8.7 x 20.6 x 8.0 | 464 | 0 | 140 KB | far version, beyond about 35 units
snowpine_a | 9.9 x 21.6 x 9.6 | 4032 | 0.75 | 297 KB | snow-loaded spruce; frost
snowpine_a_far | 9.9 x 21.6 x 9.5 | 528 | 0 | 172 KB | far version, beyond about 35 units
snowpine_b | 7.8 x 15.6 x 7.4 | 2816 | 0.6 | 251 KB | smaller snowy spruce; frost
snowpine_b_far | 8.1 x 15.6 x 7.7 | 400 | 0 | 167 KB | far version, beyond about 35 units
dead_a | 17.8 x 17.8 x 18.9 | 8206 | 0.9 | 287 KB | dead bare tree; all zones
dead_a_far | 16.3 x 17.9 x 13.8 | 458 | 0 | 18 KB | far version, beyond about 35 units
dead_b | 14.1 x 17.9 x 13.8 | 8206 | 0.7 | 287 KB | tall dead tree; all zones
dead_b_far | 13.3 x 17.9 x 17.2 | 386 | 0 | 15 KB | far version, beyond about 35 units
mangrove_a | 12.5 x 19.9 x 15.3 | 8478 | 1.7 | 397 KB | on stilt roots, hanging moss; swamp
mangrove_a_far | 16.6 x 19.9 x 13.8 | 830 | 0 | 125 KB | far version, beyond about 35 units
mangrove_b | 13.2 x 18.0 x 13.6 | 8402 | 1.5 | 394 KB | smaller mangrove; swamp
mangrove_b_far | 15.1 x 18.1 x 14.2 | 830 | 0 | 125 KB | far version, beyond about 35 units
grass_a | 1.6 x 1.4 x 1.6 | 28 | 0 | 80 KB | grass clump, instance hundreds; woods, swamp, fields
grass_b | 2.0 x 2.1 x 2.6 | 28 | 0 | 93 KB | tall dry grass; fields, pines, frost
grass_low | 0.7 x 0.7 x 1.4 | 16 | 0 | 80 KB | low cheap grass, 8 triangles
corn_a | 3.0 x 4.2 x 2.9 | 1068 | 0 | 149 KB | clump of 5 dry corn stalks, set about 1.4 apart; fields
corn_b | 2.4 x 3.8 x 2.9 | 776 | 0 | 135 KB | second corn clump; fields
reeds_a | 2.7 x 3.5 x 2.7 | 1008 | 0 | 50 KB | cattail reeds; swamp
reeds_b | 1.9 x 2.7 x 2.1 | 720 | 0 | 37 KB | low reeds; swamp
moss_hang | 1.2 x 2.2 x 1.1 | 12 | 0 | 55 KB | hanging moss, origin at the top: hang it under branches
hay_round | 2.0 x 3.2 x 3.1 | 412 | 1.15 | 112 KB | big round bale; fields
hay_box | 2.5 x 1.8 x 1.9 | 212 | 0.95 | 107 KB | small square bale, can be stacked (1.0 high); fields
fence_a | 4.4 x 2.4 x 0.4 | 540 | 0 | 21 KB | fence piece along x, 4 units between posts
fence_b | 4.5 x 2.3 x 0.4 | 540 | 0 | 21 KB | broken fence piece, same length
well | 3.0 x 3.6 x 2.5 | 7556 | 1.35 | 284 KB | stone well, black inside; fields
snow_mound_a | 5.9 x 0.8 x 4.4 | 384 | 0 | 11 KB | low snow drift; frost
snow_mound_b | 3.1 x 0.6 x 2.6 | 384 | 0 | 11 KB | small drift; frost
mud_mound | 4.5 x 0.5 x 2.8 | 384 | 0 | 11 KB | wet mud hump; swamp
icicles | 2.6 x 1.0 x 0.2 | 216 | 0 | 9 KB | row of icicles 2.5 wide, origin at the top; frost, eaves
pier | 2.4 x 2.1 x 4.1 | 1532 | 0 | 60 KB | old plank walkway 2.3 wide, 4 long along z, top at 0.66, posts go 1.2 below; swamp
logwall | 6.0 x 4.8 x 0.6 | 1260 | 0 | 40 KB | log wall piece 6 wide (x), 4.8 high, 0.6 thick; lodge, set every 6
logwall_short | 2.0 x 4.8 x 0.6 | 1260 | 0 | 40 KB | same, 2 wide, beside doors and windows; lodge
logpost | 0.7 x 5.0 x 0.7 | 72 | 0.4 | 3 KB | corner post 4.9 high; lodge
floor | 4.0 x 0.1 x 4.0 | 2160 | 0 | 81 KB | plank floor 4 x 4, top at y = 0, planks along x; lodge
counter | 5.2 x 1.9 x 1.3 | 1728 | 0 | 65 KB | Bob's counter 5.2 wide, 1.85 high, front to +z; lodge
fireplace | 4.3 x 5.2 x 1.8 | 8304 | 1.9 | 313 KB | stone fireplace with chimney 5.1 high, front to +z, put the fire light at (0, 0.6, 0.2); lodge
barrel | 1.3 x 1.5 x 1.3 | 2200 | 0.54 | 171 KB | barrel
boulder_a | 4.3 x 3.2 x 4.2 | 2200 | 1.8 | 259 KB | bare boulder; pines, fields
boulder_a_snow | 4.3 x 3.4 x 4.2 | 3268 | 1.8 | 287 KB | bare boulder; pines, fields, snow on top; frost
boulder_b | 2.4 x 1.9 x 3.5 | 1800 | 1.46 | 197 KB | tall bare boulder
branches_dry | 2.0 x 0.6 x 2.4 | 2599 | 0 | 201 KB | dry branches
bucket | 0.7 x 1.0 x 0.6 | 1500 | 0 | 111 KB | bucket
camera_old | 0.5 x 0.2 x 0.6 | 4000 | 0 | 369 KB | old camera, enlarged; counter
chair | 0.7 x 1.6 x 0.9 | 724 | 0.39 | 72 KB | chair
crate_a | 1.6 x 0.7 x 0.8 | 1600 | 0.66 | 105 KB | crate a
crate_b | 0.9 x 0.8 x 2.0 | 1600 | 0.83 | 106 KB | crate b
fern_a | 1.9 x 0.8 x 1.7 | 4768 | 0 | 92 KB | fern
fern_b | 1.5 x 0.6 x 1.3 | 4398 | 0 | 86 KB | smaller fern
fire_pit | 2.3 x 0.6 x 2.3 | 1998 | 0.97 | 149 KB | fire pit
ladder | 1.8 x 2.5 x 1.0 | 1800 | 0.77 | 137 KB | ladder
lantern_old | 0.4 x 1.0 x 0.4 | 2400 | 0 | 162 KB | wooden lantern, for tables and posts
log_a | 7.7 x 2.0 x 2.0 | 3000 | 3.23 | 368 KB | thick fallen trunk
log_a_snow | 7.7 x 2.2 x 2.0 | 4679 | 3.23 | 411 KB | thick fallen trunk, snow on top; frost
log_b | 6.1 x 0.6 x 0.6 | 1798 | 2.56 | 148 KB | thin fallen trunk
nettle | 1.0 x 1.2 x 1.0 | 7600 | 0 | 230 KB | nettles
oil_lamp | 0.4 x 1.4 x 0.4 | 2391 | 0 | 121 KB | oil lamp; lodge
rock_a | 2.2 x 1.5 x 3.4 | 1600 | 1.41 | 103 KB | mossy rock
rock_a_snow | 2.3 x 1.6 x 3.4 | 2447 | 1.41 | 125 KB | mossy rock, snow on top; frost
rock_b | 2.4 x 1.1 x 2.9 | 1500 | 1.23 | 103 KB | flat mossy rock
rock_b_snow | 2.4 x 1.3 x 2.9 | 2204 | 1.23 | 122 KB | flat mossy rock, snow on top; frost
rock_c | 2.3 x 2.0 x 2.2 | 1499 | 0.98 | 99 KB | round mossy rock
rock_c_snow | 2.3 x 2.1 x 2.2 | 2208 | 0.98 | 117 KB | round mossy rock, snow on top; frost
rocking_chair | 1.2 x 1.7 x 1.4 | 3498 | 0.6 | 164 KB | rocking chair
rocks_small | 1.8 x 0.5 x 2.8 | 1099 | 1.17 | 113 KB | three small mossy stones
root_c | 1.1 x 0.4 x 3.7 | 1599 | 0 | 112 KB | one root, on the ground
roots_a | 5.4 x 2.0 x 3.5 | 4200 | 2.25 | 273 KB | big root cluster, beside oaks
roots_b | 3.5 x 0.3 x 1.7 | 2600 | 0 | 211 KB | flat pine roots, on the ground
shelf | 2.3 x 3.5 x 1.0 | 3000 | 0.98 | 237 KB | big worn shelf; lodge
shelf_small | 0.6 x 2.6 x 1.8 | 2000 | 0.77 | 111 KB | small shelf with drawers; lodge
shrub_a | 1.4 x 1.7 x 1.9 | 10400 | 0 | 231 KB | low shrub
shrub_b | 1.6 x 1.8 x 1.6 | 10376 | 0 | 199 KB | bush
sorrel | 1.8 x 0.4 x 1.8 | 4798 | 0 | 122 KB | low ground plants
spade | 0.3 x 2.0 x 0.1 | 1000 | 0 | 76 KB | spade
stove | 1.1 x 1.6 x 1.1 | 3500 | 0.47 | 156 KB | iron stove; lodge
stump_a | 2.6 x 1.0 x 2.9 | 2399 | 1.2 | 228 KB | old rotten stump
stump_a_snow | 2.6 x 1.2 x 2.9 | 4732 | 1.2 | 285 KB | old rotten stump, snow on top; frost
stump_b | 2.4 x 0.8 x 2.2 | 2400 | 1.02 | 215 KB | second stump
table | 2.3 x 1.4 x 1.0 | 2298 | 0.95 | 156 KB | table with drawers; lodge
tyre | 1.1 x 1.1 x 0.3 | 1200 | 0.48 | 93 KB | tyre
weed | 1.8 x 0.2 x 2.0 | 7200 | 0 | 190 KB | flat weeds

Sources, all Poly Haven, CC0: models Camera_01, Rockingchair_01, WoodenTable_03, barrel_stove, boulder_01, dead_tree_trunk, dead_tree_trunk_02, dry_branches_medium_01, fern_02, namaqualand_boulder_04, nettle_plant, old_tyre, painted_wooden_chair_01, pine_roots, rock_moss_set_01, rock_moss_set_02, root_cluster_01, rusted_spade_01, shrub_02, shrub_03, shrub_sorrel_01, single_root, stone_fire_pit, tree_stump_01, tree_stump_02, vintage_oil_lamp, weed_plant_02, wine_barrel_01, wooden_bookshelf_worn, wooden_bucket_01, wooden_crate_01, wooden_crate_02, wooden_display_shelves_01, wooden_ladder, wooden_lantern_01; twig and leaf photos of fir_tree_01, pine_tree_01, island_tree_01. Everything else is made by art/env.py.
