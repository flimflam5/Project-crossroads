"""Compare eastern overrides to the exact stable pre-HGSS Black Ledger headers."""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "b4d14a260b"
MAPS = {
    "JohtoRoute30",
    "CherrygroveCity",
    "CherrygroveCity_PokemonCenter_1F",
    "CherrygroveCity_Mart",
}


def cherrygrove_heal(table):
    next(
        h
        for h in table["heal_locations"]
        if h["id"] == "HEAL_LOCATION_CHERRYGROVE_CITY"
    ).update(x=52, y=8, respawn_x=8, respawn_y=13)


def city_header(expected):
    expected["layout"] = "LAYOUT_HGSS_CHERRYGROVE"
    for c in expected["connections"]:
        c["offset"] = {"up": 32, "right": 0}[c["direction"]]
    for o, (x, y) in zip(
        expected["object_events"], [(49, 23), (42, 15), (50, 18), (54, 12)]
    ):
        o.update(x=x, y=y)
    expected["object_events"].append(
        dict(
            expected["object_events"][0],
            x=18,
            y=22,
            graphics_id="OBJ_EVENT_GFX_FAT_MAN",
            script="HgssCherrygrove_Islander",
        )
    )
    for w, (x, y) in zip(
        expected["warp_events"], [(52, 7), (43, 7), (44, 28), (35, 28), (53, 28)]
    ):
        w.update(x=x, y=y)
    for x, y, d in [
        (35, 15, "SOUTHWEST_HOUSE"),
        (46, 17, "GUIDE_GENT_HOUSE"),
        (55, 21, "SOUTHEAST_HOUSE"),
    ]:
        expected["warp_events"].append(
            dict(
                x=x,
                y=y,
                elevation=0,
                dest_map="MAP_CHERRYGROVE_CITY_" + d,
                dest_warp_id="0",
            )
        )
    original = {s["script"]: s for s in expected["bg_events"]}
    coords = [
        ("Johto_CherrygroveCity_Sign", 42, 12),
        ("Johto_AtlasBoard", 50, 8),
        ("Johto_CherrygroveCity_PokemonCenter_1F_Plaque", 51, 8),
        ("Johto_CherrygroveCity_Mart_Plaque", 42, 8),
        ("Johto_CherrygroveCity_Gym_Plaque", 43, 29),
        ("Johto_CherrygroveCity_Residence_Plaque", 34, 29),
        ("Johto_CherrygroveCity_Workshop_Plaque", 52, 29),
    ]
    assert {s[0] for s in coords} == set(original)
    expected["bg_events"] = [dict(original[key], x=x, y=y) for key, x, y in coords]
    expected["bg_events"].append(
        dict(expected["bg_events"][0], x=44, y=17, script="HgssCherrygrove_GuideSign")
    )


def service_header(expected, center):
    events = expected["object_events"]
    w = expected["warp_events"]
    if center:
        expected["layout"] = "LAYOUT_HGSS_ECRUTEAKCITY_POKEMONCENTER_1F"
        events[0].update(x=8, y=11)
        events[1].update(x=4, y=18)
        for x, y, gfx, label in [
            (2, 2, "LINK_RECEPTIONIST", "Hgss_CommunicationDesk"),
            (6, 2, "LINK_RECEPTIONIST", "Hgss_CommunicationDesk"),
            (11, 2, "LINK_RECEPTIONIST", "Hgss_CommunicationDesk"),
            (6, 13, "FAT_MAN", "HgssCherrygrove_Waiting"),
            (11, 16, "GENTLEMAN", "HgssCherrygrove_Gent"),
            (2, 16, "WOMAN_1", "HgssCherrygrove_Woman"),
        ]:
            events.append(
                dict(
                    events[1],
                    x=x,
                    y=y,
                    graphics_id="OBJ_EVENT_GFX_" + gfx,
                    script=label,
                )
            )
        events.append(
            dict(
                events[1],
                x=12,
                y=5,
                graphics_id="OBJ_EVENT_GFX_MAN_1",
                script="LedgerRail_Clerk",
            )
        )
        w[0].update(x=8, y=19)
        w[1].update(x=9, y=19)
        w.append(
            dict(
                x=14,
                y=17,
                elevation=0,
                dest_map="MAP_CHERRYGROVE_CITY_POKEMON_CENTER_B1F",
                dest_warp_id="0",
            )
        )
        expected["bg_events"] = [
            dict(
                type="sign",
                x=7,
                y=2,
                elevation=0,
                player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",
                script="Hgss_CommunicationDesk",
            )
        ]
    else:
        expected["layout"] = "LAYOUT_HGSS_ECRUTEAKCITY_MART"
        events[0].update(x=2, y=6)
        events[1].update(x=7, y=4)
        clerk = dict(events[0], x=2, y=4)
        clerk.pop("local_id")
        events.extend(
            [
                clerk,
                dict(
                    events[1],
                    x=6,
                    y=9,
                    graphics_id="OBJ_EVENT_GFX_LITTLE_BOY",
                    script="HgssCherrygrove_Shopper",
                ),
            ]
        )
        w[0].update(x=4, y=11)
        w[1].update(x=5, y=11)


def validate(name, digest):
    path = f"data/maps/{name}/map.json"
    source = subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT)
    assert hashlib.sha256(source).hexdigest() == digest, (name, "pre-HGSS header")
    expected = json.loads(source)
    actual = json.loads((ROOT / path).read_text())
    if name == "CherrygroveCity":
        city_header(expected)
    elif name in ("CherrygroveCity_PokemonCenter_1F", "CherrygroveCity_Mart"):
        service_header(expected, name.endswith("_1F"))
    elif name == "JohtoRoute30":
        expected["layout"] = "LAYOUT_HGSS_ROUTE30"
        for c in expected["connections"]:
            c["offset"] = {"up": -32, "down": -32}[c["direction"]]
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
