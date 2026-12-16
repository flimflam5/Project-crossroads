# Black Ledger · Johto terrain

**Playable GBA build 60acec7c** · [Source fa2449d8d13a06548d143ec650a7d066cf2a98dd](https://github.com/flimflam5/Project-crossroads/commit/fa2449d8d13a06548d143ec650a7d066cf2a98dd) · [Draft PR 28](https://github.com/flimflam5/Project-crossroads/pull/28)

All ten towns and cities and Routes 29–48 now have locally styled surfaces. The work covers 58 outdoor and 41 underground layouts, with 63,905 source cells receiving new drawings. All 99 have at least one view captured in mGBA. The other 193 registered maps retain their artwork. The terrain pass is ready for Delta review. Overall regional completion and visual acceptance remain open.

![Ten towns, Route 38 and Union Cave](Johto-Terrain-60acec7c.png)

## Play on a copy

Use the separately supplied **BlackLedger-Johto-Terrain-60acec7c.gba**, or apply one BPS file from this archive with Floating IPS to its matching earlier Black Ledger ROM. Keep the original ROM and export a backup of its in-game battery save first. Import the new GBA into Delta as a separate game, import the duplicate battery save for that game and choose **Continue** after a fresh launch. Keep old emulator save states with their original build.

Target SHA-256 is `60acec7c09fb1bf1df14de17fa8bfe3f6324c9a3303444e0c62b4659feb5290c`. The file is 33,554,432 bytes. Each of the four patches was applied independently to its own base and compared byte for byte with the delivery ROM.

| Patch prefix | Required input SHA-256 |
|---|---|
| 28c092b5 | 28c092b55fe13a98443e4f1ee020c325e866f6e063610fcb25debb0c6398c68c |
| ca4f6cef | ca4f6cefc4d978edaa390794f1332d08d556d52b8c529d7cf39521ab903dc006 |
| d2d16663 | d2d1666322f5d18927092d07b753c16596b86d848e40fda5216d7cb6f412a71e |
| f83d1c1e | f83d1c1e76095daebee12bbe940aed52298d6cddf1378a86c7a42fcc6226e3e1 |

## Review the artwork

Open **Johto-gallery.html** locally after extracting the ZIP. Search by location and select a picture. The arrows step through 322 native frames. Each view identifies its capture method. Four views from gated rooms are labeled RAM fixture. The **Johto-side-by-side.html** page pairs the primary 128 views with the Atlas build at the same positions. **Johto-checklist.csv** lists all 292 maps, per-material counts, evidence, connections and review status. Map names reflect the project registry. Union Cave uses B1F and B2F in the gallery for the internal 2F and 3F identifiers.

| Area | What changed or what to inspect |
|---|---|
| New Bark, Cherrygrove, Routes 29–32 | Orchard grass, dirt trails, leaf clusters, shore and road edges. Check how grass meets ledges and road corners. |
| Violet, Routes 36–37, Ruins of Alph | Soft violet stone, lane junctions, individual slabs, inscribed rooms and clearer chamber surrounds. Walk against the northern hall wall. |
| Azalea, Route 33, Ilex Forest | Fired brick gives way to wet ground by the hiker. Compare the brick end in rain, the Apricorn grove, the kiln approach and the shaded understory. |
| Goldenrod, Routes 34–35, Park and grounds | Warm brick courses, gold inlays, canal approaches and paths. Check the transitions into the park and southern ranch corridor. |
| Ecruteak, Bellchime Trail, Routes 38–39 | Sage paving, autumn litter and pasture trails. Reed-covered stones replace two pines in the Route 38 pond on the same 12 solid cells. |
| Olivine, Cianwood, Routes 40–41 and 47–48 | Cooler promenade stone, sand with shells, water margins and coastal trails. Check the dock, lighthouse balcony, Frontier gardens and Safari approaches. |
| Mahogany, Lake of Rage, Routes 42–44 | Lake trails, exposed rock, scattered leaves and a dry track. Route 42 replaces 76 inappropriate road drawings and 38 cliff drawings while retaining 49 gate-art cells. |
| Blackthorn, Routes 45–46 and Silver | Darker masonry, shale, exposed edges and snowy ground at elevation. |
| Union Cave, Slowpoke Well, Dark Cave, Mt. Mortar, Whirl Islands, Ice Path, Cliff Cave, Tohjo Falls, Embedded Tower and Silver Cave | Different floor grains, wall shading, rock accents and banks. Thirteen previously inconspicuous underground notices now have visible plaques across the cave and Alph maps. |

The new pixel patterns are original Black Ledger work using the project's existing HGSS reference material, palettes and credited donor adaptations. Existing credits remain in crossroads/donor. No new external art was imported. The GBA draws 8 × 8 tiles with 16-color palettes. Fixed shadows, canopy pairs, slope textures and stone ornaments convey depth within that budget. Dense maps reuse more patterns. Existing buildings, custom Gyms, Joe, his home, the offices, approved encounters, starters, V5 music, battles, story and save layout are preserved.

## Compiled and automated checks

- The linker used 32,281,968 bytes of 32 MiB, leaving 1,272,464 bytes. The source diff applies to c1c847b8bcd326129047e31b5ad7aaa420fe8b46. Reproduction.md describes the generator and build.
- All 82 regression commands passed on the final source. An earlier generator check exposed private coastal tileset padding. The correction keeps those banks at their prior size and pads the two banks that need it for 27 buffered positions on Routes 35 and 44. Regeneration passed on rerun.
- The linked ROM and source agree on 292 maps, 179,408 terrain cells, 814 warp records and 96 directed connections. The art verifier examined 6,592 tile graphics and 190 palettes. It checked the custom drawings on 15,991 copied cells across connections. The 114 Route 42 changes preserve collision, elevation and tile behavior.
- Map and save IDs did not move. The new rendering uses layout and live block checks so scripted changes can fall back to their regular graphics. Generated art and source checks are included in the build workflow.

## Controller tests on the delivery ROM

These are automated libmGBA sessions using controller input and copies of battery saves. The navigation tests suppressed random encounters in test memory. Some water journeys used the existing temporary Survey access. The field tests used test equipment where noted. No private battery or emulator state is bundled.

| Run | Result |
|---|---|
| Town, route, coast, Silver and Union tours | Nine old battery copies, 180 matched before-and-after views on 65 maps including all 58 outdoor layouts, 153 matched transitions and 17 Survey Surf entries. Original battery hashes unchanged. |
| Seven round trips | 230 recorded steps across Routes 29, 33, 34, 35, 42, 44 and 45. Each crossing also passed a separate in-game menu Save, cold Continue and walk back. Watch evidence/Seven-crossings.mp4 in that order. |
| Night and rain | 48 more shots and 25 transitions from Azalea, Ecruteak and Olivine tours at 1 am. Nine Route 33 visibility and accessible Apricorn approaches passed. A separate Route 33 and Union Cave run passed the two-way journey and native Save/Continue. |
| Underground | Ten paired journeys, 90 views on 30 maps and 65 transitions. All 25 reachable approaches to 13 plaques passed the interaction, text and walk-away checks. All 134 previously clipped wall contacts at Alph kept Joe visible. Ice Path was sampled on dry routes. |
| Gated Alph rooms | Ten separate tests covered Water Stone and Ho-Oh conditions, reclosure and drops into the hall. Four views required temporary item or party fixtures. The gate tests do not establish normal acquisition. |
| Ecruteak | Ten gate wall approaches blocked correctly with zero unexpected arrow samples. Eight gate layer checks and 39 courtyard cells passed, including directory approaches and a courtyard Save/Continue. The original green-roof screenshot location is still unconfirmed. |
| Gyms and field actions | Party-menu Fly and cancel, all eight custom Gym approaches, 100 solid-body probes and 16 Gym door returns passed. The existing test kit gave a level 100 Pidgeot with Fly and running access without duplicating the grant. Joe's four Surf directions, rod casting and both bikes passed sprite checks with test equipment. |
| Olivine | Both north port lanes passed arrival, facing, visibility and walk-away tests. The docked S.S. Aqua trip returned through the terminal after 20 transitions. All 51 service checks passed, including nurse, PC, purchase, home rest, offices, signs, counters and practice loss. |
| Other regressions | Goldenrod canal and radio tours, Violet controls, the fresh-player battle loss and healed return, and 5,760 frames of V5 title playback including the loop passed. Audio quality still requires listening on hardware. |

The checks folder contains source and ROM results, runtime reports and trace summaries. The evidence folder contains movement clips, stills and detailed travel and underground comparisons. The night captures used a per-process timezone with the same controller routes. Checksums for extracted files are in SHA256SUMS.txt.

## Delta review still needed

1. Walk Azalea to Route 33 in rain, approach both Apricorn trees and return through Union Cave. The two small trees remain visually close to the forest canopy although their accessible sides passed. Check the feet and road contrast at night.
2. Leave Ecruteak through the east gate and check the green roof, all three approaches to Route 42 and the Route 38 pond. Recheck the pier and both terminal lanes in Olivine.
3. Walk the northern Alph wall, read an underground plaque and try a fresh save and Continue from your own duplicated battery. Evaluate the local materials in the town and route gallery.

The tests sample movement and artwork. They do not cover all approaches to every warp, every tile, every interior, weather condition, special animation, historical save or story path. The older Delta screenshots do not establish a ROM checksum. Full HGSS room and puzzle parity is unverified. The Safari district remains fixed, and competition facilities have local activities. Rail and communications are local. The ship is explorable alongside the quay. Sailing still needs an approved destination and story conditions. No new progression events, badges or rewards were added. Owner testing and acceptance are pending.
