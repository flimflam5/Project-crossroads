# Mahogany district

The Black Ledger layout keeps the outdoor path from Mahogany to the lake, including its original boundary crossings. The two covered passages give a second way through the highlands. Both columns of each double door lead to the corresponding column inside. North stairs use the existing door version of the stair graphic so that Joe arrives facing into the room. A return trip lands on the exterior apron.

| Place | How to reach it | What to try |
| --- | --- | --- |
| Mahogany gate | Take the double doors between the Mart and workshop. | Check both lanes at both ends. The clerk and file cabinet give directions. |
| Ridge shelter | On Route 43, enter either of the two buildings north of the town gate. | Take the stairs past the hiker to the upper trail or follow the trail outside. |
| Anglers' cottage | Follow the western bank of the Lake of Rage around to its north shore. | Talk to the angler and check the catch log. The southern ranger hut remains open. |
| Receiving | In the east supply office, take the west stairs by the entrance. | Follow the red aisle around the shelves to the lift stairs in the southeast. |
| Relay room | Take the southeast stairs from receiving. | Inspect the meters and find the stairs on opposite sides of the floor. |
| Archive and cable workshop | Both stairways from the relay room reach this floor. | Cross from the records to the workshop. Check the player on the partition and choose whether to play the recording. Take the south stair into the vault. |
| Vault | From the archive, take the south stair at 11,16. | Talk to the clerk, read the vault log, then return to B3 and walk back to the supply office. |
| Gym practice room | Take the stairs near the back of the existing Gym. | Glide sideways on the short strips or use the gravel perimeter. |
| Ice court | Take the far ladder in the practice room. | Aim for the gravel marks or let a rock stop a slide. Follow the dry rim back to the ladder. |

The basement is an original explorable hideout beneath the supply office. Receiving, the relay room, the archive and the vault are all reachable on foot, with reciprocal stairs and a return path to Mahogany. Local conversations and the archive console do not introduce a takeover, an unlock flag, a required battle or a reward. The ice courses use native sliding and existing mountain graphics. They leave the Gym guide, owner artwork and progression in place. No outside tiles, characters or story scripts were imported.

## Verification

Run `python3 crossroads/tools/validate_original_mahogany.py` from a generated checkout for the independent geometry checks. The validator checks every surviving pine piece against a complete six-cell tree, the old Gym stamp against the intended collision changes, all sixteen shop and home roof cells, reciprocal stairs and gate lanes, dry exit access, and the updated lake Continue mask.

For actual controller checks, run `crossroads/tools/mahogany_highland_smoke.py` with `--root`, `--save`, `--rom-sha256`, `--library` and a new `--output` path. The input battery and ROM hashes are checked before and after each run. The mGBA driver disables random encounters in test RAM. Travel uses the controller. The output includes a private directory with save copies and emulator snapshots, which should stay local.

* `--district` walks the new doors and rooms, pushes against roofs, pines and furniture, crosses the ice, and makes an ordinary menu save followed by a cold Continue inside the archive. The movement clip joins short samples from the two courses.
* `--capture-legacy` runs against a preserved build from before these additions. It creates menu saves at five roof positions, three gate locations and the future cottage site.
* `--legacy LABEL` uses the matching `LABEL-save.sav` copy from that run with the new ROM. It verifies that Continue relocates the player onto dry, unoccupied ground off the threshold and that Joe can take another step.
* Omitting those switches runs the earlier highland tour, including the Center, Mart, Mt. Mortar, Surf and island return checks.

Human review in Delta remains separate from these checks.
