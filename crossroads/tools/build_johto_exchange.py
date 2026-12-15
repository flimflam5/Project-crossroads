"""Goldenrod canal district. Local records, radio and distribution services."""
from johto_original_maps import actor, stair_pair, register_layout
from ledger_goldenrod_art import Tiles, block_color, interior_set

CITY = 'GoldenrodCity'
TERMINAL = 'GoldenrodGlobalTerminal'
FLOOR2 = 'GoldenrodExchangeGallery'
FLOOR3 = 'GoldenrodRelayRoom'
RADIO = 'GoldenrodRadioControl'
AERIAL = 'GoldenrodAntennaDeck'
TUNNEL = 'GoldenrodSortingTunnel'
WAREHOUSE = 'GoldenrodFreightWarehouse'
OWNED = (TERMINAL, FLOOR2, FLOOR3, RADIO, AERIAL, TUNNEL, WAREHOUSE)
NEW = tuple((n, CITY) for n in OWNED)


def canal_front(builder, data, props):
    """Original copper-roofed canal exchange. Its twin doors open onto the towpath."""
    from PIL import Image, ImageDraw
    wall = Image.new('P', (160,64), 1)
    d = ImageDraw.Draw(wall)
    d.rectangle((1,2,158,29), fill=9)
    for x in range(4,158,8):
        d.line((x,4,x,26),fill=10,width=2)
        d.line((x+2,5,x+2,26),fill=11)
    d.rectangle((2,28,157,61),fill=4)
    for y in (29,32,52,58):
        d.line((1,y,158,y),fill=3)
    for x in (5,21,37,104,120,136):
        d.rectangle((x,36,x+12,49),fill=1)
        d.rectangle((x+2,37,x+10,46),fill=9)
        d.line((x+2,37,x+10,37),fill=11)
        d.line((x+6,37,x+6,47),fill=2)
    d.rectangle((55,10,104,63),fill=1)
    d.rectangle((57,11,102,47),fill=9)
    d.rectangle((52,39,107,46),fill=2)
    d.line((53,39,106,39),fill=14,width=2)
    d.ellipse((68,13,91,36),fill=10,outline=11,width=2)
    d.ellipse((74,13,85,36),outline=5)
    for y in (20,25,30):
        d.line((71,y,88,y),fill=5)
    for x in (57,96):
        d.rectangle((x,47,x+6,62),fill=3)
        d.rectangle((x+2,49,x+3,54),fill=14)
    d.rectangle((64,48,95,63),fill=0)
    d.rectangle((64,61,95,62),fill=14)
    for y in range(4):
        for x in range(10):
            opened = y==3 and x in (4,5)
            img = wall.crop((x*16,y*16,16*(x+1),16*(y+1)))
            pos = (39+y)*60+16+x
            assert not data[pos]&0xc00
            data[pos] = (0x3000 if opened else 0x400) | builder.block(img,12,0x61 if opened else 0)
    for y in (43,44):
        for x in range(15,31):
            data[60*y+x] = props['paving']
    for x in (15,26):
        for y in (40,41,42):
            data[60*y+x]=props['flowers']
    data[43*60+18]=0x403


def exchange_art(builder):
    # Shared additions follow the old 48 tiles, so earlier rooms keep every ID.
    extra = {}
    for kind in ('screen','desk','lamp','speaker','console','inlay','crate','rack','rail'):
        im,d=block_color(6)
        solid=True
        if kind=='inlay':
            solid=False
            d.rectangle((0,0,15,15),fill=3)
            d.line((0,0,15,0),fill=4)
            d.line((0,14,15,14),fill=2)
            d.polygon([(5,7),(8,4),(11,7),(8,10)],fill=10)
        elif kind=='screen':
            d.rectangle((0,0,15,15),fill=1)
            d.rectangle((1,1,14,11),fill=2)
            for x in range(2,15,4):
                d.line((x,2,x,10),fill=3)
            d.line((1,8,4,8,5,4,7,10,10,6,14,6),fill=5)
            d.line((11,13,13,13),fill=10)
        elif kind=='desk':
            d.rectangle((0,2,15,15),fill=2)
            d.rectangle((0,2,15,10),fill=4)
            d.line((0,2,15,2),fill=5)
            d.line((0,9,15,9),fill=10)
            d.line((2,12,13,12),fill=3)
        elif kind=='lamp':
            d.rectangle((5,5,10,14),fill=1)
            d.rectangle((3,12,12,14),fill=2)
            d.ellipse((2,1,13,9),fill=10,outline=7)
            d.ellipse((5,2,9,5),fill=15)
        elif kind=='speaker':
            d.rectangle((1,0,14,14),fill=1)
            for y in (1,7):
                d.ellipse((5,y,10,y+5),fill=2,outline=4)
                d.point((7,y+2),fill=10)
        elif kind=='console':
            d.rectangle((1,4,14,15),fill=1)
            d.rectangle((2,4,13,13),fill=3)
            d.rectangle((2,0,13,8),fill=2)
            d.rectangle((3,1,12,5),fill=5)
            d.line((4,2,10,2),fill=15)
            for y in (10,12):
                for x in (4,6,8,10):
                    d.point((x,y),fill=6)
            d.point((12,7),fill=10)
        elif kind=='crate':
            d.rectangle((0,0,15,15),fill=7)
            d.rectangle((1,1,14,10),fill=9)
            d.line((1,1,14,10),fill=8,width=2)
            d.rectangle((3,11,9,13),fill=6)
            d.line((0,14,15,14),fill=8)
        elif kind=='rail':
            d.rectangle((0,0,15,15),fill=2)
            for y in (2,7,12):
                d.line((0,y,15,y),fill=5)
            d.rectangle((6,0,9,15),fill=3)
        else:
            d.rectangle((0,0,15,15),fill=1)
            for y in (1,6,11):
                d.rectangle((1,y,14,y+3),fill=2)
                d.line((3,y+1,8,y+1),fill=4)
                d.point((10,y+1),fill=10)
                d.point((12,y+1),fill=5)
        extra[kind]=(0x400 if solid else 0x3000)|builder.block(im,1,0x80 if kind=='desk' else 0)
    return extra


