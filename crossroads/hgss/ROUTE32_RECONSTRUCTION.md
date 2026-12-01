# Route 32

The installed route uses all five 32 × 32 HGSS terrain cells, the two western gate thresholds, the roadside Pokémon Center and the northern entrance to Union Cave. Its GBA map is 32 × 167. Seven extra rows at the north preserve the established Violet transition, shared graphics and old coordinate alignment. Add seven to the reference y-coordinate to find a feature in game.

| Location | HGSS coordinates | Installed connection or feature |
| --- | --- | --- |
| Ruins gatehouse | (6,5), (6,6) | Both outdoor segments enter the eastern gate aisle. All three interior rows return. Across the hall, the three western rows lead back individually to the original Ruins forecourt. |
| Western hillside | (14,32) | Native Cut interaction on the optional path. The through route stays open. |
| Fishing pier and pool | Center section | Both footpaths, accessible bank steps, the rail crossing, 660 Surf cells and mixed-height wooden pier. The GBA overhead layer conceals Joe while he walks directly beneath the railway. |
| Roadside Pokémon Center | (20,130) | Healing, PC, two exit mat cells and stairs to the staffed basement. Local healing records the outdoor recovery coordinate (20,138). |
| Union Cave | (14,142) | The outdoor cave warp keeps index 0. It goes to the established northern exit of 1F. An old Escape Rope landing at (18,56) migrates to (14,150). |
| South end | (23,151) | The native Rock Smash interaction guards the reference side pocket. |

The native gate, Center and stairs use the Emerald warp system. The DS Center's solid animated threshold becomes a traversable nonanimated door. The two DS southeast corners use south-only ledge behavior because the GBA movement implementation handles single-axis jumps. H&S contributes the indexed outdoor graphics, palettes, metatiles, gate, Center, cave and railway artwork from revision `167aa6d537b109bb229c231ddce4616974c4da71`. Its underlying 42 × 103 layout compresses the geography. Its additional direct connection to Route 33 does not appear in HGSS. The donor's map data, hashes and aggregate credits are preserved in [the provenance record](../donor/hns-route32/provenance.json).

The footprint and object coordinates come from the pinned [HGSS matrix and events](canonical_events/johto-outdoor-geometry.json). The rail, gatehouse, hillside trail, banks, pier, branches, Center and cave were compared with the [Route 32 HGSS image](https://archives.bulbagarden.net/wiki/File:Johto_Route_32_HGSS.png).

## Open content and review

The route retains its Black Ledger resident and approved encounters. The full set of HGSS trainers, their battles and telephone registrations, item pickups, weekday events and item distribution are outstanding. The Center's basement uses the project's local communication terminals. DS online services, a moving train and an animated water tileset are outstanding. Black Ledger story, rewards and badges require their established implementation.

The entrance, gate, Center, cave and Surf movement have controller-driven mGBA coverage. Each test result belongs to its specific ROM checksum. Owner Delta visual approval remains open.
