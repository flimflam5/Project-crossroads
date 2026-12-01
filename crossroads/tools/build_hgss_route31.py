"""Project HGSS Route 31's two terrain cells into the shared GBA outdoor tileset."""
from pathlib import Path
from functools import lru_cache
import json

from build_hgss_route31_assets import DONOR, project_cell, shorts

ROOT = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT = 64, 32
GATE = "MAP_VIOLET_CITY_EAST_GATE"
CAVE = "MAP_DARK_CAVE_1_F"
ROUTE30_OFFSET = 32


@lru_cache(None)
def permissions():
    source = json.loads((ROOT/"crossroads/hgss/canonical_events/johto-outdoor-geometry.json").read_text())["areas"]["MAP_ROUTE_31"]
    assert source["dimensions"] == [WIDTH, HEIGHT]
    cells = {c["x"]: c["permissions"] for c in source["cells"]}
    return [cells[x//32][y*32+x%32] for y in range(HEIGHT) for x in range(WIDTH)]


def permission(x,y):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        return permissions()[y*WIDTH+x]
    return 0x8006


def tree(x,y):
    # Use a complete tree on a 2x2 DS forest footprint. A small shrub
    # represents isolated blocked cells on the contour, keeping trunks solid.
    xx, yy = x//2*2, y//2*2
    if all(permission(xx+i,yy+j)==0x8006 for i in range(2) for j in range(2)):
        return ((26,27),(18,19))[y%2][x%2]
    return 5


def shoreline(x,y):
    north, south = permission(x,y-1)!=16, permission(x,y+1)!=16
    west, east = permission(x-1,y)!=16, permission(x+1,y)!=16
    if north:return 421 if west else 423 if east else 422
    if south:return 616 if west else 617 if east else 465
    return 416 if west else 418 if east else 417


def path(x,y):
    # Permission 0 follows the two dirt trails. Edge the grass transitions
    # using the source tiles and keep the horizontal gate threshold continuous.
    west,east = permission(x-1,y)!=0,permission(x+1,y)!=0
    north,south = permission(x,y-1)!=0,permission(x,y+1)!=0
    if north:return 211 if west else 213 if east else 212
    if south:return 625 if west else 229 if east else 228
    return 219 if west else 221 if east else 220


def terrain():
    donor=shorts(DONOR/"Route31_hns.bin")
    def sample(x,y):
        return donor[max(0,min(22,y))*60+max(0,min(59,x))] & 1023
    result=[]
    for y in range(HEIGHT):
        for x in range(WIDTH):
            p=permission(x,y)
            bits=0x400 if p & 0x8000 else 0x1000 if p==16 else 0x3000
            if p==0x8006:tile=tree(x,y)
            elif p==16:tile=shoreline(x,y)
            elif p==0:tile=path(x,y)
            elif p==2:tile=13
            elif p==0x803b:tile=135
            elif p==0x8038:tile=134
            elif p==0x803e:tile=142
            elif p==0x8000:
                if x>=44 and y<14:
                    # The donor cave face sits at (48,9); HGSS places it at
                    # (53,13). Retain the stepped cliff face and layered rock.
                    ref=sample(x-5,y-4)
                    tile=ref if ref in (104,105,107,108,112,113,115,120,121,123,124,169,179,180,181) else 113
                elif x in (32,33,34,35) and (x>=34 or y>=26):
                    tile=112 if x%2==0 else 115
                else:tile=tree(x,y)
            else:tile=(0,1,8,9)[(x%2)+(y%2)*2]
            if x<=6 and 10<=y<=16:
                # Gatehouse in a side-on projection with the two HGSS leaves.
                # Its roof/walls stay on the blocked west side of the doors.
                if x<=5:
                    row=(7,7,8,9,10,10,11)[y-10]
                    tile=sample(3 if x==5 else x%3,row)
                    bits=0x400
                elif y in (13,14):
                    tile=316;bits=0x3000
            if (x,y)==(53,13):tile=169
            if (x,y) in ((10,12),(51,14)):tile=2;bits=0x400
            # HGSS spans the north/south cliff on two east/west lanes. The
            # donor's diagonal forced-motion stairs would move Joe off-line.
            if x in (34,35) and y in (16,17):tile=137
            # The black Apricorn and Cut trees are now real objects; keep
            # ordinary traversable ground under them for their field actions.
            if (x,y) in ((26,15),(40,21),(21,12)):tile=1;bits=0x3000
            if (x,y)==(30,8):tile=800
            if (x,y)==(30,9):tile=808
            if (x,y) in ((19,11),(12,11),(46,15),(50,16),(55,18)):tile=4
            result.append(bits | project_cell(tile))
    return result


def patch_map(m):
    m['connections']=[dict(map="MAP_JOHTO_ROUTE30",direction="down",offset=ROUTE30_OFFSET)]
    m['warp_events']=[
        dict(x=53,y=13,elevation=0,dest_map=CAVE,dest_warp_id="1"),
        dict(x=6,y=14,elevation=0,dest_map=GATE,dest_warp_id="1"),
        dict(x=6,y=13,elevation=0,dest_map=GATE,dest_warp_id="1"),
    ]
    m['coord_events']=[dict(type="trigger",x=6,y=y,elevation=0,var="VAR_TEMP_0",var_value="0",script="HgssViolet_EastRouteEnter") for y in (14,13)]
    for sign,point in zip(m["bg_events"],((10,12),(51,14)),strict=True):
        sign.update(x=point[0],y=point[1])
    resident=m['object_events'][0]
    m['object_events']=[resident]
    for x,y,gfx,label in [
        (52,17,'MAN_1','CaveWalker'),(28,15,'FAT_MAN','PondWalker'),
        (16,12,'YOUNGSTER','GateWalker'),(26,15,'ROUTE33_APRICORN_BLACK','BlackApricorn'),
    ]:
        m['object_events'].append(dict(resident,x=x,y=y,graphics_id='OBJ_EVENT_GFX_'+gfx,
                                       script='HgssRoute31_'+label))
    for x,y,flag in ((40,21,'FLAG_TEMP_10'),(21,12,'FLAG_TEMP_11')):
        m['object_events'].append(dict(resident,x=x,y=y,graphics_id='OBJ_EVENT_GFX_CUTTABLE_TREE',
                                       script='EventScript_CutTree',flag=flag))
    return m


def dialogue():
    text = 'JohtoRoute31_MapScripts::\n    .byte 0\n'
    lines = {
        'CaveWalker':'DARK CAVE lies just up this trail.',
        'PondWalker':'I stop by this pond on my way\\nto VIOLET CITY.',
        'GateWalker':'The gate to VIOLET CITY is west\\nof here.',
        'BlackApricorn':'Black Apricorns grow here.',
    }
    for suffix,line in lines.items():
        label = 'HgssRoute31_'+suffix
        text += f'\n{label}::\n    msgbox {label}_Text, MSGBOX_NPC\n    end\n{label}_Text:\n    .string "{line}$"\n'
    return text


def patch_layout(layout):
    layout.update(width=WIDTH,height=HEIGHT,secondary_tileset="gTileset_HnsRoutes30And31")
