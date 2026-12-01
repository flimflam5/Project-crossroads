# Cherrygrove City

The city uses the HGSS 64 × 32 outdoor matrix, the five canonical building thresholds, its western beach, offshore island, northwestern landing and both regional connections. The original map identity and first five outgoing warp slots remain assigned to their Black Ledger destinations. The Community Hall, Residence and Workshop occupy a walkable lane immediately south of the main town. Their retained purple-roof buildings distinguish them from the pink-roof HGSS residences. The existing Center test attendant, Atlas board, nurse and shop service remain present.

| Location | Exterior threshold | Function |
| --- | --- | --- |
| Pokémon Center | 52,7 | Native healing and PC, communication reception, stair to the local lower floor |
| Poké Mart | 43,7 | Black Ledger stock and clerk, counter and aisles matching the HGSS room model |
| Community Hall | 44,28 | Original Black Ledger local hall under its stable Gym map ID |
| Residence | 35,28 | Original Black Ledger residential location |
| Workshop | 53,28 | Original Black Ledger workshop |
| Southwest house | 35,15 | Separate HGSS house and resident |
| Guide Gent’s house | 46,17 | Separate HGSS house and resident |
| Southeast house | 55,21 | Separate HGSS house and resident |
| Offshore islet | 18,22 | Surf landing and island resident; no unapproved reward |
| Northwest cliff | 13,6–7 | Two climbable-looking coastal steps between the original Surf-only landing and upper ledge |

Cherrygrove’s Center reception, lower floor and Mart share HGSS models 221, 245 and 220 respectively with Ecruteak. Direct comparison found identical models, all collision permissions and all placed props for each pair. The Mart customer beside the southern display stands one tile west of the DS position because the GBA display is wider. Their local destination map IDs, staff, visitors, door returns and whiteout remain specific to Cherrygrove. Native Emerald multiplayer emulation and Nintendo DS Wi-Fi/Union Room events are outside the reconstructed offline service. This build uses visible GBA steps on the two northwestern cliff cells because the established field configuration disables Rock Climb. Joe needs Surf to reach the landing. The island and lookout contain no added rewards, delivery events, Guide Gent progression or rival encounter.

The H&S route palette, donor facade parts, original General service buildings and retained WesternCity house tiles use six packed donor palette banks. Mirroring the Apricorn house beside Route 30 preserves its complete wall, window and roof and leaves the tree base on its original grass. GBA cutaway houses and ground-level door triggers fit the DS map positions. See the pinned H&S sources and attribution notes in `crossroads/donor/hns-routes30-31` and `crossroads/hgss/DONOR_EVALUATION.md`.

Automated Continue tests load each old gameplay map's actual blockdata into the fixture and call the game's real C function for each clear dry cell. Of 1,446 possible old city positions, 338 retain their coordinates and 1,108 move to reachable land. The new Center reception retains 55 of 79, and the Mart retains 19 of 48. The other positions move away from walls, stairs, counters and staff areas. These are fixture results. Emulator controller evidence and individual Delta acceptance are tracked in the build's release report.

- [HGSS Cherrygrove city map](https://archives.bulbagarden.net/media/upload/b/bb/Cherrygrove_City_HGSS.png)
- [HGSS Cherrygrove outdoor event file](https://github.com/pret/pokeheartgold/blob/master/files/fielddata/eventdata/zone_event/064_T21.json)
- [Pinned H&S donor source](https://github.com/PokemonHnS-Development/pokehns-expansion/tree/167aa6d537b109bb229c231ddce4616974c4da71)
