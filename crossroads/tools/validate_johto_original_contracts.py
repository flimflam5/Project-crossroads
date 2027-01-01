"""Independent old-ID, story-state and threshold checks for original map work."""
import json

from johto_original_maps import ROOT, baseline_file, baseline_header

# This order is independent of the room generators. Existing save-visible
# indices are contractual, even when a generator is refactored or reordered.
ORIGINAL_ROOMS = (
    "GoldenrodCity_PokemonCenter_B1F",
    "GoldenrodRailStation",
    "GoldenrodBicycleShop",
    "GoldenrodFlowerShop",
    "GoldenrodNameRater",
    "GoldenrodFriendshipHouse",
    "GoldenrodBillsHouse",
    "GoldenrodGameCorner",
    "GoldenrodRecordsOffice",
    "GoldenrodDepartmentStore_2F",
    "GoldenrodDepartmentStore_3F",
    "GoldenrodDepartmentStore_4F",
    "GoldenrodDepartmentStore_5F",
    "GoldenrodDepartmentStore_6F",
    "GoldenrodDepartmentStore_B1F",
    "GoldenrodRadioStudio",
    "GoldenrodRadioArchives",
    "GoldenrodRadioObservation",
    "GoldenrodRailPlatform",
    "GoldenrodPassageDepot",
    "JohtoRoute34_DayCare",
    "IlexForest_NorthGate",
    "JohtoParkPavilion",
    "LakeOfRage_RangerHut",
    "MahoganyTown_SupplyOffice",
    "SafariFieldStation",
    "CliffObservatory_1F",
    "CliffObservatory_2F",
    "SafariGateClinic",
    "SafariGateMart",
    "LedgerSilverRidge",
    "LedgerSilverCave_1F",
    "LedgerSilverCave_2F",
    "FrontierPromenade",
    "FrontierVisitorGallery",
)

# The 240-map release freezes both older groups. The third group has
# independent save ordinals in the exact order listed here.
DISTRICT_ROOMS = (
    "GoldenrodGlobalTerminal", "GoldenrodExchangeGallery", "GoldenrodRelayRoom",
    "GoldenrodRadioControl", "GoldenrodAntennaDeck", "GoldenrodSortingTunnel",
    "GoldenrodFreightWarehouse", "JohtoRoute35_CityGate", "JohtoRoute35_ParkGate",
    "JohtoAthleticGrounds", "JohtoAthleticDome", "JohtoAthleticGallery", "JohtoAthleticTrack",
    "MahoganyHideout_B1F", "MahoganyHideout_B2F", "MahoganyHideout_B3F",
    "JohtoRoute43_MahoganyGate", "JohtoRoute43_RidgeGate", "LakeOfRage_FishingHouse",
    "MahoganyGymBalanceRoom", "MahoganyGymIceCourt", "BlackthornMoveHouse",
    "BlackthornGymLoft", "DragonsDenShrine", "LedgerSilverSummit",
    "CianwoodCity_CameraHouse", "CianwoodCity_HarborHouse", "LedgerEmbeddedTower_1F",
    "LedgerEmbeddedTower_2F", "LedgerEmbeddedTower_3F", "CliffCave_3F",
    "FrontierPierGate", "FrontierCourtGardens", "FrontierBattleFactory",
    "FrontierBattleHall", "FrontierBattleArcade", "FrontierBattleCastle",
    "FrontierBattleTower", "FrontierTowerCourt",
    "SafariPlains", "SafariMeadow", "SafariSavannah", "SafariPeak", "SafariRockyBeach",
    "SafariForest", "SafariWetland", "SafariMarshland", "SafariDesert",
    "SafariWasteland", "SafariMountain", "SafariSwamp", "IlexForest_EastGate",
    "MahoganyHideout_Vault",
)

# Outdoor Alph chambers are HGSS rooms appended after the original district
# catalogue. They keep independent save ordinals and are not original-map modules.
ALPH_OUTDOOR_ROOMS = (
    "RuinsOfAlph_NortheastChamber", "RuinsOfAlph_SoutheastChamber",
    "RuinsOfAlph_NortheastSecondRoom", "RuinsOfAlph_SoutheastSecondRoom",
    "RuinsOfAlph_NortheastHiddenRoom", "RuinsOfAlph_SoutheastHiddenRoom",
)

SAFARI_HEAL = dict(id="HEAL_LOCATION_LEDGER_SAFARI", map="MAP_SAFARI_ZONE_GATE",
                   x=6, y=12, respawn_map="MAP_SAFARI_GATE_CLINIC",
                   respawn_npc="LOCALID_LEDGER_SAFARI_NURSE")

def read(path):
    return json.loads((ROOT/path).read_text())


def installed_original_rooms():
    tail = read("data/maps/map_groups.json")["gMapGroup_CrossroadsJohtoExpansion"]
    return [n for n in ORIGINAL_ROOMS if n in tail]


def appended_heals():
    return [SAFARI_HEAL] if "SafariGateClinic" in installed_original_rooms() else []


def original_owned():
    from johto_original_maps import available
    modules = available()
    rooms = {n for module in modules for n,_ in module.NEW}
    registered = set(installed_original_rooms()) | set(DISTRICT_ROOMS)
    if not registered:
        return set()
    assert rooms == registered, ("Original room catalogue",rooms-registered,registered-rooms)
    return {name for module in modules for name in module.OWNED}


