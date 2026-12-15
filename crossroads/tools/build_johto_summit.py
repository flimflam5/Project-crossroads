"""Black Ledger's move services, Gym loft, lantern shrine and Silver summit."""
from build_eight_gym_integration import patch_events
from build_johto_mountains import Terrain, barrier, floor
from johto_original_maps import actor, register_layout, stair_pair
from ledger_goldenrod_art import Tiles, interior_set
from ledger_silver_spur import SECOND, public_notice, script_text

CITY = 'BlackthornCity'
GYM = 'BlackthornCity_Gym'
DEN = 'DragonsDen_2F'
MOVE = 'BlackthornMoveHouse'
LOFT = 'BlackthornGymLoft'
SHRINE = 'DragonsDenShrine'
PEAK = 'LedgerSilverSummit'
NEW = ((MOVE, CITY), (LOFT, GYM), (SHRINE, DEN), (PEAK, SECOND))
OWNED = tuple(name for name, _ in NEW)


def street(tiles):
    # Reuse the west house materials on the south street. The entire new
    # footprint is solid, including the rear roof, with a native animated door.
    t = Terrain((48, 44), 0)
    t.data = tiles[CITY]
    for left,top in ((8,29),(34,29),(34,17),(8,18)):
        # These overhangs originally covered Joe on an ordinary ground tile.
        # Give the roof the same physics as the solid row immediately below.
        for x in range(left,left+4):
            t.put(x,top,0x400 | (t.data[top*48+x] & 1023))
    for y in range(4):
        for x in range(4):
            t.put(14+x, 29+y, 0x400 | (t.data[(18+y)*48+8+x] & 1023))
    assert t.data[32*48+15] == 0x6DC
    t.rect(13, 33, 10, 2, 0x3121)
    t.rect(14, 33, 4, 1, 0x3202)
    t.put(14, 33, 0x403)


def move_house(header, art):
    p = {k: v for (i,k),v in art.items() if i==2}
    t = Terrain((15,12), p['side'])
    t.rect(1,0,13,2,p['wall'])
    t.rect(1,2,13,9,p['floor'])
    t.rect(6,1,3,1,p['window'])
    t.rect(6,6,3,5,p['carpet'])
    t.put(7,11,art[0,'exit'])
    for x in (2,10):
        t.rect(x,2,3,1,p['rack'])
        t.rect(x,5,3,1,p['counter'])
        t.rect(x,8,3,1,p['bench'])
    for x,y in ((1,4),(13,4),(5,9),(9,9)):
        t.put(x,y,p['plant'])
    t.put(7,3,p['machine'])
    header['object_events'] = [
        actor(3,4,'FAT_MAN','Summit_MoveTutor'),
        actor(11,4,'EXPERT_M','Summit_MoveDeleter'),
        actor(12,9,'WOMAN_3','Summit_Visitor','LEFT'),
    ]
    header['bg_events'] = [public_notice(7,3,'Summit_MoveBoard')]
    return t,p['void']


def training_loft(header, art):
    # Race the circuit clockwise or take the outside lane back to the stairs.
    p = {k: v for (i,k),v in art.items() if i==1}
    t = Terrain((19,16),p['side'])
    t.rect(1,0,17,2,p['wall'])
    t.rect(1,2,17,13,p['floor'])
    for x in (3,8,13):
        t.rect(x,1,3,1,p['window'])
    t.stroke([(15,11),(15,5),(12,5),(12,9),(8,9),(8,5),(4,5),(4,12),(10,12)],
             p['carpet'])
    for x,y,w,h in ((6,4,1,6),(10,5,1,3),(14,7,1,5),(8,11,4,1)):
        t.rect(x,y,w,h,p['bench'])
    t.rect(7,2,4,1,p['rack'])
    t.put(16,13,p['stairs'])
    t.put(16,11,p['machine'])
    t.put(10,13,p['machine'])
    t.put(2,2,p['plant'])
    t.put(16,2,p['plant'])
    header['music'] = 'MUS_GYM'
    header['object_events'] = [actor(3,12,'EXPERT_M','Summit_LoftCoach','RIGHT'),
                                actor(13,3,'WOMAN_1','Summit_LoftRunner','LEFT')]
    header['bg_events'] = [public_notice(16,11,'Summit_LoftStart'),public_notice(10,13,'Summit_LoftFinish')]
    return t,p['void']


