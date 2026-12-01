# Route 32 Pokémon Center

HGSS uses standard Pokémon Center matrices 0073 and 0077 on Route 32. Both matrices and both floor connections appear in Ecruteak and Violet as well. The generator uses Black Ledger’s Ecruteak reception and furnished B1F layouts for these two Route 32 maps. Route 32 has its own staff, visitors, exit destination and heal record. The H&S donor has a single Center room and one exit. The two-floor plan follows HGSS. [HGSS map headers](https://github.com/pret/pokeheartgold/blob/6bf138d6035aa6b43d6f8f4132a12df70f86dcec/src/data/map_headers.h) · [H&S map](https://github.com/PokemonHnS-Development/pokehns-expansion/blob/167aa6d537b109bb229c231ddce4616974c4da71/data/maps/Route32_PokemonCenter_hns/map.json)

| Location | Implementation |
| --- | --- |
| Roadside entrance | The HGSS door is at (20,130). Seven northern compatibility rows put the GBA door at (20,137). Its interior exit mat covers (8,19) and (9,19). Both return through the same outdoor doorway. |
| 1F | Standard nurse, PC, rear communications desks and lower waiting room. The fisherman at (4,15), traveler at (12,12), and Apricorn collector at (1,18) have Black Ledger dialogue. The raised HGSS rear desks project to the GBA layout’s counter row. |
| B1F | Escalators connect 1F (14,17) and B1F (14,10). Three attendants use the project's existing communication desk script. DS wireless services and the original gift events remain deferred. |
| Whiteout | The Center's own heal location uses the first-floor nurse and places Joe at the native healing counter. The road landing is (20,138). |

The Route 32 event records supply staff and visitor positions, the door and both stair endpoints. [1F events](https://github.com/pret/pokeheartgold/blob/6bf138d6035aa6b43d6f8f4132a12df70f86dcec/files/fielddata/eventdata/zone_event/163_R32PC0101.json) · [B1F events](https://github.com/pret/pokeheartgold/blob/6bf138d6035aa6b43d6f8f4132a12df70f86dcec/files/fielddata/eventdata/zone_event/164_R32PC0102.json)

Integration checks must exercise both exit leaves, the escalators, nurse/PC, whiteout and normal Save/Continue on the delivery ROM. The source-only floor check verifies walkable clearances and the route, stair and respawn contracts.

The Ruins gatehouse shares HGSS matrix 0070 with the Ecruteak horizontal gates. Its east end leads to Route 32 and its west end leads to the public Ruins grounds. Black Ledger uses the furnished three-row GBA gate interior. All three west aisles return to their matching rows on the Ruins forecourt. The two lower east aisles share the lower of the two Route 32 thresholds. The desk guide stands at the face of the booth so Joe can talk to him. The other two visitors occupy their source positions. [Gate events](https://github.com/pret/pokeheartgold/blob/6bf138d6035aa6b43d6f8f4132a12df70f86dcec/files/fielddata/eventdata/zone_event/095_R32R0101.json)