def validate():
    owners = original_owned()
    if not owners:
        return set()
    groups = read("data/maps/map_groups.json")
    previous_groups = json.loads(baseline_file("data/maps/map_groups.json"))
    district = "gMapGroup_CrossroadsJohtoDistricts"
    assert groups["group_order"] == previous_groups["group_order"] + [district]
    assert groups[district] == list(DISTRICT_ROOMS) + list(ALPH_OUTDOOR_ROOMS)
    for group in previous_groups["group_order"]:
        previous = previous_groups[group]
        assert groups[group][:len(previous)]==previous,("Original map IDs shifted",group)
    johto_group = "gMapGroup_CrossroadsJohtoExpansion"
    assert groups[johto_group][len(previous_groups[johto_group]):]==installed_original_rooms()
    current_layouts = read("data/layouts/layouts.json")["layouts"]
    former_layouts = json.loads(baseline_file("data/layouts/layouts.json"))["layouts"]
    assert [l["id"] for l in current_layouts[:len(former_layouts)]] == [l["id"] for l in former_layouts]
    lookup = {l["id"]:l for l in current_layouts}
    base_lookup = {l["id"]:l for l in former_layouts}
    all_johto = groups["gMapGroup_CrossroadsOlivine"]+groups[johto_group]+groups[district]
    maps = {n:read(f"data/maps/{n}/map.json") for n in all_johto}
    by_id = {m["id"]:m for m in maps.values()}
    editable = {"layout","warp_events","object_events","bg_events","connections"}
    gate_replaces = {"IlexForest":"MAP_JOHTO_ROUTE34","JohtoRoute34":"MAP_ILEX_FOREST"}
    for name in sorted(owners):
        m=maps[name]
        active=lookup[m["layout"]]
        assert (active["width"]+14)*(active["height"]+14)<=10240, name
        assert len((ROOT/active["blockdata_filepath"]).read_bytes())==2*active["width"]*active["height"]
        for e in m["warp_events"]:
            target=by_id[e["dest_map"]]
            assert target["warp_events"][int(e["dest_warp_id"])]["dest_map"]==m["id"],(name,e)
        if name not in ORIGINAL_ROOMS and name not in DISTRICT_ROOMS:
            earlier=baseline_header(name)
            assert {k:v for k,v in m.items() if k not in editable}=={
                   k:v for k,v in earlier.items() if k not in editable}, (name,"Original gameplay changed")
            old_exits=earlier["warp_events"]
            if name in ("TohjoFalls_1F","TohjoFalls_2F"):
                assert m["warp_events"]==old_exits,(name,"Accepted portal changed")
                for kind in ("object_events","bg_events"):
                    without_position=lambda e:{k:v for k,v in e.items() if k not in ("x","y")}
                    assert [without_position(e) for e in m[kind]]==[
                           without_position(e) for e in earlier[kind]], (name,kind,"Accepted actor or sign changed")
            assert len(m["warp_events"])>=len(old_exits),(name,"Removed historical portal")
            for i,(a,b) in enumerate(zip(old_exits,m["warp_events"])):
                assert (a["dest_map"],a["dest_warp_id"],a["elevation"])==(
                       b["dest_map"],b["dest_warp_id"],b["elevation"]), (name,i)
            expected_edges=earlier["connections"]
            if name in gate_replaces:
                expected_edges=[e for e in expected_edges if e["map"]!=gate_replaces[name]]
                assert any(e["dest_map"]=="MAP_ILEX_FOREST_NORTH_GATE" for e in m["warp_events"])
            if name=="JohtoRoute45" and "LedgerSilverRidge" in maps:
                expected_edges=expected_edges+[dict(direction="right",map="MAP_LEDGER_SILVER_RIDGE",offset=25)]
            if name=="JohtoRoute40" and "FrontierPromenade" in maps:
                expected_edges=expected_edges+[dict(direction="up",map="MAP_FRONTIER_PROMENADE",offset=0)]
            if name=="SafariWetlands" and "SafariPlains" in maps:
                expected_edges=(expected_edges or [])+[dict(direction="up",map="MAP_SAFARI_PLAINS",offset=4)]
            assert m["connections"]==expected_edges,(name,"Changed unrelated border")
            legacy=base_lookup[earlier["layout"]]
            if legacy["id"]!=active["id"]:
                # Reusing a shared service layout on another map or retaining
                # it for an old save is safe only if its original bytes survive.
                assert lookup[legacy["id"]]==legacy,(name,"Legacy layout changed")
                path=legacy["blockdata_filepath"]
                assert (ROOT/path).read_bytes()==baseline_file(path),(name,"Legacy terrain changed")
            for actor in m["object_events"]:
                assert actor["trainer_type"]=="TRAINER_TYPE_NONE", (name,"Unapproved trainer")
    if "IlexForest" in owners:
        from validate_johto_forest import validate as validate_forest
        assert validate_forest()<=owners
    if "CianwoodCity" in owners:
        from validate_black_ledger_coast import validate as validate_coast
        validate_coast()
    if "MahoganyTown" in owners:
        from validate_original_mahogany import validate as validate_mahogany
        assert validate_mahogany()<=owners
    if "BlackthornCity" in owners:
        from validate_johto_mountains import main as validate_mountains
        validate_mountains()
    if "SafariWetlands" in owners:
        from validate_safari_coast import validate as validate_safari
        validate_safari(ROOT)
    if "FrontierPromenade" in owners:
        from validate_black_ledger_frontier import validate as validate_frontier
        assert validate_frontier()<=owners
    print(f"Original map edit contracts verified {len(owners)} maps and {len(installed_original_rooms()) + len(DISTRICT_ROOMS) + len(ALPH_OUTDOOR_ROOMS)} appended map IDs.")
    return owners


if __name__=="__main__":
    validate()
