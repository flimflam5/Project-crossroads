"""Black Ledger's Mahogany stores, highland gatehouses and ice courts.

These additions retain existing coordinates, seam connections, map slots and
warp ordinals. Both gatehouses provide optional ways through the highlands.
"""
from build_eight_gym_integration import patch_events
from build_johto_mahogany import GROUND, GRASS, LAKE, RIDGE, TOWN, TRAIL, YARD, Plan, lake_continue_mask, sign
from build_johto_mountains import barrier, floor
from johto_original_maps import actor, register_layout, stair_pair
from ledger_goldenrod_art import Tiles, interior_set

HIDEOUT = tuple(f"MahoganyHideout_B{i}F" for i in (1, 2, 3)) + ("MahoganyHideout_Vault",)
GATE = "JohtoRoute43_MahoganyGate"
BRIDGE = "JohtoRoute43_RidgeGate"
FISH = "LakeOfRage_FishingHouse"
GYM = "MahoganyTown_Gym"
BALANCE = "MahoganyGymBalanceRoom"
ICE = "MahoganyGymIceCourt"
NEW = (*((n, YARD) for n in HIDEOUT), (GATE, RIDGE), (BRIDGE, RIDGE),
       (FISH, LAKE), (BALANCE, GYM), (ICE, GYM))
OWNED = tuple(n for n, _ in NEW)
GATEHOUSE = ((0x07DF, 0x07E0, 0x07E0, 0x07E1),
             (0x07E2, 0x07E3, 0x07E3, 0x07E4),
             (0x07E5, 0x33E6, 0x33E6, 0x07E7))
SHELF = ((0x0779,0x077A), (0x0781,0x0782), (0x3389,0x338A))
TABLE = ((0x376A,0x376B), (0x3772,0x3773))
CABINET = ((0x0766,0x0767), (0x076E,0x076F), (0x3376,0x3377))


def doormat(name):
    hut = name == FISH
    w, h = (13, 11) if hut else (14, 12)
    p = Plan(w, h, [0x3220] * (w*h))
    p.fill(0,0,w,1,0x0605)
    p.fill(0,1,w,1,0x060D)
    p.fill(0,2,1,h-2,0x0601)
    p.fill(w-1,2,1,h-2,0x0601)
    p.fill(0,h-1,w,1,0x0601)
    p.stamp(1,0,SHELF)
    if hut:
        p.put(6,10,0x3209)
        p.stamp(6,0,((0x0738,0x0738), (0x0756,0x0757), (0x335E,0x335F)))
        p.stamp(2,7,CABINET)
        p.stamp(8,5,TABLE)
        p.put(10,2,0x0680)
        p.put(7,5,0x062B)
        p.put(10,5,0x062C)
        p.put(11,9,0x062A)
    else:
        p.stamp(6,11,((0x3208,0x3209),))
        # Same step graphics as 0x33FC. A door (0x60) makes Joe enter
        # facing south and take a pace clear of the north stairs.
        p.stamp(6,2,((0x320B,0x320B),))
        p.stamp(11,0,SHELF)
        p.put(8,2,0x0680)
        p.stamp(2 if name == GATE else 9,5,TABLE)
        if name == GATE:
            p.stamp(9,7,TABLE)
            p.put(8,7,0x062B)
            p.put(11,7,0x062C)
            p.put(2,9,0x062A)
        else:
            p.stamp(2,7,CABINET)
            p.put(11,9,0x062A)
    return p


def basement(index, art):
    # Different purposes and circulation on each level. All three share the
    # office set's physical stairs, solid furnishings and aisle colours.
    def cell(kind):
        return art[index,kind]

    p = Plan(26,19,[cell("void")] * (26*19))
    p.fill(1,1,24,17,cell("floor"))
    for y in (1,17):
        p.fill(1,y,24,1,cell("wall"))
    for x in (1,24):
        p.fill(x,1,1,17,cell("side"))

    def group(kind, *rects):
        for rect in rects:
            p.fill(*rect,cell(kind))

    if index == 0:
        # Receiving gallery winding between storerooms, then supply lift.
        p.path(2, ((3,3),(3,9),(13,9),(13,13),(21,13)),cell("carpet"))
        group("side",(8,2,1,6),(8,12,1,5),(16,2,1,10))
        group("wall",(9,7,4,1),(17,11,3,1),(22,11,2,1))
        group("rack",(10,2,5,1),(10,4,3,1),(18,4,4,1),(18,6,4,1),(3,12,3,1))
        group("bin",(2,15,2,2),(10,14,2,2),(18,15,2,1),(22,2,2,1))
        group("table",(5,5,2,2),(19,8,2,1))
        group("machine",(5,3,1,1),(14,7,1,1),(22,8,1,1))
        group("stairs",(3,3,1,1),(22,14,1,1))
    elif index == 1:
        # Central bank of transmitters, two work bays and a break room.
        p.path(2,((21,13),(21,4),(3,4),(3,13),(13,13)),cell("carpet"))
        group("wall",(7,6,5,1),(15,6,4,1),(7,12,5,1),(15,12,4,1))
        group("side",(7,7,1,5),(18,7,1,5))
        group("machine",(9,8,3,1),(14,8,3,1),(9,10,3,1),(14,10,3,1),(19,2,1,1))
        group("rack",(6,2,5,1),(14,2,3,1),(2,8,1,3))
        group("bench",(7,15,3,1),(17,15,3,1))
        group("table",(12,15,2,1),(20,8,1,2))
        group("stairs",(22,14,1,1),(3,14,1,1),(22,3,1,1))
    else:
        # The archive stacks and a separate cable inspection workshop.
        p.path(2,((3,13),(3,3),(11,3),(11,13),(21,13),(21,3)),cell("carpet"))
        group("side",(13,2,1,6),(13,10,1,7))
        group("wall",(14,7,4,1),(20,7,4,1))
        for y in (5,8,11,14):
            group("rack",(6,y,4,1))
        group("table",(15,4,3,1),(16,10,2,2),(19,15,2,1))
        group("machine",(14,2,3,1),(15,7,1,1),(20,10,1,2),(16,15,1,1))
        group("bench",(15,5,2,1),(18,11,1,1))
        group("bin",(2,16,3,1),(22,15,2,2))
        group("stairs",(3,14,1,1),(22,3,1,1),(11,16,1,1))
    return p


