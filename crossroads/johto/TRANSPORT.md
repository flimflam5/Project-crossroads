# Johto rail and S.S. Aqua sailings

Intercity trains and the Olivine–Cianwood ferry are now boardable. Existing map IDs, warp ordinals and the save format stay unchanged. Harbor Office freight and Survey travel remain separate.

## Rail

Talk to the clerk at Goldenrod Rail Station, or to the rail clerk in any Johto Pokémon Center. Choose one of the ten settlements. The train arrives at that city's Pokémon Center approach, or inside Goldenrod Station when Goldenrod is the destination.

| Destination | Arrival |
| --- | --- |
| New Bark Town | 8, 33 |
| Cherrygrove City | 52, 8 |
| Violet City | 49, 56 |
| Azalea Town | 9, 14 |
| Goldenrod City | Goldenrod Rail Station, 10, 13 |
| Ecruteak City | 45, 56 |
| Olivine City | 16, 34 |
| Cianwood City | 9, 32 |
| Mahogany Town | 34, 33 |
| Blackthorn City | 9, 33 |

## S.S. Aqua

Board at the Olivine quay as before. Talk to the captain and accept the sailing to Cianwood. The ship arrives on the Cianwood east shore at 40, 23. The sailor there will take you back aboard the Aqua at Olivine.

## Checks

```sh
python3 crossroads/tools/build_johto_transport.py --check
python3 crossroads/tools/validate_johto_transport.py
```
