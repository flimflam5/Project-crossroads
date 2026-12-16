# Eastern mountain designs

This work authors original map geometry and pixel art for Black Ledger. The established locations, map IDs, reciprocal travel graph, Gym, five existing city buildings, and progression contracts originate in the Black Ledger project. The two frozen binary files are exact snapshots of the Black Ledger revision recorded in `contract.json`. They preserve the accepted Blackthorn building and cave footprints and the existing west camera margin of Route 44. The generator supplies every other changed shape and design.

| Area | Playable layout |
| --- | --- |
| Blackthorn | Ridge town with two squares, a pond overlook, all existing buildings and cave access. Existing private Gym art and both door leaves survive byte-for-byte inside the façade. |
| Routes 44 to 46 | Meltwater bridge and grasses, switchbacks with optional southbound ledges, a gradual two-way trail, the established Route 29 gatehouse and separated Dark Cave mouths. |
| Dark Cave | Three linked galleries, dry mineral paths around pools, three outside connections, and distinct orientation signs. Existing saves retain floor IDs. |
| Ice Path | Four distinct floors with working slide surfaces and dry bypasses. Ladder travel is reciprocal from both ends. |
| Dragon's Den | Two connected levels with pools, a furnished watch alcove and a direct return to town. No badges, encounters, challenge or reward additions. |
| Silver Ridge and Silver Cavern | An original approach and two galleries ending at a furnished upper outlook. The east spur from Route 45 provides public access on Johto ground. |

The GBA uses tile collision, ladders, live metatile behaviors and a fixed top-down viewport. Floor boundaries and cliff jumps are part of the design, and adjoining routes share three ground lanes at each existing offset. Silver uses an original territorial connection from the ridge trail. The Kanto approach and Red encounter are outside this map pass. The map generator emits the original geometry and dedicated tiles on every run. Blackthorn and Route 46 have newly appended layout IDs because their historic layout files still belong to the Gym and gate generators. The map IDs and dimensions remain stable. Public paths through Ice Path remain possible on foot. The icy side lanes use native sliding physics.

`crossroads/tools/validate_johto_mountains.py` checks registered map IDs, footprints, collisions, visible interaction access, reciprocal threshold order and alignment, three border widths and native tile behaviors. `crossroads/tools/ledger_mountains_controller_smoke.py` runs mountain, ice, town and Silver controller tours from a copied Blackthorn battery. Exact-ROM reachability and external visual acceptance are separate.
