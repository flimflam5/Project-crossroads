#!/usr/bin/env python3
"""Prove each Ruins of Alph picture puzzle can reach the solved board.

Locked tiles must already sit in their solved slots. Every other tile can be
picked up, swapped with another free tile, dropped on any empty slot, and
rotated in place. Those rules are enough to place every tile and turn it
upright. This is a rules check, not an emulator playthrough.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / "src/data/sliding_puzzles.h").read_text()
LAYOUT_SRC = TEXT.split("sPuzzleLayouts", 1)[1].split("sTileOrientations", 1)[0]
ORIENT_SRC = TEXT.split("sTileOrientations", 1)[1]
SOLVED = (
    (0, 1, 2, 3, 4, 0),
    (0, 5, 6, 7, 8, 0),
    (0, 9, 10, 11, 12, 0),
    (0, 13, 14, 15, 16, 0),
)
CHAMBERS = {
    "RuinsOfAlph_NortheastChamber": ("KABUTO", 0),
    "RuinsOfAlph_SouthwestChamber": ("OMANYTE", 1),
    "RuinsOfAlph_SoutheastChamber": ("AERODACTYL", 2),
    "RuinsOfAlph_NorthwestChamber": ("HO_OH", 3),
}


def parse_named(src, name):
    match = re.search(rf"\[SLIDING_PUZZLE_{name}\]\s*=\s*\{{(.*?)\n    \}}", src, re.S)
    assert match, name
    rows = []
    for row in re.findall(r"\{([^}]+)\}", match.group(1)):
        vals = [tok.strip() for tok in row.split(",") if tok.strip()]
        rows.append(vals)
    assert len(rows) == 4 and all(len(row) == 6 for row in rows), (name, rows)
    return rows


def prove(name):
    layout = parse_named(LAYOUT_SRC, name)
    orient = parse_named(ORIENT_SRC, name)
    tiles = []
    locked_homes = set()
    free_tiles = []
    free_slots = []
    for r in range(4):
        for c in range(6):
            token = layout[r][c]
            tile = 0 if token == "__" else int(token)
            locked = orient[r][c] == "IMMOVABLE_TILE"
            if tile:
                tiles.append(tile)
            if locked:
                assert tile == SOLVED[r][c] and tile, (name, "locked tile is away from home", r, c, tile)
                locked_homes.add(tile)
            else:
                free_slots.append((r, c))
                if tile:
                    free_tiles.append(tile)
                    assert orient[r][c].startswith("ORIENTATION_"), (name, r, c, orient[r][c])
    assert sorted(tiles) == list(range(1, 17)), (name, tiles)
    needed = [SOLVED[r][c] for r, c in free_slots if SOLVED[r][c]]
    assert sorted(free_tiles) == sorted(needed), (name, free_tiles, needed)
    return len(free_tiles), len(locked_homes)


def main():
    code = (ROOT / "src/sliding_puzzle.c").read_text()
    assert "CheckForSolution" in code
    assert "tile->sOrientation != ORIENTATION_0" in code
    assert "gSpecialVar_Result = sSlidingPuzzle->solved" in code
    for chamber, (puzzle, puzzle_id) in CHAMBERS.items():
        scripts = (ROOT / f"data/maps/{chamber}/scripts.inc").read_text()
        assert f"setvar VAR_0x8004, {puzzle_id}" in scripts, chamber
        assert "special DoSlidingPuzzle" in scripts
        assert "goto_if_eq VAR_RESULT, TRUE" in scripts
        free_count, locked_count = prove(puzzle)
        print(f"{chamber} {puzzle}: {locked_count} locked tiles home, {free_count} free tiles can be placed and rotated")
    print("PASS: all four Alph picture puzzles can reach the solved board.")


if __name__ == "__main__":
    main()
