# Black Ledger map recovery

| Item | Verified identity |
|---|---|
| Game source | `189325b4ed2b00ce86f36b7bf2413ad5faf32459` |
| Playable ROM SHA-256 | `d2d1666322f5d18927092d07b753c16596b86d848e40fda5216d7cb6f412a71e` |
| Rebuilt comparison ROM SHA-256 | `2f9a2701565e1d59f5b443e5e6fe19841ed1b4a2f9b26a8e8315079ac424ac1e` |
| BPS source edition | Published eastern checkpoint `f83d1c1e76095daebee12bbe940aed52298d6cddf1378a86c7a42fcc6226e3e1` |
| Build size | 30,648,920 linked bytes in a 32 MiB GBA image |

The prior draft head `e026f656dd1955841fbf5a207eed63c7a77ee3b2` rebuilt to its exact previous checksum. The new build continues that source. Earlier public builds remain available. Tests produced fresh batteries through normal play on the published eastern ROM and continued copies of those files. The test files are separate from owner saves.

| Location | Repairs and observed mGBA results |
|---|---|
| Route 29 and Route 46 gate | Before the change the shared tile bank drew an opaque idle window character over the entire room. The fixed character is transparent. Both outdoor leaves on each side worked. Walked through in both directions and away after returns, spoke to the guard, saved inside, cold-continued and verified Joe, the starter choice and party data. |
| Route 36 and Ruins north gate | Same underlying rendering defect and corrected shared tile bank. Verified both leaves from Route 36 and both from the Ruins, both return journeys, walking away, the attendant and cold Continue. The previously flat frame shows the gate and complete Joe sprite. A separate old Route 36 save relocated from newly blocked (53,14) to (54,14), then walked to (55,14). In-game Save and cold Continue preserved that position, both party Pokémon, bag, money, coins, PC items and box bytes. |
| Olivine terminal north side | Six visual cells now show timber at the pier and landing instead of drawing the blue roof across the walking surface. The GBA uses the same north-facing thresholds, arrival tiles and collision as the recovered project. Tested both leaves in both directions, horizontal approach, facing, full Joe visibility, walk-away and normal Save/Continue on the east approach. The screenshot comparison sampled timber beside Joe on both leaves. Olivine’s city collision run also passed 199 dry approaches to 13 buildings and three trees, and 24 Surf approaches to the port. |
| Quay and docked S.S. Aqua | The docked ship has a working physical gangway. Across the terminal, quay, inspection passage and gangway, tested 19 front segments and 50 reachable controller approaches. Seven lateral starts are physically unavailable at walls or rails. All tested arrivals, facing and walk-aways passed. The dock notice still applies to departures. The Vermilion destination, ticket eligibility, sailing state and return journey are unfinished. The Harbor Office’s established local services are separate. All seven docked ship maps passed room traversal and the return to Olivine. Each of the 12 room sections passed normal Save and cold Continue. Fourteen NPC or sign interactions and both berth choices passed. The berth test used 1 HP and poison in test RAM. A separate native sweep checked 1,169 blocked wall and furniture approaches across all ship rooms. All passed. |
| Route 33 and Union Cave | Rechecked all four photographed pavement approaches, the two Apricorn trunks, four cave viewpoints, one ladder round trip and the absence of an exit arrow on ordinary ground. The four tested cave exits displayed arrows at their proper thresholds, returned correctly and covered Route 32, Route 33 and both Ruins pockets. The Azalea border and cave entrance worked both ways. Normal Save and cold Continue worked on Route 33 and inside Union Cave with party, boxes, flags, decoded inventory and starter data preserved. |
| New Bark and Cherrygrove | Cherrygrove passed eight building round trips and 18 recorded checks. New Bark passed nine exterior round trips, both stairs, the lab apartment and the Tohjo return across 24 records. Both older saves passed cold Continue and a new normal Save/cold Continue with party, decoded inventory and boxes preserved. Ordinary walking increased friendship during the tours. |
| Ecruteak gates | Rechecked eight west/east gate render cases, including Joe at both walking overlaps, the three genuinely closed façade labels and six service-desk conversations. The historical green-roof report is still unmatched to a specific façade and build. |

## Checks and evidence

