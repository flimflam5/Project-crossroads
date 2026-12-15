# Black Ledger | Johto field build 28c092b5

This is a playable regional build for review. It has 292 map registrations, including 52 new rooms and outdoor areas. It covers all ten settlements and Routes 29–48 in the Black Ledger world. **Visual approval and full play coverage remain open.** A map registration can be a floor, a gate or a separate part of one location.

[Game source](https://github.com/flimflam5/Project-crossroads/commit/c1c847b8bcd326129047e31b5ad7aaa420fe8b46) · [Draft PR 28](https://github.com/flimflam5/Project-crossroads/pull/28) · [Reference inventory](https://github.com/flimflam5/Project-crossroads/blob/c1c847b8bcd326129047e31b5ad7aaa420fe8b46/crossroads/hgss/JOHTO_OUTDOOR_ENTRANCES_2026_12.json) · [Existing donor records](https://github.com/flimflam5/Project-crossroads/tree/c1c847b8bcd326129047e31b5ad7aaa420fe8b46/crossroads/donor) · [Credits](https://github.com/flimflam5/Project-crossroads/blob/c1c847b8bcd326129047e31b5ad7aaa420fe8b46/CREDITS.md)

| Build identity | Value |
|---|---|
| Source | c1c847b8bcd326129047e31b5ad7aaa420fe8b46 |
| Source tree | 4ef8ef9e96a8d950efe52d04294cec2f25cc92be |
| SHA-256 of playable GBA | 28c092b55fe13a98443e4f1ee020c325e866f6e063610fcb25debb0c6398c68c |
| Cartridge | 33,554,432 bytes, BPEE, 30,935,184 bytes linked, 2,619,248 bytes before padding |
| Starting source | 419539341213f470dab4fdde854c76604c09db51 |
| Map files | 52 new, 31 revised, 209 retained. A revised entry has a local block, event or script edit. Shared art and code can affect retained locations too. |

## Playing safely in Delta

Use the direct GBA file, or apply **one** of the included BPS files with Floating IPS to the corresponding earlier Black Ledger GBA. Choose by the source ROM's SHA-256. These patches use earlier Black Ledger builds. Keep the previous game and an exported backup of its in-game battery save. Import the new GBA as a separate game in Delta. Import a duplicate of the battery save into that entry and select Continue from the title. Avoid loading an emulator state from an older build.

| Previous file prefix | Required input SHA-256 |
|---|---|
| ca4f6cef | ca4f6cefc4d978edaa390794f1332d08d556d52b8c529d7cf39521ab903dc006 |
| d2d16663 | d2d1666322f5d18927092d07b753c16596b86d848e40fda5216d7cb6f412a71e |
| f83d1c1e | f83d1c1e76095daebee12bbe940aed52298d6cddf1378a86c7a42fcc6226e3e1 |

## Finding a specific building

Open **map-index.html** offline. Filter by location or map slot, pick a tile to see its coordinates, elevation and encoded solidity, and follow individual door or connection links. A warp may be a destination anchor, a stair, a scripted door or part of a multi-tile opening. The display uses the initial map cells. Actors, field actions and scripts can change what is currently traversable. **map-checklist.csv** lists every map including individual floors, its source name, dimensions, local changes, events, outbound links and review status. **reference-doors.csv** prints the reference and current destinations side by side, including coordinates for all 30 city and road headers. **checks/static-routes.json** shows candidate paths to and from Olivine, including the elevator and scripted falls.

## Town and building checklist

| District | What is in this build | What to inspect in Delta |
|---|---|---|
| New Bark | Lab and living floor, home and neighbor floors, workshop, community hall in the old Gym slot, supplies and sea approach. | Use both upstairs returns and the Tohjo approach. The east boundary does not provide Kanto travel. |
| Cherrygrove | Guide Gent, southwest and southeast homes, civic hall, workshop, residence, Center, Mart and shore. | Check the sea landing, indoor furnishings and roads to 29 and 30. |
| Violet | Academy, Center, Mart, residences, custom Gym, Sprout Tower and gates. Repaired the missing east gate trigger at (62,53), with clear ground at (62,54). | Use all three east entrance positions, both sides of the Gym and tower stairs. |
| Azalea | Center, Mart, residence, Kurt's workshop with plaque and local dialogue, preserved kiln and Gym, two Well floors, garden and a new staffed Ilex lodge with separate boards, counters and exit mats. | Walk from (11,20), use both sides of each return mat, then use the original three-lane road. Check the Well residents and workshop. The lodge supplements the existing open trail. |
| Goldenrod | Station, platform, underground depot, Sorting Tunnel and Freight Warehouse, Department Store B1F–6F, Global Terminal, Exchange Gallery, Relay Room, radio rooms up to Control and Antenna Deck, both Route 35 approaches. The bike, flower, game, friendship, naming, research, records, home, workshop, Gym, Center and Mart locations remain. | Check the canal walkway, corrected resident clearance, signal, PC, atlas, freight terminal, antenna and underground returns. Rail and communications stay local. |
| Ecruteak | Accepted exterior, home, Dowsing House, Theater, services, paired gates, custom Gym and arena, Barrier Station and corridor, Bellchime Trail, Bell Tower through 10F and roof, Burned Tower and basement. Repaired Gym body collision. | Check tree trunks, eaves, both Theater leaves and the earlier green-roof route. The signed directory courtyard at (36,45) stays open ground, consistent with the project reference. The original green-roof screenshot route is still unconfirmed. |
| Olivine | Joe's residence, neighbor, Silph subsidiary and harbor office retained alongside fishing, trade and seal houses, café, Gym and arena, shops, clinic, lighthouse 1F–6F, balcony, elevator, port terminal, quay and gangway. Repaired the west edge graphics and Gym collision. | Enter the terminal from both pier positions. Return, face the pier and walk away. Try the lift from both sides. Look at the boardwalk when walking west and at the rocks when Surfing east. |
| S.S. Aqua | Two sections of 1F, B1F, captain and four wings with two cabins each. The passenger corridor reaches the captain via B1F and the far stair. | Check the gangway, bed, crew and return through the quay. The ship is docked. No Vermilion destination, ticket progression or scheduled sailing has been added. |
| Cianwood | North Light Studio with flash test, Harbor House with feeding area and log, retained home, rope workshop, pharmacy, Center, Mart, Gym and cliff gate. | Check both sides of the mats, photo choice, piers and cliff entry. No permanent album or creature transfer. |
| Mahogany | Public supply shop and three basement levels, relay/archive, east residence, workshop, services, two additional Gym training rooms, mountain gate, ridge gate and fishing cottage at the lake. | Try the archive and both ice rooms, speak to the newly visible warden and use every Route 44 lane. No hideout story was added. |
| Blackthorn | West workshop, east residence, services, new Move House, native deletion and level-up recall, Gym loft, Den shrine and ridge to the summit. | Check the Move House prompts, Gym stairs and bell. Recall consumes a Heart Scale under existing rules. No new badge, ritual or encounter. |

## Routes, floors and crossings

| Location | Playable geography and adaptation |
|---|---|
| 29–31 and 46 | New Bark to Cherrygrove, the shared 29/46 gate, the two Route 30 homes, Violet approach and Dark Cave. Both the gatekeeper and Apricorn House resident now have visible graphics. |
| 32–33, Union Cave, Alph | Roadside Center, Alph gate, rain, pavement, Apricorn trees and visible cave mouths. Three Union floors link the surface roads to both Alph pockets. The research center, chamber floors, hall, entrance, second and hidden rooms remain. The Water Stone and party conditions are retained. The tested chamber walls close again on return. |
| 34, Ilex and the Well | Ranch road and native day care, Ilex clearings with north and east lodges, Azalea approach, two Well levels and reciprocal ladder. Both north stairs, four east exit tiles and the counter staff are review points. |
| 35–37 and National Park | City and park gatehouses, park circuit, pavilion, Route 36 park and Alph gates, Route 37 Apricorn trail, Violet and Ecruteak approaches. The athletic grounds, Dome, gallery and track offer local activities and refreshments. |
| 38–39 | Western gate, established encounter roads, farm, farmhouse and barn, connection to Olivine. |
| 40–41 and Whirl Islands | Repaired Route 40 deck, fence, rocks and water transitions. The staffed promenade, visitor gallery, Pier Gate, gardens, Factory, Hall, Arcade, Castle, Tower and upper court use local practice activities. Four separate island mouths connect across four cave floors. |
| 42–43 and Lake of Rage | Three Mt. Mortar mouths and four cave floors, two gatehouses, lake shore, island, fishing cottage and staffed watch hut. |
| 44–46 | Repaired three-lane road from Mahogany, four Ice Path floors with glides, Blackthorn road, three Dark Cave maps and southern gate. Two Den floors connect to the shrine. The Silver ridge, two cavern floors and snowy summit follow the project's signed mountain spur. |
| 47–48 | Cliff Edge Gate, three Cliff Cave maps, two observatory floors and three Embedded Tower galleries with playable stone sounds. The tower variants are linked vertically. Follow the meadow trail into Safari Gate. |
| Safari | Reception, field station, clinic and earlier wetlands boardwalk remain. Fixed walking grid of Plains, Meadow, Savannah, Peak, Rocky Beach, Forest, Wetland, Marshland, Desert, Wasteland, Mountain and Swamp. Every neighboring pair has three lanes. |
| Eastern limit | Two Tohjo Falls maps remain available from New Bark. No new cross-region, League or transport destination was invented. |

## What the comparisons establish

The reference inventory records HGSS outdoor events at pret/pokeheartgold revision 6bf138d6035aa6b43d6f8f4132a12df70f86dcec. The comparison here covers the recorded outdoor headers, project interior references and Black Ledger's existing assets. Many room layouts are original. Full shot-by-shot interior equivalence remains unverified. The GBA uses 16-pixel metatiles, two loaded tilesets per map, fixed layers and separate elevations. The shared edges now use compatible blocks and a screen refresh when changing banks. The new art bank preserves the live ocean animation beneath the breakwater.

Compact towns, fixed Safari grid, extra walking routes, stacked tower variants and separate cave entrances are design adaptations. The GBA hardware does not require all of those choices. The signed area and custom Gyms were kept. No additional donor graphics were downloaded this cycle. The existing kiln, Route 33 and cave provenance records and credits remain in source. Joe, starter selection, V5 music, saved data format, approved trainer and encounter tables and established story are preserved. Existing IDs remain in their earlier groups. The 52 new slots are appended in group 77, avoiding the dynamic warp sentinel at 127. No existing master branch was replaced.

## Verification on the delivery cartridge

### Automated source and binary checks

All 81 regression commands passed. The commands, exit codes and individual outputs are in checks/static. The ROM verifier read 292 map headers, 179,408 terrain positions, 814 warp records and 96 directional map connections. The audit matched 75 metatile and behavior banks against the cartridge, checked 14,229 visible neighbor blocks on those connections and checked actor placements and compiled graphics pointers. The pre-fix evidence in checks/check-before.log shows the missing Well graphics pointer in the earlier build. It is included to show why the extra check is needed.

Every registered map has a candidate path out from Olivine and a path back in the directed map graph. Ordinary warps and connected map edges alone give 290 outbound and 289 return paths. Four scripted chamber drops at Alph and both lighthouse lift panels account for the rest. Map-level routes do not establish that a particular player can reach every trigger. Some routes depend on the party, items, Surf or the active side of a divided floor. Individual map records can contain multiple disconnected spaces, as on the ship.

### Emulator play on 28c092b5

These are scripted controller tests in libmGBA with the actual game, with in-game captures. Tests used disposable battery copies or a new profile. Most travel runs suppressed random encounters in emulator memory to keep the path repeatable. Some runs used the existing Harbor Office survey option, the optional field kit or temporary test equipment. These are separate from a clean story playthrough. The original batteries were kept separately.

| Area | Observed result |
|---|---|
| Azalea and Route 33 | The three pavement lanes, road ends and accessible Apricorn approaches passed nine visibility cases. Continued from an earlier save, walked across the route and through Union Cave, returned and made two in-game saves with cold Continue checks. |
| Ilex and town | Older save at (11,18) moved safely to (11,16) outside the new wall. Checked the workshop, garden entry, both staff, signs, counter and wall stops, four mat positions, walk-away, three direct trail lanes and another cold Continue. Checked both sides of the north lodge and its visible keeper. |
| Well and other occupants | Six conversations and sign checks plus four transitions on the two Well floors. Verified sprites, contact and dialogue at the Apricorn House and Routes 29, 35 and 43. Restoring the graphics records removed invisible blockers. |
| Ecruteak | 36 tree approaches stopped at the trunks. Nineteen recorded cases cover ordinary paving, the canopy, all four trunk directions and building edges. Checked for unwanted arrows. The precise earlier green-roof report remains open. |
| Violet and Goldenrod | Three Violet gate positions, departure and clearance. Goldenrod canal, Global Terminal, PC, Exchange Gallery, local signal, radio, sorting and warehouse routes through to the store and Underground. |
| Olivine and Route 40 | Five foot and nine Surf lanes each way, including barriers at the edges. Compared 35 dry and 372 water-side graphic samples against the expected bank. All matched. The sea and the deck now keep their correct artwork on crossing. |
| Port and lighthouse | Both pier positions at x=23 and x=24 passed entry, return, arrival, walk-off and a battery reload. A 20-leg trip included the quay, ship, four cabin wings, the lower deck, distant passenger section, captain and return to town. Used both lift leaves at 1F and 6F. |
| Mahogany, Route 44 and Ice Path | All three road lanes both ways. The road stayed continuous across the boundary. Walked to the Route 43 gate warden, spoke and returned. Four ice slides, ten transitions and the walk-away into Blackthorn passed. |
| New Bark and Tohjo | Shore access, cave mouth, both rooms, return ladder, rocks, sign, Surf and landing. |
| Custom Gyms | Used the party Fly menu, tested cancel and flew to the eight Gym towns. Passed 100 physical approaches around the buildings and 16 door returns. |
| Joe and party | The existing optional R + talk offer gave the level 100 flying partner with Fly and the running flag once. Original starter and party retained. Checked walking, turning, both bikes, wheelie, Surf in four directions, fishing and dismount. |
| Battle and sound | A new profile lost the Olivine practice battle, recovered at the Center and healed with Joe and party intact. The V5 title ran for 5,760 frames through its loop, stopped on Start and returned on soft reset. |

In the extracted archive, open **gallery.html** to browse images and clips. The filenames and folders keep the builds separate. Comparison panels contain earlier frames as labeled. Individual result files in evidence/28c092b5 detail each setup. Local paths in QA logs refer to the build workspace. The package contains no player battery, save state, compiled ELF or full ROM.


### Additional controller pass on the same cartridge

The earlier QA08 runner referenced a superseded Olivine address and stopped at its approach. I discarded that attempt and used the current QA10 opening inventory for both cities. This independently names the door tiles, width, directions and intended arrival facing. In the field index, choose **Has doorway video** and select a recorded tile or its named button for a front approach, landing and walk-away. Small mint squares on the Ecruteak and Olivine diagrams identify controller-tested barriers. Select one to see the exact approach tiles.

Normal in-game movement took Joe to each test area. A snapshot made there on this same ROM isolated the approaches. The two original input batteries remained unchanged.

| Current opening inventory | Required fronts passed | Lateral passes | Lateral starts unavailable |
|---|---|---|---|
| Ecruteak, towers and gates | 58 | 103 | 13 |
| Olivine, lighthouse, port and ship | 115 | 206 | 24 |
| All 45 groups | 173 | 309 | 37 |

All 173 required front trials had a dry approach. Each of the 482 successful inputs used the specified segment, reached the expected destination and coordinates, faced the expected direction and walked clear. The omitted starts are listed individually in **doorway-approaches.csv**. No inaccessible side case is counted as a pass. A separate ten journeys covered the lift controls and leaves, the lighthouse window and return, both balcony rails, both dry approaches to the north portal and the return along the dry boardwalk. Arrival frames and front recordings are in the gallery under Ecruteak Doors and Olivine Doors.

After the first full Olivine door run, the historical QA09 special-journey routine expected sea in the two central cells at y=47. That was the former south-facing terminal layout. The current pier is dry in those columns. I repeated the 345 Olivine approach trials separately and compared them with the first run. All results matched. The supplemental current-port.py run checks every step along both dry columns, exit to the promenade and return, retaining the lighthouse journeys. The separate olivine-edges suite tests genuine water on all four exposed sides. The original QA09 special routine remains historical and should not be used on its own for this newer pier.

The two green gatehouses passed ten directional wall tests without stray arrows. The roofs cover Joe in the east passage by design. The interior layer checks showed zero bright magenta pixels on the sampled floors and all of Joe's opaque pixels visible at the four tested floor edges. The historical incident itself is still unidentified.

The Ecruteak sweep exercised 501 blocked edges, plus four representative trunk directions. The old sweep also targeted twelve wall approaches beyond the west gate. They are separated from the street by the three warp rows at city x=6 and Route 38 x=63. The revised sweep in checks/public-boundaries.py identifies these non-public approaches explicitly. They were outside the walking sample. In Olivine, 207 dry pushes and 24 native Surf pushes covered thirteen buildings, three free trees and all four exposed sides of the terminal. The dry run recorded 0 inaccessible starts. Joe disembarked, switched the survey option off at the desk and walked back to the Center.

The Olivine service circuit passed 51 checks with survey travel switched off. The nurse, PC and six receptionists responded at their counters. One Mart purchase cost 200 and added one Ball. Joe could accept and decline rest without changing his selected Center. I also checked the residents, office interactions, signs, lighthouse staff, balcony, port and quay, and the practice battle return. For healing checks only, the test set low HP and poison in its copy.

In the practice battle, the visible trainer sprite and palette matched the supplied battle art for Joe. The observer sampled object graphics directly in the emulator. The loss fixture lowered HP in the disposable session. On Route 39, Joe covered 2 tiles walking and 3 running over the same 32 frames. Both trials matched the supplied character graphics in video memory.

### Earlier emulator runs during this cycle

These checks add coverage and are identified separately because their ROM bytes differ from the delivery cartridge. The last change from 7e78ec31 to 28c092b5 restored three existing graphics definitions and their palettes for Emerald, and tightened the compiled actor check. It left the map and script data unchanged.

| ROM prefix | Source | Selected earlier tests |
|---|---|---|
| 2e341894 | 4a310504109ef9506f956906f3520c1921dc2647 | Goldenrod door and stair circuit, ship room sections and 12 save points, 54 Safari lanes both ways with saves across 12 habitats, Cianwood faces, Pier Gate and Frontier entrances, services and wall approaches. |
| f2a26f07 | c268526f5dfff48d905abf3810bc4bb0b0219de2 | After correcting hedge layering, repeated the Frontier return and player visibility checks. |
| 9776efa0 | 8ad53c4f4440d665870e3aa3fbe50d1438f3b5c5 | Athletic grounds, purchases and reloads, Safari edges, Cianwood, Cliff Cave and Embedded Tower, Blackthorn, shrine and summit returns. Tested relocation from earlier Gym and athletics saves. Found the border graphics defect later corrected at Mahogany and Olivine. |
| 7e78ec31 | ced01c6764a97caacb39b3bfc3738a7aa33e7c52 | Full Mahogany tour, revised coast and road. Came through Union Cave to the two Alph pockets and exercised both party gates and four scripted drops. Test item and party conditions were provided in emulator memory. |

## Remaining scope and review order

1. **Delta acceptance is pending.** Start with the old Azalea save, the three Route 33 lanes, cave entrances, the two sides of each lodge mat, the Mahogany road and the pier. Compare the in-game location, approach side and Joe's feet to the recordings. The earlier Delta images alone do not identify a ROM checksum.
2. **Some checks are still samples.** I have not walked every one of the 814 records from every approach on this binary, visually inspected every floor or reproduced every weather and night palette. In particular, recheck eaves, canopies and the green-roof building in Ecruteak. Canopy overlap above a blocked trunk can be intentional. Joe should keep his footing and be able to leave. Ordinary road movement should never display a doorway arrow.
3. **Content differences remain.** The current outdoor crosswalk does not certify every interior, trainer, furnishing, puzzle, story condition or hidden item against HGSS. The four Alph wall tests exercise the current reset behavior. The original one-time puzzle progression is not established here. Safari is a traversable fixed district. Park and Frontier facilities provide local activities. The full capture rules, changing habitat system and complete competition formats are outstanding.
4. **Transport and services have boundaries.** The ship can be explored and exited. It stays alongside because a destination and story authorization for sailing are missing. Rail and communications are local. No Kanto expansion, online exchange, new badges, forced story encounters or new progression rewards were added.
5. **Field and save limits.** Other special poses such as diving, watering, decorating and VS Seeker use were not activated in this run. The copied saves show representative old-save recovery and cold Continue. No claim is made for every historical battery or cross-version emulator state.

All three BPS patches were applied separately to their matching source ROM and compared byte for byte with the listed target. The file inventory and hashes are in SHA256SUMS.txt. The map and gallery pages work offline after extraction.
