# Johto map coverage, December 2026

This inventory compares the 30 HGSS outdoor headers for the ten settlements and Routes 29–48 with the registered Black Ledger layouts, exterior warp events and seamless connections at game-source checkpoint `0f2192514999346b45e59e65176ba7e05bb247ce`. The two Johto groups have 127 and 61 registered map IDs. Four of those IDs are the subsequent Ruins rooms. The published Route 33/Union Cave checkpoint had 184 IDs across those groups. The two counts include Black Ledger additions and retained legacy maps. Neither count measures HGSS completeness.

[Every outdoor entrance, coordinate, destination, map ID, layout size and seamless border](JOHTO_OUTDOOR_ENTRANCES_2026_12.json) is listed for comparison. HGSS coordinates come from the recorded public source geometry. The two engines use different coordinate systems and warp indices. Differences below identify where a person needs to inspect the local placement, destination and purpose. Doors within an interior and script-triggered destinations require a separate review.

| Settlement | HGSS grid | Black Ledger grid | Verified work and remaining geography |
|---|---:|---:|---|
| New Bark | 32×32 | 48×44 | Replace the general town plots with Elm’s lab and upper floor, player/rival houses and southwest house. Check sea access and the current Tohjo connection. |
| Cherrygrove | 64×32 | 48×44 | Reconstruct the shore, Guide Gent’s house and the southwest/southeast houses. Review the purpose of the legacy Gym plot. |
| Violet | 64×64 | 64×72 | QA06 reconstructed the school, houses, services, Gym, Sprout Tower and gatehouses. Eight extra rows accommodate the connecting layout. The Route 32 seam needs joint controller testing when that route changes. |
| Azalea | 64×32 | 48×44 | The installed donor kiln and custom Gym have separate evidence. Complete Kurt’s house, the Ilex gatehouse, Slowpoke Well and town layout around those accepted features. |
| Goldenrod | 96×64 | 60×56 | HGSS has 15 distinct destinations from the exterior. The live city has eight distinct warp targets, including a single department store, underground and radio lobby. The bike shop, flower shop, station, houses, Global Terminal and connecting floors need individual reconciliation. |
| Ecruteak | 64×64 | 64×64 | The city, gates, Theater, Bellchime Trail and towers have dedicated reconstruction and QA. Retain the known additions and review the adaptations listed in the city checklist. |
| Olivine | 64×64 | 64×64 | QA10 covers the city, lighthouse, port and physical docked S.S. Aqua. Joe’s home, Silph and harbor offices have explicit protection. Vermilion sailing remains a separate destination/progression decision. |
| Cianwood | 32×64 | 48×44 | The pharmacy/Gym and cliff entrance exist. Verify Kirk’s, Cameron’s and the two other source houses, shore, gates and room placement. |
| Mahogany | 32×32 | 48×44 | Reconstruct Route 43 gatehouse, east house, souvenir shop/hideout geography and multi-room Gym. The workshop requires an explicit mapping or Black Ledger addition. |
| Blackthorn | 64×64 | 48×44 | Verify Ice Path and Dragon’s Den entrances, west/east and move tutor houses and Gym floors against HGSS. |

