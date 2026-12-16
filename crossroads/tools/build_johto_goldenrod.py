"""Goldenrod's original civic blocks, connecting passage and occupied interiors."""
from johto_original_maps import (
    ROOT, actor, baseline_file, baseline_header, new_header, portal, register_layout,
    stair_pair, unpack,
)
from ledger_goldenrod_art import Tiles, exterior_props, interior_set, outdoor, register

CITY = 'GoldenrodCity'
CENTER = CITY+'_PokemonCenter_1F'
BASEMENT = CITY+'_PokemonCenter_B1F'
STORE = 'GoldenrodDepartmentStore'
RADIO = 'GoldenrodRadioLobby'
UNDER = 'GoldenrodUnderground'
SECTION = 'MAPSEC_GOLDENROD_CITY'
CITY_ID = 'MAP_GOLDENROD_CITY'
SURFACE = 'gTileset_LedgerGoldenrodDistrict'
INTERIOR = 'gTileset_LedgerGoldenrodInterior'
BUILDINGS = {
    'GoldenrodRailStation':    (32, 5,10,4,35,2, 9,11),
    'GoldenrodBicycleShop':    (31,15, 6,4,33,1, 6,14),
    'GoldenrodFlowerShop':     (43,15, 7,4,46,1,12,13),
    'GoldenrodNameRater':      (19,13, 6,4,21,1, 7, 8),
    'GoldenrodFriendshipHouse':( 6,14, 7,4, 9,1, 6, 7),
    'GoldenrodBillsHouse':     (18,32, 7,4,21,1, 9,11),
    'GoldenrodGameCorner':     (46,33, 9,4,50,2, 8,15),
    'GoldenrodRecordsOffice':  (35,33, 7,4,38,1, 9,14),
}
STORE_ABOVE = tuple(f'{STORE}_{i}F' for i in range(2,7))
RADIO_ABOVE = ('GoldenrodRadioStudio','GoldenrodRadioArchives','GoldenrodRadioObservation')
NEW = ((BASEMENT,CENTER), *((n,CITY) for n in BUILDINGS),
       *((n,STORE) for n in (*STORE_ABOVE,STORE+'_B1F')),
       *((n,RADIO) for n in RADIO_ABOVE),
       ('GoldenrodRailPlatform','GoldenrodRailStation'),
       ('GoldenrodPassageDepot',UNDER))
OWNED = (CITY,CENTER,STORE,RADIO,UNDER,CITY+'_Residence',CITY+'_Workshop',
         *(name for name,_ in NEW))