def shrine(header):
    # A timber procession path crosses two mineral pools. Each side loop
    # is dry, and the aisle ends at the readable bell beneath the rafters.
    t = Terrain((21,17),barrier('warm_wall'))
    t.rect(1,2,19,14,floor('warm_floor'))
    t.rect(3,2,15,4,barrier('warm_base_wall'))
    for j in range(4):
        for i in range(7):
            t.put(7+i,2+j,barrier(f'altar_{i}_{j}'))
    for x in (3,14):
        t.rect(x,8,4,6,0x1170)
        t.rect(x-1,10,6,2,floor('ford'))
    t.rect(9,6,3,9,floor('rug'))
    t.rect(8,14,5,2,floor('warm_gravel'))
    for x in (8,12):
        for y in (7,10,13):
            t.put(x,y,barrier('alcove'))
    for x in (2,18):
        t.put(x,3,barrier('alcove'))
        t.put(x,14,barrier('alcove'))
    t.put(10,14,floor('warm_ladder'))
    t.put(6,6,barrier('plaque'))
    header['music']='MUS_PETALBURG_WOODS'
    header['object_events'] = [actor(14,6,'EXPERT_M','Summit_Keeper','LEFT')]
    header['bg_events'] = [public_notice(10,5,'Summit_Bell'),public_notice(6,6,'Summit_ShrineTable')]
    return t,barrier('depth')


def summit(header):
    # An unbroken backdrop runs across the camera from either end of the
    # lookout. Only the snowy terrace, approach and switchbacks are walkable.
    t = Terrain((32,27),barrier('sky'))
    for y in range(5,27):
        for x in range(32):
            t.put(x,y,barrier(f'horizon_{x%12}_{y-5}') if y<8 else barrier('rock_face'))
    for x,y,w,h in ((8,8,16,5),(11,12,8,4),(4,14,11,6),(6,18,9,4),
                    (12,19,8,6),(19,15,9,8),(21,11,4,6)):
        t.rect(x,y,w,h,floor('snow'))
    t.stroke([(15,22),(15,20),(8,20),(8,16),(12,16),(12,10),(16,10)],
             floor('moraine'),2)
    t.stroke([(18,10),(22,10),(22,17),(24,17),(24,20),(16,20)],floor('moraine'),2)
    for x,y in ((8,9),(9,11),(5,16),(6,19),(13,23),(17,24),(25,16),(27,19),(20,17)):
        t.put(x,y,barrier('snow_fir'))
    for x,y in ((10,15),(13,18),(17,13),(19,11),(26,18),(20,21),(15,24)):
        t.put(x,y,barrier('calcium'))
    for x,y,w,h in ((9,13,3,1),(15,16,3,1),(17,17,3,1),(7,13,2,1),
                    (3,16,1,2),(10,22,2,2),(18,23,4,1),(25,14,2,1)):
        t.rect(x,y,w,h,floor('snow'))
    t.put(15,22,floor('ladder'))
    t.put(17,22,barrier('plaque'))
    t.put(16,8,barrier('flag'))
    header.update(music='MUS_ROUTE119',map_type='MAP_TYPE_ROUTE',weather='WEATHER_SNOW')
    header['object_events'] = [actor(10,9,'HIKER','Summit_Climber','RIGHT')]
    header['bg_events'] = [public_notice(16,8,'Summit_Marker'),public_notice(17,22,'Summit_Return')]
    return t,barrier('sky')


# Delegate selection, confirmation, payment and last-Surf protection to the
# engine's native handlers. Their opening local IDs belong to different maps.
SERVICES = r"""
Summit_MoveTutor::
    lockall
    faceplayer
    msgbox Summit_MoveTutorIntro, MSGBOX_DEFAULT
    goto FallarborTown_MoveRelearnersHouse_EventScript_AskTeachMove

Summit_MoveTutorIntro:
    .string "Has a friend forgotten a move?\nBring me a HEART SCALE and I can\lhelp them remember.$"

Summit_MoveDeleter::
    lockall
    faceplayer
    msgbox Summit_ForgetIntro, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, LilycoveCity_MoveDeletersHouse_EventScript_ChooseMonAndMoveToForget
    goto LilycoveCity_MoveDeletersHouse_EventScript_ComeAgain

Summit_ForgetIntro:
    .string "I'm the MOVE DELETER.\nShould I help a POKéMON\lforget a move?$"
"""

