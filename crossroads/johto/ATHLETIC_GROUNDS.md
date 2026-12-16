# National Park and the Athletic Dome

Start on Goldenrod’s north plaza, west of the railway station. Read the lodge sign and try both entrance bays. The passage ends near the south end of Route 35. The original outdoor walking route remains open.

| Place | Connection | What to try |
| --- | --- | --- |
| City lodge | Goldenrod (22,8) and (23,8) to Route 35 (10,27) | Speak to the guard, open the atlas and leave through either half of the lower mat. |
| Park lodge | Route 35 pond (11,6) to National Park (11,29) and the grounds (22,18) | The west stair leads to the grounds, the east stair to the park. Walk along the west bank of the pond to reach the upper clearing on foot. |
| Athletic Grounds | Dome (15,11) and (16,11) | Talk to both runners. Follow the warmup loop behind the vault and around its stepped sides. |
| Dome | West stair (3,2) to track, east stair (18,2) to gallery | Visit the usher. The attendant sells Fresh Water, Soda Pop and Lemonade over the counter. |
| Track | Return stair (11,17) | Ask the coach, then press A at each striped post clockwise from the lower left. A wrong post resets the lap. Tag the first post to restart. |
| Gallery | Return stair (10,11) | Ask the curator about the equipment, then examine either side of the baton, track shoe and lap bell cases. |

These are original Black Ledger locations and an original practice lap. The gate system fits around the existing park roads. The GBA layout uses separate rooms for track and gallery and groups the grounds under National Park. The lap uses one temporary map variable. There are no ranked competitions, prize exchanges, badges or story changes here.

The art comes from the project's Goldenrod and [Western City](../art/western/README.md) resources, General terrain and new pixel work for the glass roof, relay course, tags and sports displays. The generator writes two private tilesets and keeps both door leaves of the Dome active. The blank corners beside the vault stay open.

## Verification

Run `python3 crossroads/tools/validate_johto_athletics.py` after regional generation. It checks reciprocal warp indices, elevation and behavior, roof and booth footprints, public paths, interactions and the west shore. It does not run a game.

For emulator checks, use `crossroads/tools/athletic_controller_smoke.py` with `--root` pointing at a frozen game tree, `--rom-sha256`, `--revision`, `--library` for the mGBA bridge, `--output` for a fresh private directory and `--save` for a Goldenrod battery copy. The normal run exercises all clear approaches to each opening, walks away after arriving, challenges obstacles, reads exhibits and signs, runs the lap, buys water and saves and continues in each new area. The runner replays same-ROM snapshots to repeat door approaches. Random encounters are suppressed in test RAM. The shorter `--quick` run skips obstacle and new save trials.

For migration, run with `--before` against the earlier `ca4f6cef` ROM. It creates four private saves using the in-game menu at the future lodge walls. Give the resulting directory to `--legacy` on the current build. The runner verifies that each copy loads on safe ground and can leave.

The separate `gym_body_controller_smoke.py` checks all eight owner Gyms with an Olivine battery copy and the same options except `--revision`. Its `--before` mode walks behind each old Gym and saves with Joe fully occluded. On the current ROM, `--doors --record --legacy OLD_DIRECTORY` adds both door returns, movement footage and old-save checks to the rear and side collision tests. Keep saves and snapshots private. Inspect appearance in Delta separately.
