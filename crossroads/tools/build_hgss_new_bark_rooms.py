"""Project New Bark's seven accessible HGSS floors into their furnished donor rooms."""
import json

from build_hgss_new_bark_art import ROOT, layout
from build_hgss_route32_center import visitor, warp
from hgss_room_projection import project

LAB = 'NewBarkLab'
APARTMENT = 'NewBarkLab_2F'
HOME = 'NewBarkTown_Residence'
BED = 'NewBarkTown_Residence_2F'
WORK = 'NewBarkTown_Workshop'
NEIGHBOR = 'NewBarkTown_NeighborHouse'
NEIGHBOR_BED = 'NewBarkTown_NeighborHouse_2F'
NEW = (APARTMENT, BED, NEIGHBOR, NEIGHBOR_BED)
ROOMS = {
    LAB: ('ELMS_LAB_1F','Lab'), APARTMENT: ('ELMS_LAB_2F','Lab'),
    HOME: ('PLAYER_HOUSE_1F','Home'), BED: ('PLAYER_HOUSE_2F','Home'),
    WORK: ('SOUTHWEST_HOUSE','Lab'), NEIGHBOR: ('RIVAL_HOUSE_1F','Home'),
    NEIGHBOR_BED: ('RIVAL_HOUSE_2F','Home'),
}
PREFIX='MAP_NEW_BARK_'
REF=json.loads((ROOT/'crossroads/hgss/canonical_events/new-bark-geometry.json').read_text())
EXTERIOR_INDICES=(5,3,4,8,7)


def mid(name):
    from build_johto_network import sym
    return 'MAP_'+sym(name)


