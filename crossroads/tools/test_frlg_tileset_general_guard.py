#!/usr/bin/env python3
"""FireRed/LeafGreen must not link Emerald's gTileset_General.

The Johto hedge draw path in field_camera.c referenced that symbol
unconditionally, so both FRLG CI jobs failed at link time.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/field_camera.c").read_text()
assert "gTileset_General" in source
# The Emerald hedge check is the only new reference; it must be compiled out
# of FireRed and LeafGreen.
idx = source.index("mapLayout->primaryTileset == &gTileset_General")
window = source[max(0, idx - 500) : idx]
assert "#if !IS_FRLG" in window, "gTileset_General use is not guarded for FRLG"
print("FRLG tileset guard: field_camera.c keeps gTileset_General inside !IS_FRLG.")
