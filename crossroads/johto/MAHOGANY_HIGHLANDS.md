# Mahogany highlands

The new geography is Black Ledger's own. Existing map names locate the area in the player's atlas. The map generator starts from preceding Black Ledger headers and already accepted facades. It uses the project's existing terrain and furniture resources.

| Location | Authored layout and public uses |
|---|---|
| Mahogany | A compact service yard, side gardens and a connector around the existing Gym and Center. The existing nurse, shop, original workshop, residence and Gym doors retain their established service and map indices. |
| Supply office | A public room at the east garden. The clerk describes the town's supply log. Rope, cabinets and a second attendant give the office a separate purpose from the workshop. |
| Lake Watch hut | A public ranger room with a trail register, two attendants and displays. The nearby piers, lookout and island are explorable parts of the lake. |
| Route 42 | Three signposted mountain trailheads can be reached from a bent main road or shorter spur paths. The buffered ends keep the Ecruteak and Mahogany connection positions. |
| Routes 43 and the Lake | A curved ridge path, two jetties and a loop around the shore. The island requires Surf. Both original lake interactions retain their saved object coordinates. |
| Mt. Mortar | Four different cave floors keep the existing three exterior mouths, ladder indices and reciprocal passages. Each floor has its own chambers and pools with a complete dry path to every public exit. |

The GBA camera reads nearby tiles on both sides of a map seam. Route 42 therefore preserves the original seven streaming columns at each end. The lake uses a 48×44 tile grid and a separate Continue mask. That mask distinguishes the public bank from the dry island and from Surf water, so an older save can recover onto accessible ground.

Run `python3 crossroads/tools/validate_original_mahogany.py` on a generated checkout for graph, save identity, original Gym protection and source reproducibility checks. Actual controller testing runs through `crossroads/tools/mahogany_highland_smoke.py` on the checksum-identified GBA build with copied batteries. That evidence remains separate from owner Delta review. The layout work adds local geography, signs and conversations. Existing battles and story progression use their earlier project rules.