# Each room places complete fixed objects in deliberate interaction groups.
# Tuple fields are width, height, material palette, and fixture rectangles.
PLANS = {
    STORE:(20,16,0,(
        ('rack',2,2,6,1),('rack',13,2,5,1),('counter',7,6,5,1),
        ('bench',2,9,3,1),('table',14,9,4,2),('plant',17,13,1,1))),
    STORE+'_2F':(18,13,1,(
        ('machine',2,2,4,1),('rack',12,2,4,1),('counter',5,7,8,1),
        ('table',2,9,2,2),('plant',15,8,1,1))),
    STORE+'_3F':(20,12,0,(
        ('rack',2,2,8,1),('rack',2,5,4,1),('counter',7,7,7,1),
        ('machine',14,5,3,1),('bench',2,9,4,1))),
    STORE+'_4F':(20,14,2,(
        ('rack',2,2,10,1),('table',3,5,3,2),('table',13,6,2,3),
        ('plant',17,10,1,1),('counter',7,9,4,1))),
    STORE+'_5F':(18,14,1,(
        ('machine',3,3,5,2),('rack',10,2,6,1),('table',10,5,4,2),
        ('bench',3,9,4,1),('plant',15,9,1,1))),
    STORE+'_6F':(22,15,2,(
        ('window',2,1,18,1),('plant',3,3,3,2),('plant',16,3,3,2),
        ('table',5,8,4,1),('table',13,8,4,1),('bench',8,11,6,1))),
    STORE+'_B1F':(22,14,0,(
        ('bin',2,2,7,2),('bin',12,2,8,2),('bin',15,8,4,3),
        ('machine',3,8,3,1),('counter',8,9,4,1))),
    RADIO:(20,14,1,(
        ('window',2,1,15,1),('counter',5,4,8,1),('rack',2,6,2,3),
        ('bench',14,8,4,1),('plant',17,11,1,1))),
    'GoldenrodRadioStudio':(19,13,1,(
        ('machine',2,3,5,2),('machine',12,3,5,2),('table',8,5,3,1),
        ('bench',5,9,6,1))),
    'GoldenrodRadioArchives':(17,13,0,(
        ('rack',2,4,1,5),('rack',5,3,1,5),('rack',9,4,1,5),
        ('table',12,8,3,1),('bin',2,10,4,1))),
    'GoldenrodRadioObservation':(19,14,1,(
        ('window',2,1,15,1),('machine',7,4,5,1),('bench',3,8,4,1),
        ('bench',13,8,4,1),('plant',9,10,1,1))),
    UNDER:(28,12,1,(
        ('wall',8,2,12,2),('machine',10,5,3,1),('bench',17,5,4,1),
        ('plant',4,7,1,1),('plant',24,6,1,1))),
    'GoldenrodPassageDepot':(16,12,0,(
        ('bin',3,3,3,2),('bin',10,3,3,2),('table',4,7,6,1),('rack',11,8,3,1))),
    'GoldenrodRailStation':(22,15,1,(
        ('window',3,1,16,1),('counter',6,5,9,1),('bench',3,9,5,1),
        ('bench',14,9,5,1),('machine',18,4,2,1))),
    'GoldenrodRailPlatform':(24,12,0,(
        ('window',2,1,20,1),('wall',1,3,22,1),('bench',6,7,5,1),
        ('bench',14,7,5,1),('machine',20,8,2,1))),
    'GoldenrodBicycleShop':(16,12,0,(
        ('machine',2,3,4,2),('rack',10,2,4,1),('counter',6,6,5,1),
        ('bin',12,7,2,2),('bench',2,8,2,1))),
    'GoldenrodFlowerShop':(15,12,2,(
        ('plant',2,2,4,2),('plant',10,2,3,3),('table',4,7,3,2),
        ('counter',8,6,4,1),('plant',2,9,1,1))),
    'GoldenrodNameRater':(13,11,2,(
        ('rack',2,2,4,1),('table',6,5,3,1),('plant',10,3,1,1),
        ('bench',2,7,3,1),('window',7,1,4,1))),
    'GoldenrodFriendshipHouse':(14,12,2,(
        ('bed',2,3,2,2),('table',7,6,3,2),('bench',3,8,3,1),
        ('rack',9,2,3,1),('plant',11,4,1,1))),
    'GoldenrodBillsHouse':(15,12,1,(
        ('machine',8,2,5,2),('rack',2,2,4,1),('bed',2,6,2,2),
        ('table',8,7,3,1),('bench',9,9,4,1))),
    'GoldenrodGameCorner':(20,15,0,(
        ('machine',3,3,5,2),('machine',12,3,5,2),('machine',3,8,4,2),
        ('table',11,8,4,2),('counter',10,11,5,1))),
    'GoldenrodRecordsOffice':(17,12,1,(
        ('rack',2,3,4,1),('rack',11,3,4,1),('counter',5,6,6,1),
        ('machine',11,8,4,1),('bench',2,9,3,1))),
    CITY+'_Residence':(14,12,2,(
        ('window',3,1,8,1),('bed',2,2,2,2),('rack',8,2,3,1),
        ('table',6,6,3,2),('plant',11,4,1,1),('bench',2,8,2,1))),
    CITY+'_Workshop':(14,12,0,(
        ('machine',2,2,5,1),('bin',10,3,2,2),('table',4,5,5,1),
        ('bench',2,8,3,1),('rack',9,8,3,1))),
    BASEMENT:(14,11,1,(
        ('machine',3,2,7,1),('counter',4,5,6,1),('bench',2,8,3,1),
        ('plant',11,7,1,1))),
}

