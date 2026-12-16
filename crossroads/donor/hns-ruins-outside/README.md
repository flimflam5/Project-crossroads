# Heart & Soul Ruins exterior conversion — reference preview

This directory contains pinned, checksum-verified source data for a **non-playable**
Ruins of Alph exterior conversion. Run `python3 crossroads/tools/prepare_hns_ruins_outside.py --output /tmp/black-ledger-ruins-preview`.
The output is required to be outside the repository and preserves 2,208 donor
cells' collision/elevation and source metatile attributes while packing 189
metatiles, 317 graphics, and eight palette banks into Emerald-indexed data.
The eight banks need an explicit six-primary/two-secondary palette arrangement
when eventually installed. The exporter does **not** register tilesets, maps,
warps or events and does not prove movement, water, layers or animation.

Donor: [Pokémon Heart & Soul](https://github.com/PokemonHnS-Development/pokehns-expansion/tree/167aa6d537b109bb229c231ddce4616974c4da71), revision
`167aa6d537b109bb229c231ddce4616974c4da71`. Exact upstream paths and SHA256
hashes are recorded in `source-sha256.json`. The donor asks for Pokémon Heart
and Soul and the full chain of upstream credits. Its collective credits list
Crystal Advance/Kertra, Fire Gold/blackfragrant, SkidMarc25, Ekat99,
TheDeadHeroAlistair, Johto Redrawn Team, zatavares852, lbsbezerra, WesleyFG and
Kalarie. These are aggregate credits; individual source-file authorship and
asset-specific redistribution terms remain unverified.

The donor's Ruins exterior is 46×48; HGSS's reference world matrix covers 32×64.
The donor's direct B1F-to-Ruins cave links omit HGSS's distinct 1F and B2F
connector pockets. This conversion is a source of compatible pixels and tile
facts, **not** an approved HGSS map. Do not register it unchanged or replace
Black Ledger's current Ruins map without reconstructing geography, events,
old-save positions, chamber interiors and reciprocal connections.

`crossroads/donor/hns-union-cave/hgss-corrected-warp-plan.json` inventories the
actual HGSS cave connector anchors. Run `python3 crossroads/tools/validate_hgss_union_cave_connections.py`
to validate the pinned reference, old warp-index destinations and proposed
reciprocal graph. References and notes are in the Union Cave donor README.

## Public Ruins map in Black Ledger

The public exterior uses the two vertically adjacent HGSS world cells at (13,8) and (13,9). Its northeastern and southeastern chambers, double hall entrance, research center, north and east gatehouses, two pools, ledges, trees and fragments of ruined buildings follow model placements and the 2,048 terrain permissions from map header 113. Joe still enters the separate western overlooks from Union Cave. Those overlook maps retain their existing IDs, as do both regional gatehouses and the research center.

The new renderer draws H&S ground, gatehouses, vegetation, carved ruins and signs using the donor and upstream credits above. A recolored Black Ledger house supplies the lab's blue roof. Eight frames from Emerald's original water animation supply the GBA lake. The GBA camera has no 3D props or perspective. Ruined structures have clear ground tiles wherever the player can pass through a broken wall, and eight extra columns of impassable forest let the east-facing gate remain visible while keeping its original HGSS approach at x31.

The world matrix and terrain NARC used for geometry are from pret/pokeheartgold revision `6bf138d6035aa6b43d6f8f4132a12df70f86dcec`. The checked-in extractor verifies both input Git blob IDs. To reproduce the reference JSON, pass the world matrix and land-data NARC to `crossroads/tools/extract_alph_public_geometry.py --matrix MATRIX --terrain NARC --output JSON`. The Johto generator renders, compiles and installs the exterior. HGSS exterior and research center screenshots provided the visual references. [HGSS exterior](https://archives.bulbagarden.net/media/upload/4/49/Ruins_of_Alph_Outside_HGSS.png) · [HGSS research center](https://archives.bulbagarden.net/media/upload/5/58/Ruins_of_Alph_Research_Center_HGSS.png)
