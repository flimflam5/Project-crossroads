# Blackthorn City and the Silver summit

The [entrance inventory](../hgss/JOHTO_OUTDOOR_ENTRANCES_2026_12.json) records eight distinct destinations on the [HGSS Blackthorn header](https://github.com/pret/pokeheartgold/blob/6bf138d6035aa6b43d6f8f4132a12df70f86dcec/files/fielddata/eventdata/zone_event/086_T30.json). Black Ledger already had seven. The Move House supplies the eighth. Its map has a separate door from the western workshop. Both doors on the owner's Gym still go to the same training floor.

The city keeps its 48×44 footprint, custom Gym, west workshop, east residence, Center, Mart, Ice Path exit, Den entrance and Route 45 connection. This arrangement differs from the 64×64 reference. In particular the Ice Path connection remains northwest and uses the project's fourth-floor numbering. The Mart stays east of the Center. The workshop and residence retain their own dialogue and functions.

## Walkthrough and scope

| Area | Approach and return | Details to inspect in Delta |
|---|---|---|
| Southern street | Enter the door east of the Center at (15,32). Exit south to (15,33). | The left desk offers native level-up move recall for a Heart Scale. The right desk offers the native deletion service. Read the board between desks. The attendant scripts use existing party and PC selection and native restrictions. |
| Gym | Try each of the two street doors. Take the upper-right stairs at (12,4). | Follow the colored mat from the start panel, around the benches, to the finish. Return along the perimeter. Both street doors lead out separately. |
| Dragon's Den | Descend beside the east pool on the second floor at (20,8). | Cross the timber paths, speak to the keeper and ring the bell by facing up at (10,6). Return by the central stair. |
| Silver ridge | Follow Route 45's east spur to Silver Cavern, then climb the ladder at (22,8) on the upper floor. | The two snowy trails meet at the flag. Try the west trail up, walk back east and take the ladder south of the fork. Save and Continue on the terrace. |

The training course is a self-guided practice area. The shrine has a working bell and conversation. The summit continues the project's signed ridge trail. The game does not reproduce the HGSS Gym mechanism, add a ritual, award badges, create special-move tutors, unlock a cross-region road or schedule a summit boss. Progression stays with the project's existing scripts.

## Assets and checks

The [generator](../tools/build_johto_summit.py) reuses the house and interior materials already in Black Ledger. The [mountain painter](../tools/ledger_mountain_tiles.py) adds original lantern, bell, mountain skyline, fir, snow and marker art to the existing tileset. The old rear roofs at the Center, Mart, workshop and residence each gained four solid cells. Twelve cells inside the existing Gym roof gained collision while keeping their art indices, elevations and both entrance leaves.

Run `python3 crossroads/tools/validate_johto_mountains.py` and `python3 crossroads/tools/validate_eight_gyms.py` after generation. They check the historic Gym stamp, reachable floors, seam widths, sign access, door and stair types, paired warp slots and new service counters.

[The mGBA harness](../tools/summit_controller_smoke.py) uses `--root` with a matching ROM, ELF and generated checkout, `--rom-sha256`, `--save` for a Blackthorn battery, `--library` for the native bridge and a separate `--output` folder per run. It copies the battery before starting. The default tour uses directional inputs and menu controls. Random encounters are disabled only in the running test process. Optional `--record` captures movement via ffmpeg. Other modes are separate runs.

- `--before` reproduces Joe disappearing on the earlier ca4f6cef build. Its two private batteries are for local recovery testing only.
- `--legacy-roof` loads one such battery on the new ROM, checks dry recovery and walks away.
- `--edges` tests reachable approach cells around all five street buildings and the Gym.
- `--services` uses one temporary Heart Scale in emulated RAM if needed. It proceeds to each selection screen and cancels, then checks the party, boxes, inventory, money and starter. This run never saves.

The controller record and owner Delta review are separate. Evidence of canceling a service does not verify a final move change or payment.
