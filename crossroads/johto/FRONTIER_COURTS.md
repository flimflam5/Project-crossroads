# Route 40 and the five Frontier courts

The existing timber pier leads to the Frontier Promenade. The visitor gallery, practice square, three walking lanes and Route 40 beach are retained. The new pier gate stands to the west of the gallery at (10,9). Climb its two northern stair tiles to reach the elevated Court Gardens. The gate at the south end of the gardens leads back down to the promenade.

| Site | Garden door | What to try |
|---|---|---|
| Pier gate | 21,24 | Ask the steward at the counter and read the shelf chart. Walk down through either half of the red mat to reach Route 40. |
| Factory | 9,8 | Inspect the workshop racks and talk to the staff. Use the practice screen to work out what a set of moves tells you about a loaner. |
| Hall | 33,8 | Run the three lanes and try the priority question in the center lane. |
| Arcade | 7,20 | Try the weather dial in the middle of the four marked spaces. |
| Castle | 32,20 | Consult the supply keepers and test which remedy will help a sleeping partner. |
| Tower | 20,7 | Talk to the receptionist and follow the northeast stair to the marked upper court. Try the last type question, save there and come back down. |

These are original Black Ledger spaces using the existing project art banks and WesternCity buildings documented in [the art notes](../art/western/README.md). The five venue roles inform the facility mix. The gardens share Route 40’s existing met location. The stair in the gatehouse represents the grade change on the GBA. One street door leads to each room and both visible halves of a room’s return mat work. Every practice screen offers a retry and a correct-answer response. The screens do not issue prizes, change teams or start tournament battles. Rental-team competitions, ranked matches and point exchanges are separate gameplay work.

## Verification

Run `python3 crossroads/tools/validate_black_ledger_frontier.py` after network generation. It verifies door ordinals, threshold behavior, visible wall footprints, desk access and dry walking paths without crossing active portals.

Use `crossroads/tools/frontier_courts_controller.py` for controller tests. Supply `--root` with a frozen game tree containing ROM, ELF and matching map files, `--sha256` with the exact ROM checksum, `--library` with the mGBA bridge, `--output` with a fresh private output directory and `--save` with a copy of an Olivine battery. The runner checks all three promenade lanes, active gate and facility openings, both mat leaves, stairs, contacts, correct and retry responses, a fresh Save and cold Continue, and a return to Olivine. `--sweep` adds every reachable side of the fixed obstacle cells. Random encounters are suppressed in the emulator process for the movement run.

For migration coverage, run the same tool against the previous `ca4f6cef` tree with `--capture-previous`. This writes three test batteries at the future wall, door and sign by using the in-game Save menu. Keep this directory private. Pass that directory as `--old-pier` on the new build to verify safe cold Continue and gate access from all three old positions.

In Delta, check Joe’s visibility at the tree lines, behind buildings and at each front corner. Try both halves of the mats and the gate stairs, open each screen twice and return to the coast. Review the garden and room appearance separately from controller results.
