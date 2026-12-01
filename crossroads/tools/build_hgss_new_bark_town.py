"""HGSS New Bark core, its outdoor staircase, and the Black Ledger service road."""
import json
from build_hgss_new_bark_art import ROOT,layout
from build_hgss_new_bark_rooms import LAB,APARTMENT,HOME,WORK,NEIGHBOR,mid,sign
from build_hgss_route32_center import warp,visitor

WIDTH, HEIGHT = 48,44
DX = 2  # two extra General-only columns for Emerald's scrolling neighbor buffer
TOWN='NewBarkTown'
TERRAIN=ROOT/'crossroads/hgss/canonical_events/johto-outdoor-geometry.json'
DOORS = (
    (8,32,'NewBarkTown_PokemonCenter_1F'),(22,38,'NewBarkTown_Mart'),
    (35,32,'NewBarkTown_Gym'),(23+DX,12,HOME),(7+DX,21,WORK),
    (12+DX,9,LAB),(44,18,'TohjoFalls_1F'),(16+DX,8,APARTMENT),(18+DX,23,NEIGHBOR),
)
# Store the retained service façades as individual source cells. They are
# copied from the last pre-HGSS city, revision 468e0aba. Do not read back
# generated map.bin: doing so would lose the relocated market on a second run.
SERVICES = {
    (7, 29): [
        [0x3048, 0x3049, 0x304a, 0x304b],
        [0x0450, 0x0451, 0x0452, 0x0453],
        [0x0458, 0x0459, 0x045a, 0x045b],
        [0x0460, 0x0461, 0x0462, 0x0463],
    ],
    (21, 35): [
        [0x3028, 0x3029, 0x3029, 0x302b],
        [0x0430, 0x0431, 0x0432, 0x0433],
        [0x0438, 0x0439, 0x043a, 0x043b],
        [0x0460, 0x0441, 0x0442, 0x0443],
    ],
    (34, 29): [
        [0x32c0, 0x32c1, 0x32c1, 0x32c2],
        [0x06c8, 0x06c9, 0x06c9, 0x06ca],
        [0x06d0, 0x06d4, 0x06d1, 0x06d2],
        [0x0420, 0x06dc, 0x0413, 0x0422],
    ],
    (43, 16): [
        [0x0471, 0x0471, 0x0475],
        [0x047c, 0x0464, 0x047d],
        [0x0474, 0x00a7, 0x0491],
    ],
}