BELL = r"""
Summit_Bell::
    lockall
    playse SE_M_HEAL_BELL
    msgbox Summit_BellText, MSGBOX_DEFAULT
    releaseall
    end

Summit_BellText:
    .string "You give the bell a gentle tap.\nThe sound carries over the pools.$"
"""


def install(maps,sizes,tiles,layouts,by_layout,write,say):
    street(tiles)
    maps[CITY]['bg_events'].append(public_notice(14,33,'Summit_MoveSign'))
    say('Summit_MoveSign','MOVE HOUSE. Relearn a move at the left desk. Forget one at the right desk.','SIGN')
    patch_events(GYM,maps[GYM])
    stair_pair(maps[CITY],(15,32),maps[MOVE],(7,11))
    stair_pair(maps[GYM],(12,4),maps[LOFT],(16,13))
    for parent,site,child,landing in (
        (DEN,(20,8),SHRINE,(10,14)),
        (SECOND,(22,8),PEAK,(15,22))):
        w,_ = sizes[parent]
        x,y = site
        assert tiles[parent][y*w+x]==floor('warm_floor'),(parent,x,y)
        tiles[parent][y*w+x]=floor('warm_ladder')
        stair_pair(maps[parent],site,maps[child],landing)
    tiles[DEN][8*sizes[DEN][0]+22]=barrier('plaque')
    maps[DEN]['bg_events'].append(public_notice(22,8,'Summit_ToShrine'))
    say('Summit_ToShrine','LANTERN SHRINE. The stair by the east pool leads down to the bell.','SIGN')
    art = interior_set(Tiles())
    for name, (t,border) in ((MOVE, move_house(maps[MOVE], art)),(LOFT,training_loft(maps[LOFT],art)),
                             (SHRINE,shrine(maps[SHRINE])),(PEAK,summit(maps[PEAK]))):
        banks = (('gTileset_LedgerGoldenrodInterior','gTileset_GenericBuilding')
                 if name in (MOVE,LOFT) else ('gTileset_General','gTileset_LedgerMountain'))
        register_layout(maps[name],layouts,by_layout,t.width,t.height,*banks,write,border)
        tiles[name]=t.data
        sizes[name]=(t.width,t.height)
    return {
        MOVE: script_text(MOVE,(
            ('Summit_Visitor',"My partner knows four moves. Deciding which one to forget takes longer than the walk here.",'NPC'),
            ('Summit_MoveBoard',"The left desk takes one HEART SCALE for a remembered move. There is no fee for forgetting.",'SIGN')))+SERVICES,
        LOFT: script_text(LOFT,(
            ('Summit_LoftCoach',"Run the colored line. Take the first turn beside the window, then weave between the benches.",'NPC'),
            ('Summit_LoftRunner',"I always cut that last corner. The trainer can hear it when my shoes leave the mat.",'NPC'),
            ('Summit_LoftStart',"FOOTWORK. Start here facing north. Stay on the mat until you reach the finish panel.",'SIGN'),
            ('Summit_LoftFinish',"FINISH. Walk the clear outer lane for a cool down, then head back downstairs.",'SIGN'))),
        SHRINE: script_text(SHRINE,(
            ('Summit_Keeper',"Each family brings a lamp. If you stand by the bell, you can see them reflected in the water.",'NPC'),
            ('Summit_ShrineTable',"LANTERN SHRINE. Ring the little bell once for a safe trip home.",'SIGN')))+BELL,
        PEAK: script_text(PEAK,(
            ('Summit_Climber',"Those two trails meet again at the ladder. Take the eastern one for a view of the firs.",'NPC'),
            ('Summit_Marker',"SILVER SUMMIT. Snow has nearly covered the names cut into the post.",'SIGN'),
            ('Summit_Return',"SILVER CAVERN. The ladder returns to the sheltered outlook.",'SIGN'))),
    }