| Route | HGSS / Black Ledger grid | Connection or interior to complete or recheck |
|---:|---|---|
|29|96×32 / 52×28|Route 46 gatehouse versus a direct border.|
|30|32×96 / 28×44|Mr. Pokémon’s house and Apricorn house have distinct HGSS doors. The live route has zero warp events.|
|31|64×32 / 40×28|Violet gatehouse and the Route 31 side of Dark Cave.|
|32|32×160 / 28×64|Ruins gatehouse, Union Cave, roadside Center and Violet seam. The staged donor is shorter than the reference.|
|33|32×32 / 32×32|Route 33/Union Cave checkpoint tested Joe crossing the Azalea pavement, two Apricorn trunks and cave returns. Owner visual acceptance remains open.|
|34|32×96 / 28×44|Day Care and Ilex gatehouse. The live route has zero warp events.|
|35|32×64 / 28×36|Goldenrod and National Park/Pokéathlon gatehouses.|
|36|96×32 / 56×28|Park and Ruins gatehouses alongside Violet’s existing gate.|
|37|32×32 / 28×40|HGSS has no outdoor warp destinations. Audit terrain, both borders and the Ecruteak approach.|
|38|64×32 / 64×28|Ecruteak gatehouse, field plan and accepted encounters.|
|39|32×64 / 24×48|Moomoo Farm house/stable, Olivine approach and accepted encounters.|
|40|32×64 / 32×48|Battle Frontier gatehouse, surf access and safe scope boundary to facilities.|
|41|64×64 / 48×48|HGSS sends islands to separate entry anchors within Whirl Islands 1F. Live doors target floors 1–4. Audit water, tides and the internal return paths.|
|42|96×32 / 64×28|Ecruteak gatehouse and the distinct Mt. Mortar entrance anchors. Live entrances target floors 1, 2 and 4.|
|43|32×64 / 28×40|Mahogany and Route 43 gatehouses, and Lake of Rage.|
|44|96×32 / 48×28|Ice Path 1F entrance and split road/water.|
|45|32×160 / 28×64|Dark Cave Route 45 side, ledges, shared border with Blackthorn and Route 46.|
|46|32×64 / 28×40|Dark Cave Route 31 side and Route 29 gatehouse.|
|47|96×64 / 48×32|Cliff Edge Gate, Cliff Cave and Embedded Tower approaches. Legendary events and rewards require separate story decisions.|
|48|64×32 / 28×40|Safari approach, gate and reception. Validate field geometry. |

Of these 30 outdoor grids, three have the same width and height as the reference (Ecruteak, Olivine, Route 33). Violet has a documented eight-row extension. Matching dimensions alone does not establish visual or collision acceptance.

## Landmark and interior coverage

- **Ecruteak, Violet and Olivine** have authored city/gate/interior collections and emulator evidence. Start from the city-specific checklists when reviewing the region. The physical docked S.S. Aqua and its cabins have dedicated maps. [QA10 locations](qa10/LOCATION_CHECKLIST.md) · [Violet QA06](VIOLET_QA06.md) · [Ecruteak inventory](ecruteak-qa09-building-checklist.json)
- **Azalea kiln, Route 33 and Union Cave** have donor conversions, return-path, collision, rendering and save tests. Current visual evidence specifically covers the photographed Route 33 pavement and Union Cave rock shelves. The latest hidden-room source adds a larger Ruins hall and four rooms. Track the Water Stone and Ho-Oh conditions, north/south branches, remaining interior headers and temporary persistence deviation separately from earlier release evidence. [Kiln](AZALEA_HNS_KILN_CHECKPOINT.md) · [Cave evidence](../qa/route33-union-visual-07f2/README.md)
- **Ilex Forest, Slowpoke Well, Mt. Mortar, Dark Cave, Lake of Rage, Ice Path, Dragon’s Den, Whirl Islands, National Park, Route 47 cliffs and Safari Zone** have counterparts in the map groups. Compare outdoor entrances against the file above, then each internal floor, stair, exterior exit and meaningful room against the HGSS reference. A single foyer, generic multiple-floor layout or reachable exit leaves the rest of that site unverified.
- **Goldenrod interiors and transport**, **Pokéathlon Dome**, **Embedded Tower**, **Mahogany hideout**, **Battle Frontier entrance**, and the **Safari area variants** need individual scope and reference reconciliation. Some names have no dedicated Johto map entry. Trace actual scripts and aliases before declaring any destination implemented or removed. Keep physical geography separate from voyages, events, rewards and facilities whose gameplay decisions are deferred.
- **Safe boundaries** for Kanto and unsupported travel are documented in the existing topology. Verify the sign, collision and return journey at each boundary when the adjoining map changes. [Topology](../johto/TOPOLOGY.md)

All prior CI, emulator and owner observations apply to the versions and areas identified in their respective reports. The evidence for the newly staged branches and subsequent releases should be linked separately as they land.