def town_scene():
    area=json.loads(TERRAIN.read_text())['areas']['MAP_NEW_BARK']
    grid=area['cells'][0]['permissions']
    donor=layout('NewBarkTown')
    cells=[0x400+(0x1d4,0x1d5,0x1dc,0x1dd)[(i//WIDTH%2)*2+i%WIDTH%2] for i in range(WIDTH*HEIGHT)]
    def raw(x,y,value):cells[y*WIDTH+x]=value
    def source(sx,sy,x,y,bits=0x400,behavior=0):
        cells[y*WIDTH+x]=(donor[sy*30+sx]&1023,behavior,bits)
    def forest(x,y):
        return 0x400+(0x1d4,0x1d5,0x1dc,0x1dd)[(y%2)*2+x%2]
    def native(x,y,p):
        if p==0x8006:return forest(x,y)
        if p&0x8000:return 0x4c6
        if p==21:return 0x1170
        return 0x3001
    def square(x,y,w,h,value):
        for yy in range(y,y+h):
            for xx in range(x,x+w):raw(xx,yy,value)
    for y in range(32):
        for x in range(32+DX):
            ox=max(0,x-DX)
            p=grid[y*32+ox];raw(x,y,native(x,y,p))
            if p==0 and x>=7:
                # The donor's light grass path has all corners and shoulders.
                def ispath(a,b):return 0<=a<32 and 0<=b<32 and grid[b*32+a]==0
                west,east,north,south=(x>7 and ispath(ox-1,y),ispath(ox+1,y),ispath(ox,y-1),ispath(ox,y+1))
                tile=(189 if not west else 191 if not east else 190) if not north else (205 if not west else 207 if not east else 206) if not south else (197 if not west else 199 if not east else 198)
                cells[y*WIDTH+x]=(tile,0,0x3000)
    # The DS mesh behind the eastern home has a strip of nominal grass
    # isolated by its building model. Close that inaccessible back edge.
    for y in range(8,13):raw(29,y,forest(29,y))
    # Reproduce donor roof and both functional exits of Elm's wider DS lab.
    # Keep both ends of the donor building intact. Two infill columns
    # repeat its plain roof/window/siding between the laboratory and stairs.
    for j,sx in enumerate((8,9,10,None,None,11,12,13)):
        for i in range(5):
            part=sx if sx is not None else (11,11,10,9,11)[i]
            sy=5 if sx is None and i==1 else 5+i
            source(part,sy,12+j,5+i)
    # Drop the outside door one row at the HGSS landing while keeping its
    # roofline level. A matching stair tread continues to the garden below.
    for x in (18,19):
        sx=12+x-18
        source(sx,6,x,7)
        source(sx,7,x,8)
        source(sx,8,x,9)
        source(sx,9,x,10)
    for sx,sy,w,h,dx,dy in ((18,7,5,5,23,8),(2,18,5,4,7,18),(13,17,5,5,18,19)):
        for y in range(h):
            for x in range(w):source(sx+x,sy+y,dx+x,dy+y)
    # Front flower boxes and doorstep shadow are one cell below each façade.
    for sx,sy,dx,dy in ((18,12,23,13),(2,22,7,22),(13,22,18,24)):
        for i in range(5):
            if i in (0,4):source(sx+i,sy,dx+i,dy)
    # The DS apartment stair has its own exterior landing and is reached by
    # climbing the visible two-cell flight, independently of the lab lobby.
    for x,y in ((18,9),(18,10)):
        id,beh,_=cells[y*WIDTH+x];cells[y*WIDTH+x]=(id,beh,0x3000)
    for x,y,name in DOORS:
        if name in (LAB,APARTMENT,HOME,WORK,NEIGHBOR):
            id,_,_=cells[y*WIDTH+x];cells[y*WIDTH+x]=(id,0x60,0x3000)
    # The original clinic, market, hall and Tohjo shore passage remain open.
    # Keep the old clinic/blackout landing and the old cave entrance/return.
    square(2,31,40,10,0x3001);square(15,27,3,10,0x3202)
    square(6,33,31,2,0x3202);square(15,38,9,2,0x3202)
    square(39,18,6,17,0x3001);square(36,33,7,2,0x3202)
    square(42,19,3,15,0x3202)
    # Connect the canonical bay to the existing shore using tucked-in banks
    # and a cliff shelf at the falls, with water on both sides of its mouth.
    square(34,14,13,5,0x1170)
    for xx in range(33,48):
        for yy in (13,19):
            if yy==19 and xx>=39:continue
            raw(xx,yy,0x479 if yy==13 else forest(xx,yy))
    for xx in range(39,47):raw(xx,15,0x479)
    for yy in (16,17,18):
        for xx in range(39,43):raw(xx,yy,0x47c if yy!=18 else 0x479)
    for (x,y),rows in SERVICES.items():
        for j,row in enumerate(rows):
            for i,v in enumerate(row):raw(x+i,y+j,(v&1023)|0x400 if j==0 else v)
    signs=[(13+DX,16,'Johto_NewBarkTown_Sign'),
           (7,33,'Johto_NewBarkTown_PokemonCenter_1F_Plaque'),(6,33,'Johto_AtlasBoard'),
           (21,39,'Johto_NewBarkTown_Mart_Plaque'),(34,33,'Johto_NewBarkTown_Gym_Plaque'),
           (21+DX,12,'Johto_NewBarkTown_Residence_Plaque'),(7,22,'Johto_NewBarkTown_Workshop_Plaque'),
           (10+DX,9,'Johto_NewBarkLab_Entrance'),(42,19,'Johto_TohjoFalls_Mouth0'),
           (16+DX,23,'NewBarkTown_NeighborPlaque')]
    # Three plaques are mounted directly on the front wall. Preserve
    # the donor siding and complement its native-looking enamel plaque.
    for x,y,label in signs:
        if label not in ('Johto_NewBarkLab_Entrance','Johto_NewBarkTown_Residence_Plaque','NewBarkTown_NeighborPlaque'):
            raw(x,y,0x403)
    objects=[visitor(13,15,'WOMAN_3','Johto_NewBarkTown_Resident'),visitor(45,20,'SAILOR','Johto_TestDesk'),
             visitor(15,24,'MAN_1','Johto_NewBarkTown_Local0'),visitor(26,20,'WOMAN_5','Johto_NewBarkTown_Local1'),
             visitor(27,33,'EXPERT_M','Johto_NewBarkTown_Local2')]
    # Sailor stands on the quay with approach tiles on three sides.
    square(44,20,2,2,0x3202)
    return dict(cells=cells,objects=objects,signs=[sign(*s) for s in signs],
                warps=[warp(x,y,mid(n),1 if n=='TohjoFalls_1F' else 0) for x,y,n in DOORS],
                lines={'NewBarkTown_NeighborPlaque':'The house beside the bay.'},artset='Town',w=WIDTH,h=HEIGHT)