SERVICES = {
    STORE:(3,4,'MAN_1','StoreGuide','Sales are upstairs. The top-floor gallery looks out over the brick district.'),
    STORE+'_2F':(8,6,'MAN_1','GeneralClerk','', 'Olivine_Clerk'),
    STORE+'_3F':(10,6,'WOMAN_1','SupplyClerk','', 'GoldenrodSupplyClerk'),
    STORE+'_4F':(9,8,'WOMAN_3','TravelClerk','', 'GoldenrodTravelClerk'),
    STORE+'_5F':(9,8,'SCIENTIST_1','TrainingGuide','These displays explain status and field conditions. The supplies counter is on the third floor.'),
    STORE+'_6F':(10,8,'WOMAN_1','RoofGuide','You can see the rail shed beyond the north street. Please leave the planted beds clear.'),
    STORE+'_B1F':(8,6,'MAN_3','Stockkeeper','The marked crates go up one flight for delivery. The aisle between the bins stays clear.'),
    RADIO:(8,3,'WOMAN_3','RadioReception','The studio, archive and observation room are upstairs. The public stairs are along the east wall.'),
    'GoldenrodRadioStudio':(9,3,'SCIENTIST_1','Engineer','The red lamps mark a live microphone. The cabinet on the left carries our weather instruments.'),
    'GoldenrodRadioArchives':(7,6,'GENTLEMAN','Cataloguer','The archive holds recordings of local music and weather advisories. The shelves are in broadcast order.'),
    'GoldenrodRadioObservation':(9,8,'WOMAN_1','Observation','The high windows overlook the west canal and the old brick workshops.'),
    UNDER:(5,5,'MAN_1','PassageGuide','The south stair goes to the canal. The north stair comes up behind the radio building. The rail platform is east.'),
    'GoldenrodPassageDepot':(8,5,'MAN_3','DepotKeeper','We keep replacement lights and rail tools here. The public passage is through the lower mat.'),
    'GoldenrodRailStation':(10,4,'MAN_1','StationClerk','Use the stairs to reach the platform and public underpass. Intercity train service is pending.'),
    'GoldenrodRailPlatform':(12,6,'SAILOR','PlatformGuide','The far stairs connect to the city passage. Stay behind the platform edge.'),
    'GoldenrodBicycleShop':(8,5,'MAN_3','BikeMechanic','', 'GoldenrodBikeMechanic'),
    'GoldenrodFlowerShop':(10,5,'WOMAN_1','Florist','Those front beds come from the park plantings. The plants on the bench need shade.'),
    'GoldenrodNameRater':(7,4,'GENTLEMAN','NameRater','', 'GoldenrodNameService'),
    'GoldenrodFriendshipHouse':(7,4,'WOMAN_3','FriendshipReader','', 'GoldenrodReadFriendship'),
    'GoldenrodBillsHouse':(10,5,'MAN_1','PCResearcher','This room belongs to the local storage researcher. The machines are for diagnostics. The public storage terminal is at the Center.'),
    'GoldenrodGameCorner':(12,7,'MAN_1','GameAttendant','The board by the counter has a three-light puzzle. There is no entry fee.'),
    'GoldenrodRecordsOffice':(8,5,'WOMAN_3','Archivist','The records room keeps maps for the park, the southern route and station passage. The city atlas is at the Center.'),
    CITY+'_Residence':(3,4,'WOMAN_5','Resident','You can sit and rest while you are here. The east window gets morning light.'),
    CITY+'_Workshop':(3,4,'EXPERT_M','Workshop','That long table is a repair bench. I keep tools in the numbered bins.'),
    BASEMENT:(7,4,'LINK_RECEPTIONIST','LinkStaff','', 'Hgss_CommunicationDesk'),
}

# Old warp ordinals and exterior departure coordinates are fixed.
EXISTING_ARRIVALS = {STORE:(10,15),RADIO:(10,13),UNDER:(14,11),
                     CITY+'_Residence':(6,11),CITY+'_Workshop':(6,11)}
CITY_FACADES = [(STORE,42,21,9,5,(45,46),6,14),
                (RADIO,5,4,8,5,(9,),8,14)]