def sign(x,y,script):
    return dict(type='sign',x=x,y=y,elevation=0,player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',script=script)


def scene(name):
    suffix,artset=ROOMS[name]
    f=REF[PREFIX+suffix];proj=project(PREFIX+suffix,facts=REF)
    w,h=proj['width'],proj['height']
    walk=proj['walkable']
    # Metatile 8 is the donor's dark cutaway. All packed entries carry an
    # explicit Emerald behavior independent of any donor progression flags.
    cells=[(8,0)]*(w*h)
    def strip(sx,sy,count,rows,dx,dy):
        assert 0<=dx<=w-count and 0<=dy<=h-rows,(name,dx,dy)
        for yy in range(rows):
            for xx in range(count):
                i=(dy+yy)*w+dx+xx
                cells[i]=(donor[(sy+yy)*dw+sx+xx]&1023,0)
    def fill(x,y,width,height,t):
        for yy in range(y,y+height):
            for xx in range(x,x+width):
                cells[yy*w+xx]=(t,0)
    if name==LAB:
        donor=layout('NewBarkTown_Lab');dw=40
        fill(1,3,12,12,649)
        strip(1,0,11,3,1,2)
        strip(10,0,1,3,12,2)
        # Mid-room research stacks form the two DS shelf banks.
        for dx in (1,7,9,11):strip(8,7,2,3,dx,8)
        for x in (1,12):strip(1,11,1,2,x,13)
        strip(5,12,3,1,3,14)
    elif name==APARTMENT or name==WORK:
        donor=layout('NewBarkTown_House1');dw=13
        fill(0 if name==WORK else 1,3,w if name==WORK else w-2,h-4,265)
        strip(0,0,10,3,0 if name==WORK else 1,1)
        if name==APARTMENT:
            strip(8,0,3,3,10,1)
            strip(4,3,6,4,4,7)
            for xx in (1,12):strip(0,7,1,2,xx,11)
            # Side landing for the lab's *outside* staircase.
            strip(4,8,1,1,12,6)
        else:
            strip(10,0,1,3,10,1)
            strip(4,3,6,4,4,4)
            for xx in (0,10):strip(0,7,1,2,xx,7)
            strip(3,8,3,1,3,8)
    elif name in (HOME,NEIGHBOR):
        donor=layout('NewBarkTown_PlayersHouse_1F');dw=17
        fill(1,3,w-2,8,169)
        strip(1,0,3,3,1,1)
        strip(5,0,5,3,5,1)
        strip(2,0,3,3,10,1)
        # The DS flight is in the northwest, reversed from the donor room.
        strip(10,1,3,3,2,2)
        strip(4,3,6,4,5,6)
        for xx in (1,11):strip(1,7,1,2,xx,9)
        strip(8,8,3,1,2,10)
    else:
        donor=layout('NewBarkTown_PlayersHouse_2F');dw=11
        fill(1,4,w-2,7,169)
        strip(0,0,6,3,1,2)
        strip(1,0,4,3,7,2)
        strip(6,2,3,2,2,3)
        strip(0,5,3,3,1,8)
        if name==BED:
            strip(0,0,3,2,8,2)
        else:
            # Stable DS geometry shared by the neighboring bedroom. Place
            # its own desk, window and shelves while retaining its open floor.
            strip(3,0,4,2,7,2)
    warps=[]
    reverse={PREFIX+s:n for n,(s,k) in ROOMS.items()}
    for event in f['warps']:
        x,y=event['x'],event['z']
        if event['header']=='MAP_NEW_BARK':
            target='MAP_NEW_BARK_TOWN';idx=EXTERIOR_INDICES[event['anchor']]
            behavior=0x62 if name==APARTMENT else 0x65
        else:
            target=mid(reverse[event['header']]);idx=event['anchor'];behavior=0x61
        cells[y*w+x]=(cells[y*w+x][0],behavior)
        warps.append(warp(x,y,target,idx))
    if name in (HOME,NEIGHBOR):
        # Only center tile of the three-wide runner is the rug opening.
        # Runner edges are native floor (same as their adjacent floor).
        for x in (2,4):cells[10*w+x]=(169,0)
    if name in (LAB,WORK):
        x,y=warps[0]['x'],warps[0]['y']
        floor=649 if name==LAB else 265
        for k in (x-1,x+1):cells[y*w+k]=(floor,0)
    objects=[]; signs=[];lines={}
    def npc(x,y,sprite,scr,text=None):
        assert (x,y) in walk,(name,x,y)
        if text:lines[scr]=text
        objects.append(visitor(x,y,sprite,scr))
    if name==LAB:
        npc(6,5,'SCIENTIST_1','Johto_NewBarkLab_Guide')
        npc(9,12,'SCIENTIST_2','NewBarkLab_Assistant','We compare the field notes here\\nwith samples from around JOHTO.')
        signs.append(sign(8,10,'NewBarkLab_Shelf'));lines['NewBarkLab_Shelf']='Survey notebooks are sorted by\\nroute and collection date.'
    elif name==APARTMENT:
        npc(7,5,'WOMAN_1','NewBarkLab_Family','The outside stairs lead straight\\nup to our apartment.')
        npc(3,9,'LITTLE_BOY','NewBarkLab_Child','I like watching the water from\\nthe window.')
    elif name==WORK:
        npc(5,5,'WOMAN_3','NewBarkWorkshop_Occupant','I keep the porch tools here.\\nSalt air is hard on the hinges.')
        signs.append(sign(7,5,'Johto_NewBarkTown_Workshop_Notes'))
    elif name==HOME:
        npc(6,7,'WOMAN_5','Johto_NewBarkTown_Rest')
    elif name==NEIGHBOR:
        npc(6,7,'MAN_1','NewBarkNeighbor_Parent','My family has lived beside this\\nbay for years.')
    elif name==NEIGHBOR_BED:
        npc(7,7,'GIRL_2','NewBarkNeighbor_Resident','MARILL likes the cool breeze\\nthat comes off the bay.')
        npc(4,6,'SPECIES(MARILL)','NewBarkNeighbor_Marill','MARILL: Ma-rill!')
    else:
        signs.append(sign(6,4,'NewBarkBedroom_Desk'));lines['NewBarkBedroom_Desk']='A notebook lies open beside\\nthe desk lamp.'
    return dict(w=w,h=h,cells=cells,walk=walk,warps=warps,objects=objects,signs=signs,lines=lines,artset=artset)
