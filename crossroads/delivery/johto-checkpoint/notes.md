# Black Ledger eastern Johto checkpoint

Game source `95e94744cc22ad218264d58446b883c64793d599`. The GBA SHA-256 is `f83d1c1e76095daebee12bbe940aed52298d6cddf1378a86c7a42fcc6226e3e1`. The 32 MiB image contains 30,540,184 bytes of linked payload. All gameplay results in the area folders were captured from the release image. The before image in the comparison folder comes from the earlier development build identified in its filename.

| Location | Work and emulator checks |
|---|---|
| Route 30 | HGSS 32×96 geography, two distinct house fronts, forest and ponds. The Apricorn tree now stands beside the house. Joe can walk from the route into either house, speak to its resident and return through the original door. |
| Apricorn house | HGSS resident, table footprint and mat. Bumped both table cells, spoke to the resident, saved and cold-continued inside, exited and walked away. |
| Mr. Pokémon's house | Separate source-based laboratory. Repeated the furniture, dialogue, save and return checks. The exploration dialogue gives no story item. |
| Route 31 | HGSS 64×32 footprint. Tested both Violet gate segments, Dark Cave's western mouth, all three Route 30 border lanes in both directions, solid rocks/trees, two one-way ledges and their reverse sides, three interactions, Surf and dismount. |
| Route 32 | Five HGSS source cells and a seven-row GBA connection strip. Tested Violet's seamless border, the railway and pier approaches, Surf, the Cut and Rock Smash prompts, and a round trip through the Union Cave entrance. |
| Ruins gatehouse | Tested each exterior opening and all six indoor exit cells. The three aisles return to their recorded landings. Spoke to the three occupants. |
| Route 32 Pokémon Center | Entered, healed, used the PC and exercised both return mats. Tested stairs both ways, a basement in-game save and cold Continue. The native warp code handles the south-end coordinates past row 127. The communication desks provide local information. |
| Ruins of Alph | Rebuilt hall foyer, all 38 statue examine positions, both ladder lanes and public return. In the Research Center, tested three staff, three display positions, exterior sign, door returns, and furniture/wall collision. The hidden-room suite covers item/party conditions, two falls and temporary gates. |
| Fly and saves | Received the requested level-100 Pidgeot with Fly and Running Shoes using the existing QA desk. Tested cancel, Joe's Fly graphics, all 11 landings, and postflight save/Continue. Fifteen genuine battery saves from the prior published build, including Surf, were cold-continued, re-saved and cold-continued again. The checks compared party, storage, inventory, starter, flags and healing data. |

## Test conditions

The static folder lists all 80 successful source/build validation commands. The other folders contain mGBA controller automation, native frames and movement recordings. The old battery files were made in game on release `07f2a10ca19e3eb585c1114ce656caa2475f4de487a4d416dc5bef461a2627a5`. The test harness suppressed random encounters during navigation. The nurse test set HP to one in test memory. The hidden-gate tests supplied a Water Stone, a Ho-Oh and an egg in test memory. They exercised the native Bag, party and gate scripts. Owner Delta visual review is pending.

## Remaining work

Johto is incomplete. Cherrygrove, New Bark, Route 29 and the northern Route 46 connection have later development work outside this ROM. Goldenrod and its facilities, Azalea outside the kiln, Cianwood, Mahogany, Blackthorn, the remaining route and dungeon networks, and their intended interiors still need reconstruction or testing. The Ruins public grounds and northeast/southeast chambers need further work. Its temporary gate persistence and 2D rendering differ from HGSS. The Research Center uses adapted donor art. Canonical trainer rosters, story-linked visits and rewards have not been added by these map changes. The docked S.S. Aqua can be explored. Passenger voyages remain deferred.

Earlier published Olivine, Ecruteak, title music and starter/battle work remains in the source history. The individual test folders identify the coverage exercised on this build. The regional inventory contains the remaining location-by-location comparison. [Region inventory](https://github.com/flimflam5/Project-crossroads/blob/95e94744cc22ad218264d58446b883c64793d599/crossroads/hgss/REGIONAL_COMPLETION_2026_12.md)
