# Cianwood and the west cliff

The [regional entrance inventory](../hgss/JOHTO_OUTDOOR_ENTRANCES_2026_12.json) identifies four households, the pharmacy, Gym, Center and cliff gate in Cianwood. The existing northern guest residence and rope workshop retain their household roles. Two additions cover the photography and animal-care households. The original Mart and independently designed buildings remain in place.

| Place | How to reach it | What to check |
|---|---|---|
| North Light Studio | Take the north path past the Gym. Enter the house with the striped awning at 17,8. | Talk to the photographer, decline once, then accept the flash test. Read the prints and the drying desk. Walk out over each half of the mat on separate visits. |
| Harbor House | Follow the paved lane east of the pharmacy to the door at 33,30. | Inspect the beds, feeding dishes and guest book. Talk to both residents. Try both exit tiles. |
| Cianwood boundaries | Walk behind both houses, the older residence and workshop, Center and Mart. Circle the Gym. | The roofs of ordinary buildings stop movement. The projecting edge of the custom Gym overlaps Joe slightly, and the inner roof stops him. Try both Gym doors and the hedges on each flank. |
| Embedded Tower | Leave Cianwood by the Cliff Edge Gate and follow the west trail on Route 47. Enter the cliff at 16,9, northeast of the observatory. | Walk between the two pools, talk to the surveyor and touch the central blue stone. Climb the eastern ladder to the red stone. Continue to the top chamber and play the three notes. Return to the road. |
| High gallery | Follow the east path on Route 47 to the cave entrance at 33,10. | The west ladder joins the original Cliff Cave chamber. Use its original south exit for a second way back to the road, or return by the new ladder. |
| Prior saves | Load a separate copy of a normal older battery at either new house or a now-solid roof. | Confirm Joe appears on clear ground, can walk and can use the local doors. Save in each new room and cold-Continue there. |

## Adaptation and scope

These are original Black Ledger floor plans using the existing private city tiles, western interior materials, General and Cave banks. The six new interiors append to the new district group. Cianwood and the Route 47 entrances keep their previous ordinals. Both existing Cliff Cave entrances and the staffed observatory remain available.

The reference has three tower room variants behind one approach. Here their map roles form three vertically linked galleries. The stones play native notes when examined. The house flash test has a choice and a local visual effect. There is no persistent album, creature handoff, legendary encounter, new item, badge or story unlock.

## Checks

Run `python3 crossroads/tools/validate_black_ledger_coast.py` and `python3 crossroads/tools/validate_safari_coast.py` for source-level geometry and history. The first checks the exact roof and hedge edits, both exit tiles of each house, all ladder approaches, escape routes, interaction access and signs. It rejects non-warp cells with doorway or arrow behavior.

`tidelands_controller_smoke.py` uses a copy of a normal Cianwood City or pharmacy battery, the mGBA bridge and the matching ROM and ELF. The driver suppresses random encounters in test RAM. It uses the controller to move and operate events. Each invocation requires `--save`, `--output`, `--library`, `--rom-sha256` and `--case`. The cases are `houses`, `courtyard`, `cliffs`, `ladders`, `saves` and `pools`. The last case enables Surf via the local survey desk, crosses each pool and turns survey access off. Three separate old-save checks use ca4f6cef batteries recorded at 17,7 (`camera-old`), 34,28 (`harbor-old`) and 10,5 (`roof-old`). For frozen trees pass the source commit using `--revision`. Native results belong to the specific ROM hash in each output. Owner review in Delta is separate.
