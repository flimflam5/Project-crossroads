# Johto terrain and town finishes

This revision continues the Atlas build 28c092b5. Its scope is the display of Johto's 58 outdoor layouts and 41 underground layouts, including ten towns and cities and Routes 29–48. The other 193 registered maps keep their existing interior art. Story, transport availability, Gyms, Joe, music, party, encounters, flags, map IDs and save format carry forward. This pass does not certify regional completion.

## Art and implementation

The new pixel patterns, bank edges, paired woodland crowns, raised stone, plaques and pavement ornaments are defined in `crossroads/tools/johto_terrain/`. The palette and material choices are original Black Ledger treatments. They use the existing map silhouettes and colors, including the project's credited Heart & Soul adaptations. No external art was added. See the existing donor notes in `crossroads/donor`. The GBA uses fixed 8×8 character tiles, 16-color palettes and a top-down view. Shading and inlaid crossings supply local detail within those limits.

- The west has a cool port promenade, shells, dunes and pasture trails. Two reed-covered outcrops replace pines in Route 38's pond on the same solid footprints.
- The south has the Ilex understory, fired brick in Azalea, wet ground toward Union Cave and golden street courses in Goldenrod.
- The east has orchard grass, softer Violet stone, moss, shale and a snowy ridge. The north has sage streets, fallen leaves, lake trails and exposed rock.
- Cave floors and shores use materials selected per bank. Thirteen working notices have visible plaques. The Alph chamber surround and the wall overlapping Joe in the underground hall are corrected.
- Route 42 has a dedicated dry trail and continuous cliff faces. The 114 replacement map words preserve the original collision, elevation and full behavior attributes. Gate art remains in the gate. Two outdoor banks include empty tail records for 27 off-camera buffered positions on Routes 35 and 44. The private coast and Ruins banks retain their former sizes.

`build_johto_terrain.py` reads final layouts, the 7-cell backup area and extra east column. It reserves every visible character and palette plus animation and door ranges. It then packs the new opaque quadrants, mirroring identical graphics where possible. A drawing shared by two maps must fit both. The grid contains no game state. An ID check falls back to the engine drawing when a script replaces a block. Map changes reload the relevant tiles and colors and renew the background cache even if both layouts use the same original tilesets.

## Reproduction

Run in the existing Emerald toolchain. The generator runs last in the west network build. The standalone check reproduces the terrain without writing it.

```sh
python3 crossroads/tools/build_johto_network.py --through west --check
python3 crossroads/tools/build_johto_terrain.py --check --verbose
make -j3
python3 crossroads/tools/verify_johto_terrain.py
python3 crossroads/tools/validate_original_mahogany.py
```

The verifier inspects linked graphics and compares the actual colors of new drawings on both sides of a connection. It cannot judge movement or appearance during weather and transitions. The independent libmGBA runs are described in the test tools' module docstrings. Use `johto_terrain_tour.py` for paired views, `johto_terrain_exteriors.py` and `johto_terrain_caves.py` for additional destinations, `johto_terrain_crossings.py` for recorded return trips and battery reloads, and `johto_underground_play.py --hall-sweep` for walls and text. Use disposable copies of older 128 KiB batteries and the matching ROM and ELF pair. These are automated emulator runs. The tools suppress random encounters during navigation. Survey access is temporary. The gated Alph cases use separate test fixtures.

## Delta review

1. Duplicate the battery save and load the copy through Continue. Keep the prior ROM and its save together. Avoid emulator states from a different build.
2. Walk from Azalea to Route 33 and back in the rain. Check Joe, the brick end and the grass at dusk. Enter Union Cave, read a notice and check Surf.
3. Leave Ecruteak through the green gate. Follow the three approaches on Route 42. Check the ground, cliff faces and return trip. Visit the pond on Route 38.
4. Check Goldenrod's canal, Violet's paving, Mahogany's shop, Olivine's pier, beach sand and the new tree groups. Check whether local landmarks and interactable surfaces stand out clearly.
5. Walk along the north wall of the Alph underground hall. Look at the room surrounds and Joe's hair. Save inside and check Continue after a full restart.

The owner’s Delta review and visual acceptance remain open. The downloadable test notes describe which steps ran on the delivery hash.
