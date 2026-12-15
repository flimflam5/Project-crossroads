# Original Black Ledger coast

The sea routes, civic landscaping and caves use original layouts. The project’s
existing terrain grid and GBA movement rules remain in use. The dispensary front
is original pixel art generated in `crossroads/tools/build_johto_coast.py`.
The Cianwood Gym preserves the owner’s art and both door leaves.

| Location | Authored work and preserved connections |
| --- | --- |
| Route 40 | Dry headland and shore approach from Olivine’s five shared lanes. The existing survey desk, southern ocean crossing and original side connection stay in place. |
| Route 41 | Four individual named shelves with a dry approach to each existing cave mouth, plus a central landing. The northern connection and Cianwood channel preserve their offsets. Open water remains ordinary Surf terrain. |
| Cianwood | Old Center, Mart, home, workshop, Gym and Cliff Edge exterior accesses stay at their existing coordinates. The surrounding valley paths and public harbor approach are original. |
| Dispensary | Original storefront, recessed single-tile door, stocked shelves and accessible counter with the existing shop service. The map and warp indices are unchanged. |
| Home and workshop | Separate residential furnishing and repair benches, retained rest interaction and a readable workshop notice. |
| Gym | Original sparring and observation layout within the existing interior dimensions. Both door returns and the existing greeting remain. |
| Whirl Islands 1F | Outer galleries with two tidal pools. The northwest shore and original ladder indices remain. |
| Whirl Islands 2F | Tidal cistern and connected dry sides. Its east and west ladders and northeast shore return remain. |
| Whirl Islands 3F | Lower cuts with an offset pool and walkable junction. Its ladders and southwest return remain. |
| Whirl Islands 4F | Blowhole chamber around the large central pool. The upper ladder and southeast shore return remain. |

`cianwood-established.bin` and `route40-olivine-seam.bin` retain approved
Black Ledger tiles and the shared city camera margin from revision
`1446865eb2a81489d5e3c8bf9f0fdf005f040c2c`. Public areas use regular walking and
Surf. The existing survey desks remain optional QA assistance. The coast changes
add no encounter tables, badge sequence, item rewards or narrative progression.

Use `validate_black_ledger_coast.py` for generation, historical IDs, physical
door behaviors, reachable interactions, room flood checks and water connections.
Run `black_ledger_coast_smoke.py` on the linked ROM for native proof of approach,
return, Surf, service interaction and Save/Continue. That script requires a
copied Olivine battery, its emulator bridge, and the ROM checksum.
