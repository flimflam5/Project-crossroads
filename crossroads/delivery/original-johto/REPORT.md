# Black Ledger Johto map checkpoint

This checkpoint extends the existing Black Ledger region with original playable geography and interiors. It preserves the established Joe, residence, offices, Gym designs, starter choices, title music, encounter data and story decisions. The prior HGSS reference inventory remains a record of geographic roles and dependencies. New streets, caves, rooms and services use the project’s own layouts and existing asset banks. [Historical inventory](https://github.com/flimflam5/Project-crossroads/blob/189325b4ed2b00ce86f36b7bf2413ad5faf32459/crossroads/hgss/REGIONAL_COMPLETION_2026_12.md) · [Existing donor provenance records](https://github.com/flimflam5/Project-crossroads/tree/189325b4ed2b00ce86f36b7bf2413ad5faf32459/crossroads/donor) · [Engine credits](https://github.com/flimflam5/Project-crossroads/blob/189325b4ed2b00ce86f36b7bf2413ad5faf32459/CREDITS.md)

## Build

The tested game source is `591cb0c6f176447486128efa1cf3d7a071e72d75`. The 32 MiB GBA checksum is `ca4f6cefc4d978edaa390794f1332d08d556d52b8c529d7cf39521ab903dc006`. The linker used 30,787,592 ROM bytes and left 2,766,840 bytes before padding. There are 240 registered map IDs, with 35 appended beyond Map Recovery. Of the existing maps, 83 had terrain, events or local script changes.

The bundled index verifies blockdata, borders and compiled warp tables against the frozen ROM for all 240 registered maps. Every previously published map slot stays in place. The index groups map registrations and compiled byte checks. All 80 source and built-ROM regressions passed after a QA-only preservation-check update. The native result files record the interactions actually played.

## Cities and towns

| Location | Map and interior checklist | Scope still open |
|---|---|---|
| New Bark | Retains Elm’s lab and upper floor, residence floors, neighboring house floors, Center, Mart, municipal facilities and the water and road approaches from Map Recovery. | Beyond the existing Tohjo Falls approach, eastward travel remains a Kanto boundary. |
| Cherrygrove | The Center, Mart and established coastal houses remain. The legacy Gym-named map slot houses the community hall. The hall, rest house and workshop now have separate furnishing, sign and guide arrangements. | Owner visual review of the three municipal rooms. |
| Violet | Established school, houses, Center, Mart, Gym and paired gatehouses remain. The Route 32 road now has three usable lanes. Sprout Tower has visible supports for its three readable notices. | Scope for any untested door or interaction is listed in the evidence ledger. |
| Azalea | Garden and listening court, furnished home and workshop. Center, Mart, Charcoal Kiln and accepted custom Gym retained. The Well entrance leads to its existing two-floor site. | Story and rewards at Slowpoke Well follow the prior project. |
| Goldenrod | Civic blocks, Center and communication basement, Mart, custom Gym, residence and workshop, bicycle workshop, flower shop, name and friendship services, researcher house, game corner, records office, department store with upper floors and basement, radio lobby and three upper rooms, underground, station, platform and depot. | The station, platform and public passages connect locally. Intercity rail needs a destination and progression. The communication floor retains the prior project rules. |
| Ecruteak | Accepted exterior, houses, Center, Mart, custom Gym, east and west gatehouses, Theater, Bellchime barrier passage, Trail and tower collection retained. The Burned Tower memorial now sits on visible ruined timber. | Normal controller movement checked the green-roof area and nearby boundaries on the Map Recovery build. The exact route from the screenshot remains unidentified and needs comparison in Delta. |
| Olivine | Existing residence, Silph and harbor offices, Gym, houses, café, Center and Mart, lighthouse and elevator, terminal, quay and docked ship remain. The port landing timber correction was already delivered in Map Recovery. | Review the retained port frontage and artifact from the owner’s screenshot in Delta. Sailing remains a separate feature. |
| Cianwood | Original coast-facing streets, pharmacy, custom Gym and existing Center/Mart retained, with furnished home/workroom layouts and individual local conversations. The pharmacy retains four existing items and stocks four local herbal remedies through the native shop. | Flight and water approach evidence is recorded separately from validation of room contents. |
| Mahogany | Service yard and side gardens around the protected Gym forecourt. Center, Mart, home, workshop and original public supply office. Corrected the four local rooms that displayed incorrect floor tiles, including Lake Watch. | A hideout story and its rewards require a separate decision. |
| Blackthorn | Original gardens, accepted Gym, clinic and Mart entrances, home and workshop, northern ice and western Den approaches. | Dragon’s Den rites and reward decisions remain outside the map work. |

## Routes and landmarks

| Location | Geographic checklist |
|---|---|
| Route 29 and Route 46 gate | Existing Cherrygrove and New Bark road, shared gate with matching furniture and collision, and northern mountain branch. |
| Route 30 | Existing trail, Apricorn House and Mr. Pokémon’s house. |
| Route 31 | Existing trail, Violet gate and Dark Cave approach. |
| Route 32 | Roadside Center and lower room, Alph gate, Union Cave access and corrected Violet road width. |
| Route 33 | Earlier recovered paved Azalea transition, rain, trees, sign and apricorn locations, and Union Cave entry. |
| Routes 34 and 35 | Creek ranch trail, established day-care system in its proper barn, Goldenrod and Ilex connection, park approach and independent Route 36 spur. |
| Route 36 | Park and Alph gate connections, matching solid gate interior planter, and Dig sign placed clear of the Route 37 crossing. |
| Route 37 | Continuous Violet-region approach and Ecruteak border, ledges and three established apricorn interactions. |
| Routes 38 and 39 | Retained Ecruteak–Olivine approaches, farm/farm interior, grass and town border. |
| Routes 40 and 41 | Original shores, dry reef shelves, Surf channels, four Whirl Islands mouths and returns, and the three-lane northern approach to the staffed Frontier visitor gallery and practice promenade. |
| Routes 42 and 43 | Original bent trail and ridge road, three marked Mt. Mortar mouths, north passage to the Lake. Ecruteak and Mahogany seam positions retained. |
| Routes 44–46 | Original eastern road, water shore, connecting ledges and signed cave approaches. Links to Mahogany, Ice Path, Blackthorn, Dark Cave and the Route 29 gate preserved. |
| Routes 47 and 48 | Original tidal cliffs, cave mouths, Observatory spur and sheltered meadow route. Three connected walking lanes continue to Safari Gate. |
| Union Cave and Ruins of Alph | Earlier recovered three cave floors, both Alph cave exits, chamber and research areas and hidden rooms. Four true cave thresholds now show visible rock mouths at the existing arrows. The earlier recovery includes controller proof of the photographed floor, arrows, ladder and Survey Surf. |
| Slowpoke Well and Ilex Forest | Separate spring and reservoir galleries, reciprocal ladders, a loop and clearings, north staffed gate and both entrance leaves. |
| National Park | Shore walking circuit, park pavilion, both mats and links to the Goldenrod and Ruins corridors. |
| Ecruteak landmarks | Theater, Trail, Bell Tower and Burned Tower use the retained authored floors and dedicated evidence. |
| Olivine Port and S.S. Aqua | Staffed terminal, external quay and gangway, public ship hall, captain’s room, four cabin wings and lower deck. Docked rooms and normal returns were independently exercised in Map Recovery. |
| Whirl Islands | Four original cavern layouts with shoreline landings, native Surf trails, reciprocal ladders and registered exits. |
| Mt. Mortar and Lake of Rage | Four original cavern floors linked to their three route mouths, with the GBA’s solid black outside-cave tile on the far side of the rock silhouette. Lake shore loop, piers, lookout, island and furnished Lake Watch hut. |
| Dark Cave, Ice Path and Dragon’s Den | Three Dark Cave floors, four Ice Path floors with native slides, and two Den floors. The new floor plans keep registered entry/return ordinals. |
| Cliff Observatory and Cliff Cave | Two Observatory rooms with weather displays and staff, two cave floors with a dry bypass and Surf pools, Cliff Edge gate and two exterior returns. |
| Safari Gate and Wetlands | Reception, native clinic with nurse and PC, Mart, public wetland boardwalks and a furnished field station. |
| Frontier and Silver Ridge | Accessible original local promenade and visitor gallery, plus a signed Silver Ridge approach and two original caverns. |
| Tohjo Falls | Two original river galleries connect through native stairs and give the New Bark approach distinct shores and waterfalls. Existing map IDs, transition ordinals and the eastward Kanto boundary are retained. |

## Travel, story and services

Hold **R** while talking to the survey desk in the Olivine Harbor Office with a free party slot to claim the existing test kit. The exact-ROM run claimed the Level 100 Pidgeot with Fly and the Running Shoes through the normal dialogue, retained the original party and starter, and confirmed the one-time grant. Joe’s two bicycle states, rod animation, Surf directions and return to walking were exercised in the same build.

- **S.S. Aqua.** The terminal, gangway and docked ship are explorable. Intercity sailing requires an implemented Vermilion berth, reciprocal return, and a decision about timetable, eligibility and trip state. The existing docked-service message reflects that state.
- **Rail.** Goldenrod’s station, platform and underground form a local pedestrian loop. An intercity route needs a destination station, reciprocal travel and access rules.
- **Facilities.** Black Ledger’s public Safari wetlands, cliff observatory and Frontier visitor grounds have their own map roles. Safari capture and configurable areas, the official Battle Frontier facilities, Pokéathlon competitions and Embedded Tower legendary events still need explicit scope and progression.
- **Kanto and League.** The local New Bark journey and two Tohjo Falls floors lead to the project’s existing eastward boundary. The remainder of that corridor and League progression are outside this build.
- **Battles and rewards.** The map work preserves the currently authored battles, teams, encounters, story flags and rewards. New public rooms add local interactions under the existing badge, encounter and story rules.

## GBA adaptations

The project encodes one elevation and collision state per 16×16 metatile. Authored terraces, paths, adjacent floor maps and separate warp cells represent places where a DS camera shows overlapped geometry. The GBA camera reads across map seams, so connected roads align across their full usable widths and retain streaming margins near unchanged exteriors. Doors use explicit source and arrival cells, and visible two-leaf passages use separate working thresholds. The listed original landmarks serve local map roles even where the reference’s larger activity or travel system remains outside this revision.

## Evidence and review

The archive provides the exact target ROM checksum, source tree and patch checksums. Its map index records every registered map ID, layout, registered navigation event coordinates, and whether the source terrain or scripts changed. Map registration comes from the generated source. The native summaries give the separate gameplay coverage.

- **Automated source verification.** Refer to the exact-source validation summary for map-generation reproducibility, stable IDs, collision/elevation, navigation and protected assets. The static summary describes these checks separately from the in-game tests.
- **Controller tests in mGBA.** The archive labels the build recorded by each native report. Actions were performed with controller direction and button presses after loading copied in-game batteries. Where a run suppressed random encounters to isolate movement, its report states that. Prior checkpoint recordings remain separately labeled.
- **Delta review.** The screenshots and recordings document the recorded paths and camera frames. The owner’s Delta comparison and decisions on the open travel and story features remain pending.

### Exact delivery-ROM gameplay

| Scope | Native controller checks |
|---|---|
| Town roads and signs | Cherrygrove’s eight exterior doors, the Center and Mart exit leaves, municipal furnishing and service interactions, and three old room saves. Both directions of the three Violet road lanes. Route 29 and Alph shared gate approaches. Sprout notices on three floors. Burned Tower’s placed notice, reciprocal ladder and walk-away. Ecruteak solid trunks, ordinary-ground arrows and green-roof perimeter from the tested routes. |
| Azalea, Ilex Forest and the park | 62 cases covered doors, ladders, full-width road crossings, tree bumps, Day Care interactions and two fresh Save/cold Continue journeys. Four genuine prior batteries relocated onto safe land and walked away. |
| Mahogany Highlands | Four corrected public room floors. Ranger dialogue and doorway round-trip, arrival walk-away and Save/cold Continue. Mt. Mortar’s four floor transfers from the east back to the west. Three Lake batteries covered old dry to safe dry, retained Surf water, and old Surf to an accessible bank away from the new island. |
| Cianwood and Route 40 | The full coast produced 58 native records and 40 warp crossings, including eight Cianwood thresholds, all four Whirl mouths, six stairs and a dry return to Olivine. Five older saves recovered or retained Surf. The rebuilt dispensary supported an actual purchase and exit. Three Frontier lanes worked both directions, with the gallery, desk, exhibits and Atlas. |
| Olivine and the docked ship | Focused exact fixtures plus a native tour of all seven ship maps and 12 physical components. Native contacts, dock return, and normal Save/cold Continue in every component. The exhaustive ship-wall sweep remains open. |
| Union Cave and the Alph pockets | Four visible cave exits through Routes 32 and 33 and both Ruins pockets, each with a native return. Basement ladder, the photographed positions, true exit arrows, and Joe Surf. |
| Cliff coast and Safari | Seven exact interior views, both mats for the clinic and Mart, normal shop purchase, nurse and PC, and four legacy migrations. The separate clinic test seeded a low-HP fixture before using the actual nurse interaction. |
| Goldenrod civic district | Station, platform, underground and depot returns. All four radio floors in both directions, native station Save/cold Continue and the three department-store stock menus. |
| Eastern mountain trails | Ice Path slides on all four floors, Blackthorn doors and shopping, Silver Ridge and two cave rooms, and old Route 46 Continue recovery. |
| Tohjo Falls | Native stairs and entrances between New Bark and the two galleries, lower cliff collision, Joe Surf and dismount, readable east boundary, and return to New Bark. |
| Fly, field actions, title and battles | Twelve registered Fly destinations with tested arrivals, and a native post-flight Save and cold Continue. Native test-kit claim, Joe bicycle states, Surf and fishing. Exact build title audio and an existing practice-battle loss returning to the Olivine Center passed their respective tests. |

### Additional exact-ROM checks

- Goldenrod’s native tour exercised 70 doorway and stair movements with walk-away checks. The separate light-board replay confirmed that a wrong answer resets the puzzle and that the correct answers clear it. Joe could walk away after both outcomes.
- The Safari controller runs covered 11 round-trip door or stair links, 16 physical ladder approaches, nine trail lanes in both directions and 61 collision approaches. A separate native circuit saved and cold-continued in all 13 tested locations and returned to Cianwood. Joe entered Surf from the pond boardwalk and dismounted on the opposite shore.
- Thirty-two frames of B-running carried Joe three tiles on Route 39. The walking trial carried him two tiles. Both actions retained Joe’s sprite in native video memory.

### Earlier native evidence

- **Map Recovery, `d2d16663`.** Verified the photographed Union Cave and Route 33 approaches with controller movement and Survey Surf, the known Olivine timber landing, directional door and gangway approaches, ship rooms and services, city collision, and old-save interactions. The port walkthrough and screenshot in that archive remain available. [Playable Map Recovery archive and evidence](https://raw.githubusercontent.com/flimflam5/Project-crossroads/eaa447a2897f941249056e854c3caab13d13f382/crossroads/delivery/recovery-checkpoint/BlackLedger-Map-Recovery-d2d16663.zip)
- **Regional preview, `f831bd20`.** Used genuine prior batteries to check walking, Surf and island Continue cases in the highlands and shoreline recovery on the coast. Native routes exercised the three Mt. Mortar mouths and all four floors, Cianwood doors and Whirl stair returns, Route 34 Day Care access, park and forest gates, the Route 36–37 approach, three Violet road leaves, and the Ecruteak green-roof, tree and ordinary-ground arrow checks. This preview exposed incorrect floor graphics in several furnished rooms and the cave surround. The updated source and delivery ROM use the corrected land and cave tiles.