def make_room(name, header, art):
    w,h,shade,sets = PLANS[name]
    def tile(key):return art[shade,key]
    cells=[tile('floor')]*(w*h)
    def fill(kind,x,y,ww=1,hh=1):
        assert 0<=x<=w-ww and 0<=y<=h-hh,(name,x,y,ww,hh)
        for row in range(y,y+hh):
            cells[row*w+x:row*w+x+ww]=[tile(kind)]*ww

    fill('wall',0,0,w,2)
    fill('side',0,2,1,h-2)
    fill('side',w-1,2,1,h-2)
    fill('side',1,h-1,w-2,1)
    if name in (STORE, RADIO, 'GoldenrodRailStation','GoldenrodGameCorner'):
        fill('carpet',w//2-2,h-5,5,4)
    for kind,x,y,ww,hh in sets:
        fill(kind,x,y,ww,hh)
    for warp in header['warp_events']:
        x,y=warp['x'],warp['y']
        fill('exit' if y==h-1 else 'stairs',x,y)
    # Reuse stable local IDs for established contacts where possible.
    x,y,gfx,label,line,*script=SERVICES[name]
    contact=actor(x,y,gfx,script[0] if script else 'Goldenrod_'+label)
    header['object_events']=[contact]
    if name==STORE:
        header['object_events'].append(actor(9,5,'MAN_1','Olivine_Clerk'))
    if name==CITY+'_Residence':
        header['object_events'].append(actor(10,7,'WOMAN_5','Johto_GoldenrodCity_Rest'))
    for o in header['object_events']:
        i=o['y']*w+o['x']
        if cells[i]&0xc00:
            cells[i]=tile('floor')
    if name=='GoldenrodGameCorner':
        fill('machine',10,6)
        header['bg_events'].append(dict(type='sign',x=10,y=6,elevation=0,
            player_facing_dir='BG_EVENT_PLAYER_FACING_NORTH',script='GoldenrodLightPuzzle'))
    return w,h,cells,tile('void')


def connect(city, rooms):
    entries=city['warp_events']
    for n,(_,_,_,_,first,count,_,_) in BUILDINGS.items():
        m=rooms[n]
        y=BUILDINGS[n][1]+BUILDINGS[n][3]-1
        w,h,_,_=PLANS[n]
        for i in range(count):
            ordinal=len(entries)
            entries.append(portal(first+i,y,m['id'],i))
            m['warp_events'].append(portal(w//2-count//2+i,h-1,CITY_ID,ordinal))
    store=rooms[STORE]
    city['warp_events'].append(portal(46,25,store['id'],len(store['warp_events'])))
    store['warp_events'].append(portal(11,15,CITY_ID,len(entries)-1))
    for i,(a,b) in enumerate(zip([STORE,*STORE_ABOVE],STORE_ABOVE),1):
        stair_pair(rooms[a],(PLANS[a][0]-3,4),rooms[b],(2,3))
    stair_pair(store,(2,7),rooms[STORE+'_B1F'],(2,4))
    for a,b in zip([RADIO,*RADIO_ABOVE],RADIO_ABOVE):
        stair_pair(rooms[a],(PLANS[a][0]-3,5),rooms[b],(2,3))
    stair_pair(rooms[UNDER],(23,4),rooms['GoldenrodRailPlatform'],(19,6))
    stair_pair(rooms[UNDER],(12,9),rooms['GoldenrodPassageDepot'],(8,11))
    stair_pair(rooms['GoldenrodRailStation'],(18,6),rooms['GoldenrodRailPlatform'],(4,6))


def landscape(city, builder, base, details):
    width=60
    def set_(x,y,v):base[y*width+x]=v
    def span(x,y,w,h,v, protect=True):
        for yy in range(y,y+h):
            for xx in range(x,x+w):
                old=base[yy*width+xx]
                if not protect or old==0x3001 or old==0x3202:
                    set_(xx,yy,v)
    # Deliberate connected brick streets from the existing north/south spine.
    for x,y,w,h in [(5,18,50,3),(16,36,40,3),(28,9,14,3),(35,8,4,12),
                    (34,21,3,17),(6,19,3,5),(45,19,3,2),(20,17,3,5),
                    (20,34,3,5),(47,30,3,8),(38,34,4,11)]:
        span(x,y,w,h,details['paving'])
    for x,y,w,h in [(22,10,6,2),(6,12,8,1),(32,43,6,2),(49,40,6,2),(3,34,7,1)]:
        span(x,y,w,h,details['flowers'])
        for xx in (x,x+w-2):set_(xx,y,details['tree'])
    for x,y in ((5,21),(27,40),(38,46),(51,41),(19,29)):
        assert not base[y*width+x]&0xc00,(x,y,hex(base[y*width+x]))
        set_(x,y,details['bench'])

    for name,(x,y,w,h,first,count,roof,accent) in BUILDINGS.items():
        blocks=outdoor(builder,w,h,roof,accent,range(first-x,first-x+count))
        for i,v in enumerate(blocks):set_(x+i%w,y+i//w,v)
        span(x,y+h,w,1,details['paving'])
    for _,x,y,w,h,doors,roof,accent in CITY_FACADES:
        blocks=outdoor(builder,w,h,roof,accent,tuple(p-x for p in doors))
        for i,v in enumerate(blocks):set_(x+i%w,y+i//w,v)
        span(x,y+h,w,1,details['paving'])

    for event in city['bg_events']:
        set_(event['x'],event['y'],0x403)
    # North roof rows are foreground art and hide almost the entire avatar.
    for x, y in ((16,5), (19,21), (7,22), (12,34), (42,40), (7,42)):
        for col in range(x,x+4):
            old = base[y*width+col]
            assert old>>12==3 and not old&0xc00
            set_(col,y,0x400|(old&1023))
    # Join the isolated strip behind the radio building to the west lane.
    for col in (6,7):
        for row in (2,3):
            set_(col,row,0x3001)

    # The old fourth resident was stamped through a window on Bill's house.
    # Moving him onto the pavement preserves his local ID and conversation.
    resident = city['object_events'][3]
    assert (resident['x'],resident['y'])==(23,34)
    resident.update(x=24,y=36)
    # Keep every previously occupied resident tile exposed and on usable elevation.
    for event in city['object_events']:
        assert not (base[event['y']*width+event['x']]&0xc00)
        set_(event['x'],event['y'],details['paving'])


def extra_scripts():
    # Services use existing engine buy and friendship routines. No badge,
    # story flag, gift or reward is assigned by the district.
    dart=r'''GoldenrodBikeMechanic::
    lock
    faceplayer
    checkitem ITEM_MACH_BIKE, 1
    goto_if_eq VAR_RESULT, TRUE, MauvilleCity_BikeShop_EventScript_AskSwitchBikes
    checkitem ITEM_ACRO_BIKE, 1
    goto_if_eq VAR_RESULT, TRUE, MauvilleCity_BikeShop_EventScript_AskSwitchBikes
    msgbox GoldenrodBikeWorkshop, MSGBOX_DEFAULT
    release
    end
GoldenrodBikeWorkshop:
    .string "We service MACH and ACRO BIKES.\nBring one in and we can swap it.$"

GoldenrodLightPuzzle::
    lock
    msgbox GoldenrodLightsFirst, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, GoldenrodLightsRetry
    msgbox GoldenrodLightsSecond, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, GoldenrodLightsRetry
    msgbox GoldenrodLightsSolved, MSGBOX_DEFAULT
    release
    end
GoldenrodLightsRetry:
    msgbox GoldenrodLightsReset, MSGBOX_DEFAULT
    release
    end
GoldenrodLightsFirst:
    .string "LIGHT BOARD: Red, green, red.\nWas the first light red?$"
GoldenrodLightsSecond:
    .string "Were the first and middle lights\nthe same color?$"
GoldenrodLightsSolved:
    .string "The lamps flash in order.\nYou cleared the board.$"
GoldenrodLightsReset:
    .string "The board resets. Try again\nwhenever you like.$"

GoldenrodSupplyClerk::
    lock
    faceplayer
    message gText_HowMayIServeYou
    waitmessage
    pokemart GoldenrodSupplyStock
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

GoldenrodTravelClerk::
    lock
    faceplayer
    message gText_HowMayIServeYou
    waitmessage
    pokemart GoldenrodTravelStock
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

    .align 2
GoldenrodSupplyStock:
    .2byte ITEM_POTION
    .2byte ITEM_ANTIDOTE
    .2byte ITEM_PARALYZE_HEAL
    .2byte ITEM_AWAKENING
    pokemartlistend
GoldenrodTravelStock:
    .2byte ITEM_POKE_BALL
    .2byte ITEM_GREAT_BALL
    .2byte ITEM_REPEL
    .2byte ITEM_ESCAPE_ROPE
    pokemartlistend
'''
    return dart


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    city=baseline_header(CITY)
    city['layout']='LAYOUT_LEDGER_GOLDENROD_DISTRICT'
    surface_cells=list(unpack(baseline_file('data/layouts/GoldenrodCity/map.bin')))
    protected={v&1023 for v in surface_cells}
    for name in ('JohtoRoute34','JohtoRoute35'):
        base=unpack(baseline_file(f'data/layouts/{name}/map.bin'))
        protected.update(v&1023 for v in base)
    exterior=Tiles(ROOT/'data/tilesets/secondary/bl_gym_goldenrod', protected)
    props=exterior_props(exterior)
    interior=Tiles()
    art=interior_set(interior)
    rooms={}
    changed_scripts={}
    for name in PLANS:
        if name in OWNED and name not in dict(NEW):
            header=baseline_header(name)
            header['layout']='LAYOUT_LEDGER_'+header['id'][4:]
            # Keep existing return exits and their indices.
        else:
            header=new_header(name,SECTION, 'MUS_RUSTBORO' if name not in RADIO_ABOVE else 'MUS_LILYCOVE')
        header['bg_events']=[]
        if name in EXISTING_ARRIVALS:
            assert (header['warp_events'][0]['x'],header['warp_events'][0]['y'])==EXISTING_ARRIVALS[name]
        rooms[name]=header
    connect(city,rooms)
    first=baseline_header(CENTER)
    first['layout']='LAYOUT_LEDGER_GOLDENROD_CENTER'
    stair_pair(first,(1,6),rooms[BASEMENT],(11,3))
    center=list(unpack(baseline_file('data/layouts/PokemonCenter_1F/map.bin')))
    center[6*14+1]=0x3289
    maps[CENTER]=first;sizes[CENTER]=(14,9);tiles[CENTER]=center
    register_layout(first,layouts,by_layout,14,9,'gTileset_Building','gTileset_PokemonCenter',write,0x608)

    landscape(city,exterior,surface_cells,props)
    from build_johto_exchange import canal_front, exchange_art
    canal_front(exterior, surface_cells, props)
    exchange_art(interior)
    maps[CITY]=city;sizes[CITY]=(60,56);tiles[CITY]=surface_cells
    register_layout(city,layouts,by_layout,60,56,'gTileset_BlGymGoldenrodPrimary',SURFACE,write,0x4c6)
    for name,m in rooms.items():
        w,h,cells,border=make_room(name,m,art)
        maps[name]=m;sizes[name]=(w,h);tiles[name]=cells
        register_layout(m,layouts,by_layout,w,h,INTERIOR,'gTileset_GenericBuilding',write,border)
        changed_scripts[name]=f'{name}_MapScripts::\n    .byte 0\n'
        _,_,_,label,line,*script=SERVICES[name]
        if not script:
            say('Goldenrod_'+label,line)

    changed_scripts[STORE+'_3F']+=extra_scripts()
    changed_scripts['GoldenrodNameRater']+='''GoldenrodNameService::
    goto SlateportCity_NameRatersHouse_EventScript_NameRater
'''
    changed_scripts['GoldenrodFriendshipHouse']+='''GoldenrodReadFriendship::
    lock
    faceplayer
    specialvar VAR_RESULT, GetLeadMonFriendship
    goto_if_ge VAR_RESULT, 150, GoldenrodFriendshipClose
    msgbox GoldenrodFriendshipNew, MSGBOX_DEFAULT
    release
    end
GoldenrodFriendshipClose:
    msgbox GoldenrodFriendshipStrong, MSGBOX_DEFAULT
    release
    end
GoldenrodFriendshipNew:
    .string "The POKéMON at the front of your\\nparty is still getting to know you.$"
GoldenrodFriendshipStrong:
    .string "The POKéMON at the front of your\\nparty seems comfortable with you.$"
'''
    register(write,
        exterior.registers(write,'data/tilesets/secondary/ledger_goldenrod','LedgerGoldenrodDistrict','InitTilesetAnim_Slateport'),
        interior.registers(write,'data/tilesets/primary/ledger_goldenrod','LedgerGoldenrodInterior','NULL'))
    return changed_scripts