# Tile rectangles are (furniture, x, y, width, height). Every room has
# separate sightlines, room use and entrances. No persistent unlock flags.
PLANS = {
    TERMINAL: (20,15,1,(
        ('window',3,1,14,1), ('screen',7,2,6,1), ('desk',6,6,8,1),
        ('lamp',5,6,1,1), ('lamp',14,6,1,1), ('inlay',1,9,18,1),
        ('console',3,5,1,1), ('console',16,5,1,1), ('plant',2,2,1,1),
        ('bench',3,11,4,1), ('bench',13,11,4,1), ('carpet',9,11,2,3)),
        (9,5,'LINK_RECEPTIONIST','Reception','Local services are open. Use the PC on the left and the route atlas on the right. Upstairs you can follow a signal all the way to the relay.')),
    FLOOR2: (19,14,2,(
        ('window',4,1,11,1),('rack',3,3,4,1),('rack',10,3,4,1),
        ('table',4,6,2,2),('table',9,6,2,2),('table',14,6,2,2),
        ('bench',7,10,5,1),('plant',3,10,1,1),('plant',15,10,1,1)),
        (8,4,'WOMAN_3','Gallery','I kept the dispatch slips from the last winter storm. Look closely at the dates on the three tables.')),
    FLOOR3: (17,13,1,(
        ('screen',5,1,7,2),('rack',13,4,2,6),('rack',2,6,2,4),
        ('console',8,5,1,1),('desk',6,8,5,1),('inlay',4,10,9,1)),
        (6,6,'SCIENTIST_1','Relay','The three lamps trace our local line. Try the console to check the return signal.')),
    RADIO: (21,14,1,(
        ('speaker',4,2,1,2),('speaker',16,2,1,2),('screen',6,1,9,2),
        ('desk',5,6,11,1),('console',10,6,1,1),('bench',7,9,7,1),
        ('lamp',4,6,1,1),('lamp',16,6,1,1),('rack',2,8,2,3)),
        (8,5,'MAN_1','Mixer','I watch the levels here while the studio goes live. The middle console plays the station chime.')),
    AERIAL: (16,14,0,(
        ('rail',1,1,14,1),('rail',1,12,14,1),('rack',6,3,4,2),
        ('screen',6,5,4,1),('inlay',3,8,10,1),('lamp',3,4,1,1),
        ('lamp',12,4,1,1),('bench',6,10,4,1)),
        (11,7,'EXPERT_M','Aerial','I can hear the wind through the guy wires. Keep to the marked walkway when the tower shifts.')),
    TUNNEL: (25,13,0,(
        ('crate',4,2,3,3), ('crate',9,8,4,3), ('rack',10,2,3,3),
        ('crate',16,3,3,4), ('crate',19,9,3,2), ('inlay',2,6,13,1),
        ('console',14,4,1,1),('lamp',7,2,1,1),('lamp',21,2,1,1)),
        (7,8,'MAN_3','Sorter','The blue stripe leads past the sorting machine. Freight for the shop goes around the far side of the stacks.')),
    WAREHOUSE: (23,17,0,(
        ('crate',4,2,4,4),('crate',10,2,4,2),('crate',17,2,3,5),
        ('inlay',2,8,19,1),('desk',9,11,6,1),('table',3,11,3,2),
        ('rack',17,11,2,3),('lamp',8,11,1,1),('lamp',15,11,1,1),
        ('crate',11,6,2,1)),
        (12,10,'SAILOR','Freight','The stair at the back leads to the department store stockroom. The west stair takes you to the passage.')),
}


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    builder=Tiles()
    art=interior_set(builder)
    extra=exchange_art(builder)
    for x in (20,21):
        stair_pair(maps[CITY],(x,42),maps[TERMINAL],(x-11,14))
    def sign(n,x,y,label):
        maps[n]['bg_events'].append(dict(type='sign',x=x,y=y,elevation=0,
            player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',script=label))
    sign(CITY,18,43,'Canal_TerminalSign')
    say('Canal_TerminalSign','GLOBAL TERMINAL. Local storage and maps downstairs. Dispatch history and signal relay upstairs.', 'SIGN')
    for src,point,dst,landing in (
        (TERMINAL,(17,3),FLOOR2,(2,3)),(FLOOR2,(16,10),FLOOR3,(2,3)),
        ('GoldenrodRadioObservation',(16,4),RADIO,(2,3)),(RADIO,(18,9),AERIAL,(2,3)),
        ('GoldenrodUnderground',(25,8),TUNNEL,(2,4)),(TUNNEL,(22,5),WAREHOUSE,(2,8)),
        (WAREHOUSE,(20,3),'GoldenrodDepartmentStore_B1F',(19,5))):
        stair_pair(maps[src],point,maps[dst],landing)
        for n,(x,y) in ((src,point),(dst,landing)):
            if n not in OWNED:
                i=y*sizes[n][0]+x
                assert not tiles[n][i]&0xc00
                tiles[n][i]=art[0 if n.endswith('B1F') else 1,'stairs']
    scripts={}
    for name,(w,h,shade,plan,guide) in PLANS.items():
        m=maps[name]
        def block(key):
            return extra[key] if key in extra else art[shade,key]
        cells=[block('floor')]*(w*h)
        def rect(key,x,y,ww=1,hh=1):
            assert x>=0 and x+ww<=w and y>=0 and y+hh<=h
            for j in range(y,y+hh):
                cells[j*w+x:j*w+x+ww]=[block(key)]*ww
        rect('wall',0,0,w,2)
        rect('side',0,2,1,h-2)
        rect('side',w-1,2,1,h-2)
        rect('side',1,h-1,w-2)
        for item in plan:rect(*item)
        for e in m['warp_events']:
            x,y=e['x'],e['y']
            assert y==h-1 or not cells[y*w+x]&0xc00,(name,x,y)
            rect('exit' if y==h-1 else 'stairs',x,y)
        x,y,sprite,label,line=guide
        assert not cells[y*w+x]&0xc00,(name,x,y)
        m['object_events'].append(actor(x,y,sprite,'Canal_'+label))
        say('Canal_'+label,line)
        sizes[name]=(w,h)
        tiles[name]=cells
        register_layout(m,layouts,by_layout,w,h,'gTileset_LedgerGoldenrodInterior',
                        'gTileset_GenericBuilding',write,block('void'))
        scripts[name]=f'{name}_MapScripts::\n    .byte 0\n'
    for n,x,y,s in ((TERMINAL,3,5,'EventScript_PC'),(TERMINAL,16,5,'Johto_AtlasBoard'),
                    (FLOOR3,8,5,'Canal_Test'),(RADIO,10,6,'Canal_Chime'),
                    (TUNNEL,14,4,'Canal_Sort')):
        sign(n,x,y,s)
    for x,label,line in ((4,'Storm','Day one. Heavy snow on the ridge. Hold the trucks at the lake.'),
                         (9,'Storm2','Day two. The relay on the hill is down. Send paper slips by rail.'),
                         (14,'Storm3','Day three. All twelve crates signed for. Someone drew a sun next to the last signature.')):
        for xx in (x,x+1):
            for y in (6,7):sign(FLOOR2,xx,y,'Canal_'+label)
        say('Canal_'+label,line,'SIGN')
    say('Canal_Sort','The sorter reads the painted stripe on each crate. Blue for the shop, red for the platform.', 'SIGN')
    scripts[FLOOR3]+=r'''
Canal_Test::
    lockall
    msgbox Canal_TestText, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Canal_Done
    playse SE_PC_ON
    waitse
    delay 20
    playse SE_PC_LOGIN
    waitse
    msgbox Canal_Reply, MSGBOX_DEFAULT
Canal_Done:
    releaseall
    end
Canal_TestText:
    .string "Send a test pulse to the tower?$"
Canal_Reply:
    .string "Return signal received!\nAll three lamps are steady.$"
Canal_Chime::
    lockall
    playfanfare MUS_OBTAIN_ITEM
    waitfanfare
    releaseall
    end
'''
    return scripts
