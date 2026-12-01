"""Compare eastern overrides to the exact stable pre-HGSS Black Ledger headers."""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "b4d14a260b"
MAPS = {"JohtoRoute30", "CherrygroveCity"}


def validate(name, digest):
    path = f"data/maps/{name}/map.json"
    source = subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT)
    assert hashlib.sha256(source).hexdigest() == digest, (name, "pre-HGSS header")
    expected = json.loads(source)
    actual = json.loads((ROOT / path).read_text())
    if name == "CherrygroveCity":
        next(c for c in expected["connections"] if c["direction"] == "up")[
            "offset"
        ] = 20
    elif name == "JohtoRoute30":
        expected["layout"] = "LAYOUT_HGSS_ROUTE30"
        for c in expected["connections"]:
            c["offset"] = {"up": -32, "down": -20}[c["direction"]]
        original = expected["object_events"][0]
        original.update(x=4, y=18)
        for x, y in ((9, 67), (18, 5)):
            expected["object_events"].append(
                dict(
                    original,
                    x=x,
                    y=y,
                    graphics_id="OBJ_EVENT_GFX_APRICORN_TREE",
                    script="HgssRoute30_ApricornTree",
                )
            )
        expected["object_events"].append(
            dict(
                original,
                x=15,
                y=7,
                graphics_id="OBJ_EVENT_GFX_CUTTABLE_TREE",
                script="EventScript_CutTree",
                flag="FLAG_TEMP_11",
            )
        )
        expected["warp_events"] = [
            dict(
                x=11,
                y=67,
                elevation=0,
                dest_map="MAP_JOHTO_ROUTE30_APRICORN_HOUSE",
                dest_warp_id="0",
            ),
            dict(
                x=24,
                y=6,
                elevation=0,
                dest_map="MAP_JOHTO_ROUTE30_MR_POKEMON_HOUSE",
                dest_warp_id="0",
            ),
        ]
        sign = expected["bg_events"][0]
        sign.update(x=10, y=75)
        for x, y, script in (
            (17, 44, "HgssRoute30_Junction"),
            (5, 31, "HgssRoute30_North"),
            (22, 6, "HgssRoute30_HouseSign"),
        ):
            expected["bg_events"].append(dict(sign, x=x, y=y, script=script))
    else:
        raise ValueError(name)
    assert actual == expected, (
        name,
        "unrelated header, actor, sign, warp or connection changed",
    )
