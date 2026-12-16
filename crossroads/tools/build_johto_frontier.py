"""Original western training promenade and visitor gallery off Route 40."""

import json
from pathlib import Path

from build_johto_coast import Plane, ROUTE40, SEA, EDGE, SAND, GRASS, ROAD, TREE
from johto_original_maps import actor, new_header, portal, register_layout


ROOT = Path(__file__).resolve().parents[2]
PROMENADE = "FrontierPromenade"
GALLERY = "FrontierVisitorGallery"
OWNED = (PROMENADE, GALLERY)
NEW = ((PROMENADE, ROUTE40), (GALLERY, PROMENADE))
PIER_COLUMNS = (18, 19, 20)
PLANK = 0x3336
SIGN = 0x0403


def note(scene, header, point, label, message, say, tile):
    x, y = point
    scene.cell(x, y, tile)
    header["bg_events"].append(dict(type="sign",x=x,y=y,elevation=0,
        player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",script=label))
    if message is not None:
        say(label,message,"SIGN")


def exterior(scene):
    for x,y,w,h in ((6,3,21,4),(4,7,25,8),(5,15,21,5),(13,20,12,3)):
        scene.box(x,y,w,h,SAND)
    for x,y,w,h in ((8,4,16,6),(7,10,20,5),(11,15,13,4)):
        scene.box(x,y,w,h,GRASS)
    scene.box(18,10,3,14,PLANK)
    scene.box(8,10,16,3,ROAD)
    scene.box(12,11,2,7,ROAD)
    scene.box(7,15,8,4,ROAD)
    # A marked open practice square with benches to the west. The enclosed
    # eastern headland takes the standing placards and viewpoint.
    scene.box(8,15,5,3,0x3121)
    scene.box(23,12,4,4,SAND)
    scene.box(25,11,5,2,PLANK)
    scene.stamp(7,14,((TREE,0x04C7),))
    scene.stamp(9,5,((TREE,0x04C7),(TREE,0x04C7)))
    scene.stamp(22,5,((TREE,0x04C7),(TREE,0x04C7)))
    for x,y in ((8,8),(12,8),(13,6),(22,8),(12,13),(27,14),(22,17)):
        scene.cell(x,y,0x3004)
    scene.stamp(4,4,((0x0471,0x0471,0x0471,0x0475),
                     (0x047C,0x047C,0x047C,0x0476)))
    scene.stamp(25,5,((0x0471,0x0471,0x0471),(0x0479,0x047C,0x0476)))
    # Reuse the project's original paneled facade on a new building plan.
    arch=json.loads((ROOT/"crossroads/art/western/architecture.json").read_text())["theater"]
    for y in range(arch["height"]):
        for x,original in enumerate((0,1,1,2,3)):
            t=arch["start"]+y*arch["width"]+original
            door=(original,y)==(arch["door_x"],arch["door_y"])
            scene.cell(14+x,7+y,t|(0 if door else 0x400))


def interior(scene, room, say):
    scene.box(1,1,16,2,0x0605)
    scene.box(1,3,16,10,0x3220)
    # Four visible exhibit bases and distinct display aisles. The native
    # reference atlas and staffed front desk are available for visitors.
    for x,y in ((3,5),(9,5),(3,9),(9,9)):
        scene.box(x-1,y-1,4,3,0x3221)
        scene.stamp(x,y,((0x0674,0x0675),))
    scene.box(13,6,3,1,0x060C)
    scene.box(14,3,2,1,0x0674)
    scene.stamp(1,10,((0x0622,0x0604,0x0604),))
    scene.stamp(14,10,((0x0604,0x0604,0x0622),))
    scene.cell(9,13,0x0208)
    room["object_events"]=[actor(14,5,"WOMAN_3","FrontierVisitorDesk"),
                           actor(6,10,"EXPERT_M","FrontierVisitorNotes")]
    say("FrontierVisitorDesk","Welcome. The cases pair training notes with shore charts. The open practice square is just outside.")
    say("FrontierVisitorNotes","A good training note says where you stood, what you tried, and how you got home.")
    displays=(
        ((3,5),"FrontierShoreChart","CHANNEL MARKERS. Keep the darker reef on your left when heading to the outer shelves."),
        ((9,5),"FrontierTrainingCard","PRACTICE RECORD. Sketch the facing, ground surface and distance before repeating a drill."),
        ((3,9),"Johto_AtlasBoard",None),
        ((9,9),"FrontierRescueCase","RECOVERY KIT. Spare ropes, a lantern, and empty jars for wet samples."),
    )
    for point,label,message in displays:
        x,y=point
        note(scene,room,point,label,message,say,scene.get(x,y))


def install(maps,sizes,tiles,layouts,by_layout,write,say):
    if ROUTE40 not in maps or not all(n in maps for n in OWNED):
        return {}
    # Route 40's coast module runs first and owns the existing layout. This
    # small northern spur never touches Olivine's eastern camera margin.
    assert sizes[ROUTE40]==(32,48)
    route=maps[ROUTE40]
    route["connections"].append(dict(map=maps[PROMENADE]["id"],offset=0,direction="up"))
    for y in range(12):
        for x in PIER_COLUMNS:
            tiles[ROUTE40][y*32+x]=SAND if y>=7 else PLANK
    route["bg_events"].append(dict(type="sign",x=17,y=10,elevation=0,
        player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",script="FrontierRouteSign"))
    tiles[ROUTE40][10*32+17]=SIGN
    say("FrontierRouteSign","FRONTIER PROMENADE. Follow the timber approach north to the visitor gallery.","SIGN")

    grounds=new_header(PROMENADE,route["region_map_section"],"MUS_ROUTE119",outdoor=True)
    hall=maps[GALLERY]
    grounds["connections"]=[dict(map=route["id"],offset=0,direction="down")]
    grounds["warp_events"]=[portal(17,9,hall["id"],0)]
    hall["warp_events"]=[portal(9,13,grounds["id"],0)]
    grounds["object_events"]=[actor(11,13,"MAN_1","FrontierPracticeGuide")]
    say("FrontierPracticeGuide","The square is for footwork. Follow the marked corners before you try a tighter turn.")
    s=Plane((32,24),SEA)
    exterior(s)
    note(s,grounds,(16,10),"FrontierGallerySign","FRONTIER VISITOR GALLERY. Open exhibits and local charts.",say,SIGN)
    note(s,grounds,(24,13),"FrontierLookoutSign","EAST LOOKOUT. OLIVINE lies beyond the headland.",say,SIGN)
    note(s,grounds,(7,16),"FrontierPracticeSign","PRACTICE SQUARE. Keep the marked path clear for other visitors.",say,SIGN)
    r=Plane((18,14),0x0601)
    interior(r,hall,say)
    maps[PROMENADE]=grounds
    for name, scene, primary, secondary, bound in (
        (PROMENADE,s,"gTileset_General","gTileset_WesternCity",EDGE),
        (GALLERY,r,"gTileset_Building","gTileset_WesternInteriors",0x0601),
    ):
        register_layout(maps[name],layouts,by_layout,scene.width,scene.height,primary,secondary,write,bound)
        sizes[name]=(scene.width,scene.height)
        tiles[name]=scene.cells
    return {name:f"{name}_MapScripts::\n    .byte 0\n" for name in OWNED}
