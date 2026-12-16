# Safari walks

At Safari Gate, follow the timber causeway north through the wetlands. Take the sand trail through the flowers. The Plains sign is east of the junction. Walking south from the Plains returns to the old boardwalk and the gate.

The navigation grid below reads west to east. Every adjacent pair along a row or column has a three-tile walking path. The Plains also have the southern entrance. The junction sign in each area names its neighbors.

| West | Center | East |
|---|---|---|
| Desert oasis | Peak viewing deck | Mountain switchbacks |
| Wasteland outcrops | Savannah watering hole | Rocky Beach pier |
| Marshland pools | Forest clearings | Wetland birdwatching decks |
| Swamp boardwalk | Plains | Meadow flower beds |

## Design and scope

The twelve habitat themes share the same local terrain banks and scrolling map transitions as the wetland walk. Each has its own terrain, sign, visitor and conversation. These are original Black Ledger paths built with existing project materials. They share the established Cianwood region section. The previously registered SafariWetlands boardwalk remains distinct from SafariWetland, the eastern pool walk between Meadow and Rocky Beach.

All twelve walks can be explored on foot. Surf allows optional access to pools. The grounds have a fixed arrangement so every habitat can be visited in one trip. Safari capture rules, habitat selection, encounter rosters and rewards remain outside this map change.

## Playtest route

1. On a copy of an earlier battery, use Continue on the old wetlands boardwalk. Read the sign beside the flowers. Try all three lanes north and return in each one.
2. Walk from Plains to Swamp, Marshland, Wasteland, Desert, Peak, Mountain, Rocky Beach, Wetland and Meadow. Check that the signs lead you back to Plains. Talk to each visitor and try the tree and cliff edges.
3. Return north through Forest and Savannah. Follow the southern signs to return to the original gate. Save using the menu and cold Continue in a new area before heading back.
4. At Rocky Beach, face north on the pier beside the fisherman. With the existing survey option, Surf toward the reef, check that it blocks movement and walk back onto the pier. Cold Continue should clear survey assistance.

## Reproducible checks

Run `python3 crossroads/tools/validate_safari_coast.py` after generation. It includes the independent habitat checks for complete trees and ridges, linked paths, visitor access, native water behavior and a dry way out. It also regenerates the earlier coast from its immutable seed and checks the specific wetlands, cliff and tower additions.

For controller checks, use a copy of a normal SafariWetlands battery from the prior build and the matching ROM, ELF and generated map files. The script exercises all 54 walking lanes in both directions and records screenshots, a short entrance clip, menu saves and cold Continue. The test process suppresses random encounters in RAM. It uses the existing survey button shortcut for water access.

```sh
python3 crossroads/tools/safari_habitats_controller_smoke.py \
  --save "$WETLANDS_BATTERY" --library "$MGBA_BRIDGE" \
  --output "$TEST_OUTPUT" --rom-sha256 "$ROM_SHA256" --revision "$REVISION"
```

The output folder includes private battery copies. Share the JSON report, selected screenshots and video only. Delta visual review remains separate.