def vault(art):
    def cell(kind):
        return art[2, kind]

    p = Plan(13, 11, [cell("void")] * (13 * 11))
    p.fill(1, 1, 11, 9, cell("floor"))
    p.fill(1, 1, 11, 1, cell("wall"))
    p.fill(1, 9, 11, 1, cell("wall"))
    p.fill(1, 1, 1, 9, cell("side"))
    p.fill(11, 1, 1, 9, cell("side"))
    p.fill(3, 3, 3, 1, cell("rack"))
    p.fill(8, 3, 2, 1, cell("machine"))
    p.fill(4, 6, 2, 1, cell("table"))
    p.put(6, 9, cell("stairs"))
    return p


def court(name):
    # The perimeter stays on dry gravel. Short slides in the practice room
    # lead to a long course with three optional turns on the inner rink.
    p = Plan(20,16,[barrier("depth")] * (20*16))
    p.fill(1,1,18,14,barrier("ice_wall"))
    p.fill(2,2,16,12,floor("gravel"))
    p.fill(3,3,14,10,floor("frost"))
    p.put(3,3,floor("ladder"))
    p.put(5,2,barrier("plaque"))
    if name == BALANCE:
        for left, row, length in ((5,5,6),(8,8,7),(5,11,6)):
            p.fill(left,row,length,2,floor("ice"))
        for x,y in ((12,5),(6,8),(12,11)):
            p.put(x,y,barrier("boulder"))
        p.put(16,12,floor("ladder"))
        p.fill(13,2,3,1,barrier("bench"))
    else:
        p.fill(5,4,10,8,floor("ice"))
        for x,y in ((8,5),(11,9),(7,10),(12,6)):
            p.put(x,y,barrier("boulder"))
        for x,y in ((8,9),(11,5),(12,10),(7,6)):
            p.put(x,y,floor("gravel"))
        p.fill(11,2,3,1,barrier("bench"))
        p.put(16,11,barrier("plaque"))
    return p