- **Automated source and build** passed all 80 commands, including built map inclusion, generator repeatability, immutable map and save ID checks, collision, field graphics and the host Continue fixtures.
- **mGBA 0.10.5** played the actual 32 MiB delivery ROM with controller input. The native captures identify both ROM checksums. Navigation suppresses random encounters in test RAM. Originals and private fixtures are excluded from delivery.
- **Field controls** the harbor office test kit granted the level 100 Pidgeot with Fly and the Running Shoes once. Actual controller tests flew to ten towns and the Route 32 Center, cancelled Fly, and saved and reloaded after flight. Joe’s graphics passed in Fly, four-direction Surf, fishing, Mach Bike, Acro Bike and running. The bike and rod items were supplied in test RAM. Dive, garden actions and the VS Seeker still need normal play verification.
- **Title** cold boot, native title display, animation, menu handoff and soft reset passed.
- **Delta** owner visual review is pending. The test ROM is the GBA image identified by the SHA-256 above.

## Work still open

The whole region remains unfinished. Existing Black Ledger content stays available while the remaining geography, interiors and services need an original design pass and gameplay review. Route 34 and Day Care work from the interrupted local session did not survive the remote checkpoint. The earlier Azalea kiln and Route 33 releases are preserved. S.S. Aqua remains explorable at the dock.

### Regional checklist

The recovered project registers 205 maps across both Johto map groups. The count includes original Black Ledger locations, legacy layouts and locations with unfinished interiors.

| Area | State at the recovered checkpoint |
|---|---|
| New Bark, Route 29 and Route 46 gate | New Bark has its lab, furnished floors and original services. Route 29 and lower Route 46 use the staffed gatehouse. The upper Route 46 network still needs its own pass. |
| Cherrygrove and Routes 30–31 | Eight Cherrygrove entrances, both services and three houses exist. Routes 30 and 31 have individual controller evidence from the eastern release. Some original municipal interiors still need furnishing, and Dark Cave needs its own pass. |
| Violet and Route 32 | Authored Violet schools, homes, services, Sprout Tower and gatehouses. The Route 32 Center, approach and Union Cave entrance already have controller evidence. |
| Ruins of Alph and Union Cave | Union Cave has three floors and distinct Ruins connections. The expanded Ruins exterior and two gate routes are in the recovered source. The east puzzle rooms and event persistence remain incomplete. |
| Azalea and Route 33 | The Azalea kiln has a separately published tested checkpoint. The Azalea town pass, Slowpoke Well, Ilex Forest and the unfinished local gate connections remain. Route 33 has earlier pavement and Apricorn fixes. |
| Goldenrod, Routes 34–35, National Park and Pokéathlon | Working connections and some local facilities exist. The ranch, full department and radio floors, passageways, houses, station, park gates and Dome still need content, service and visual review. |
| Routes 36–37 and Ecruteak | Routes 36 and 37 have revised roads and staffed gates. Ecruteak’s Theatre, Gym, gates and towers have prior dedicated QA. The exact green-roof report and owner Delta review remain open. |
| Routes 38–39 and Olivine | Existing roads, accepted encounters and Moomoo Farm remain. Olivine’s lighthouse, original offices, home, terminal and docked S.S. Aqua have earlier review. Ship departures remain deferred. |
| Cianwood and Routes 40–41 | The existing shore, pharmacy and Gym are registered. Whirl Islands entrances, floor routing, the Frontier connection and local interiors remain incomplete. |
| Mahogany, Routes 42–44 and Lake of Rage | The regional outline is reachable. Mt. Mortar, Ice Path, the gatehouse, souvenir shop and hideout, local rooms and full return journeys need review. |
| Blackthorn, Routes 45–46, Dark Cave and Dragon’s Den | Existing maps and connections need the detailed terrain, interior, collision and old-save pass. |
| Routes 47–48 and Safari Zone | Existing coastal and Safari approach maps need expanded facility/interior review, traversal and return testing. |

The older Route 33, Union Cave and kiln downloads remain separate checkpoints. Source descriptions name previous reference shapes and donor origins. For this recovery the map headers, coordinates, warp IDs and permission grids remain unchanged. The graphic fixes use the existing Black Ledger project resources. The GBA gates use shared flat artwork, arrow thresholds and a single central return tile per façade side. Olivine preserves a separate return tile for each porch leaf.

## Additional gameplay on the same ROM

- At Ecruteak the Theater’s five performers moved and returned, the Mart sold a Poké Ball for the original price, and the Center PC and nurse worked. The upstairs and basement stairs worked both ways. The lower basement floor, a house and the Center each passed normal Save and cold Continue. The house check also exercised a private legacy cached-layout fixture.
- Stepping off either tested Ecruteak Gym bridge half returned Joe to the entrance. A Morty practice battle loss sent Joe to the local Center with the expected arrival and healing. The healing and loss checks used a private HP fixture.
- The ship wall sweep verified normal direction input into the expected blocked cells in all seven deck and cabin maps. Each of the 12 room sections passed Save and cold Continue again, and the run returned to Olivine.