def install(maps,sizes,tiles,layouts,by_layout,write,say):
    def note(name,x,y,tag,text):
        label = "BlUnder_" + tag
        maps[name]["bg_events"].append(sign(x,y,label))
        say(label,text,"SIGN")

    def person(name,x,y,gfx,tag,text):
        label = "BlUnder_" + tag
        maps[name]["object_events"].append(actor(x,y,gfx,label))
        say(label,text)

    def link(a,xy,b,uv):
        stair_pair(maps[a],xy,maps[b],uv)

    art = interior_set(Tiles())
    for name in OWNED:
        if name in HIDEOUT:
            if name == "MahoganyHideout_Vault":
                p = vault(art)
                primary,secondary,border = "LedgerGoldenrodInterior","GenericBuilding",art[2,"void"]
            else:
                i = HIDEOUT.index(name)
                p = basement(i,art)
                primary,secondary,border = "LedgerGoldenrodInterior","GenericBuilding",art[i,"void"]
            maps[name]["music"] = "MUS_AQUA_MAGMA_HIDEOUT"
        elif name in (BALANCE,ICE):
            p = court(name)
            primary,secondary,border = "General","LedgerMountain",barrier("depth")
            maps[name]["music"] = "MUS_GYM"
        else:
            p = doormat(name)
            primary,secondary,border = "Building","WesternInteriors",0x0601
        register_layout(maps[name],layouts,by_layout,p.w,p.h,"gTileset_"+primary,
                        "gTileset_"+secondary,write,border)
        sizes[name],tiles[name] = (p.w,p.h),p.data

    town,ridge,lake,shop = [Plan(*sizes[n],tiles[n]) for n in (TOWN,RIDGE,LAKE,YARD)]
    town.fill(26,11,8,2,TRAIL)
    # Remove an entire pine before placing the lower landing, including roots.
    ridge.fill(21,30,2,3,GRASS)
    ridge.fill(15,31,8,2,TRAIL)
    ridge.fill(16,25,7,2,GROUND)
    for name,plan,x,y,room,row,tag,text in (
            (TOWN,town,28,8,GATE,11,"TownPost","North gate. Covered steps to Route 43."),
            (RIDGE,ridge,18,28,GATE,2,"SouthPost","Mahogany gate. Lower hall to town."),
            (RIDGE,ridge,19,22,BRIDGE,11,"RidgePost","High trail shelter. Steps to the upper ridge."),
            (RIDGE,ridge,19,9,BRIDGE,2,"NorthPost","High trail shelter. Down to the southern bend.")):
        plan.stamp(x,y,GATEHOUSE)
        plan.put(x,y+3,0x0403)
        note(name,x,y+3,tag,text)
        for i in (0,1):
            link(name,(x+1+i,y+2),room,(6+i,row))
    person(GATE,3,4,"POLICEMAN","Warden","The north stairs open on the lake road. Both lanes are clear.")
    note(GATE,8,2,"GateLog","Trail map. Mahogany to the south. Lake of Rage to the north.")
    person(BRIDGE,9,4,"HIKER","Walker","My socks are still drying. You can take the stairs while I wait.")
    note(BRIDGE,8,2,"RidgeLog","Upper ridge. The path bends west toward the lake.")

    lake.stamp(9,4,((0x07DF,0x07E0,0x07E1),(0x07E2,0x07E3,0x07E4),(0x07E5,0x33E6,0x07E7)))
    lake.put(9,7,0x0403)
    note(LAKE,9,7,"FishPost","Anglers' cottage. The catch log is on the back wall.")
    link(LAKE,(10,6),FISH,(6,10))
    person(FISH,5,4,"FISHERMAN","Angler","A fish stretched my old measuring tape. Now I mark the lengths on a board.")
    note(FISH,10,2,"FishLog","Catch log. The biggest entry is a pencil line that runs off the page.")
    write("data/layouts/BlackLedgerLakeOfRage/continue.bin",lake_continue_mask(lake,maps[LAKE]))

    a,b,c,vault_room = HIDEOUT
    shop.put(2,8,0x33FD)
    link(YARD,(2,8),a,(3,3))
    link(a,(22,14),b,(22,14))
    link(b,(3,14),c,(3,14))
    link(b,(22,3),c,(22,3))
    link(c,(11,16),vault_room,(6,9))
    note(a,5,3,"Stock","B1. Receiving. The stairs in the southeast lead to the relay floor.")
    note(a,22,8,"Crates","Dispatch log. Oilcloth and lanterns went to the trail shelters.")
    person(a,6,4,"MAN_3","Porter","I count the crates twice. There are two rows behind the partition.")
    note(b,19,2,"Relay","B2. Relay room. Archive stairs in the west. Cable works to the east.")
    note(b,11,8,"Meter","The meter needles rise and fall together.")
    person(b,15,14,"SCIENTIST_1","Cable","The two sets of stairs below meet in the archive. The southeast stairs go up.")
    note(c,6,8,"Records","B3. A drawer of lake reports. The damp pages curl at the edges.")
    note(c,16,15,"Bench","A few chalk arrows show how the coils fit together.")
    maps[c]["bg_events"].append(sign(15,7,"BlUnder_Player"))
    person(c,17,3,"EXPERT_M","Archivist","The little player on the partition can read the old field recordings.")
    note(c,12,17,"VaultDoor","A narrow stair drops into the sealed vault.")
    note(vault_room,4,1,"VaultLog","VAULT. Lake tallies and cable diagrams share one locked cabinet.")
    person(vault_room,8,5,"GENTLEMAN","VaultClerk","The archive ends here. Take the stair back to B3 when you are ready.")
    patch_events(GYM,maps[GYM])
    link(GYM,(9,3),BALANCE,(3,3))
    link(BALANCE,(16,12),ICE,(3,3))
    note(BALANCE,5,2,"Balance","Short course. Step onto the blue ice to glide. Gravel stops a slide.")
    person(BALANCE,15,3,"WOMAN_3","Coach","Try each strip from the side. The far ladder leads to the big rink.")
    note(ICE,5,2,"Court","Ice court. Plan a turn at each gravel mark. Walk the rim to return.")
    person(ICE,15,3,"EXPERT_M","Skater","Try gliding south from the left bench. Where will you stop?")
    note(ICE,16,11,"Time","The timing board lists practice laps in careful handwriting.")

    for name,plan in ((TOWN,town),(RIDGE,ridge),(LAKE,lake),(YARD,shop)):
        tiles[name] = plan.data
    scripts = {n:n+"_MapScripts::\n    .byte 0\n" for n in OWNED}
    scripts[c] += r"""
BlUnder_Player::
    lockall
    msgbox BlUnder_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, BlUnder_Done
    playse SE_PC_ON
    waitse
    msgbox BlUnder_Tape, MSGBOX_DEFAULT
BlUnder_Done:
    releaseall
    end

BlUnder_Question:
    .string "Play the lake recording?$"
BlUnder_Tape:
    .string "Rain on the tin roof. Then a\nvoice counts the waves.$"
"""
    return scripts
