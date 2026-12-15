"""Run with mahogany_highland_smoke.py --district on a copied battery."""
import subprocess
import tempfile
from pathlib import Path

from build_johto_mahogany import LAKE, RIDGE, ROAD, TOWN, YARD
from build_johto_underworks import BALANCE, BRIDGE, FISH, GATE, GYM, HIDEOUT, ICE


def tour(game,capture,save_reload,interact,connection,out):
    current,pos,walk,frames,warp,maps,lib,read,key = (
        game[k] for k in ("current","pos","walk","frames","warp","maps","lib","read","key"))
    # Pathfinding uses the dry perimeter. Enter the rink with explicit button
    # presses so forced motion is checked at its actual stopping cell.
    safe=game["safe"]
    game["safe"]=lambda n,p:safe(n,p) and game["behavior"](n,*p)!=0x20
    game["go"](LAKE)

    def through(index,destination,arrival,leave):
        source=current()
        portal=maps[source]["warp_events"][index]
        back=maps[destination]["warp_events"][int(portal["dest_warp_id"])]
        behavior=game["behavior"](destination,back["x"],back["y"])
        assert warp(index)[1]==destination
        assert pos()==arrival,(current(),pos(),arrival)
        player=read(game["syms"]["gPlayerAvatar"]+5,1)
        facing=read(game["syms"]["gObjectEvents"]+player*36+0x18,1)&15
        if behavior in (0x60,0x69,0x65):
            assert facing==(2 if behavior==0x65 else 1),(source,destination,arrival,facing)
        walk(leave)
        assert pos()==leave and current()==destination
        game["warp_trials"][-1].update(exact_arrival=True,facing=facing,walking_away=leave)

    def bump(point,button):
        walk(point)
        n=current()
        frames(36,button)
        frames(36)
        assert current()==n and pos()==point,(n,point,button,pos())
        assert not read("sLockFieldControls",1)

    def take_gate(room,index,base):
        # Start a column to one side, then move horizontally onto the apron.
        outdoor=current()
        leaf=index-base
        e=maps[outdoor]["warp_events"][index]
        x,y=e["x"],e["y"]
        if not leaf:
            interact(x-1,y+1,64,(x-1,y+2))
        walk((x+1-2*leaf,y+1))
        walk((x,y+1))
        back=int(e["dest_warp_id"])
        row=11 if back<2 else 2
        through(index,room,(6+leaf,11 if row==11 else 3),(6+leaf,10 if row==11 else 4))
        if leaf==0:
            interact(8,2,64,(8,3))
            npc=maps[room]["object_events"][0]
            interact(npc["x"],4,16,(npc["x"]-1,4))
        walk((7-leaf,10 if row==11 else 3))
        walk((6+leaf,10 if row==11 else 3))
        capture(f"{room}-side-{back}")
        through(back,outdoor,(x,y+1),(x,y+2))

    walk((10,8))
    capture("lake")
    interact(9,7,64,(9,8))
    through(1,FISH,(6,10),(6,9))
    interact(5,4,64,(5,5))
    interact(10,2,64,(10,3))
    bump((8,7),64)
    capture("cottage")
    through(0,LAKE,(10,7),(10,8))
    connection(RIDGE)
    walk((20,13))
    capture("gate")
    for i,room in ((4,BRIDGE),(2,BRIDGE),(0,GATE)):
        for lane in (0,1):
            take_gate(room,i+lane,i)
    for point in ((7,13),(7,20),(17,15),(15,22),(23,12)):
        walk(point)
    walk((15,23))
    capture("false-wall")
    through(0,GATE,(6,3),(6,4))
    through(0,TOWN,(29,11),(29,12))
    for lane in (0,1):
        take_gate(GATE,7+lane,7)
    walk((30,12))
    capture("town")
    # Push against all accessible north roof cells, including the originally
    # permeable four-tile bands on the Mart, Center, home and workshop.
    count=0
    for left,y in ((7,7),(20,7),(34,7),(33,29),(28,8),(38,26)):
        for x in range(left,left+4):
            if game["safe"](TOWN,(x,y-1)):
                bump((x,y-1),128)
                count+=1
                if (x,y) in ((9,7),(22,7),(36,7),(35,29)):
                    capture({9:"home",22:"mart",36:"workshop",35:"center"}[x]+"-roof")
    assert count==24
    capture("roof-blocks",blocked=count)
    bump((38,18),16)
    capture("steps")
    bump((42,38),32)
    capture("half-tree")
    walk((25,38))
    capture("bush")
    for p in ((23,38),(24,38),(24,39),(42,32),(43,32),(16,28)):
        walk(p)
    through(6,YARD,(6,10),(6,9))
    walk((3,8))
    capture("shop")
    interact(4,2,64,(4,3))
    a,b,c=HIDEOUT
    through(1,a,(3,3),(3,4))
    interact(5,3,64,(5,4))
    interact(6,4,32,(7,4))
    interact(22,8,64,(22,9))
    bump((5,7),64)
    capture("stores")
    through(1,b,(22,14),(22,13))
    interact(19,2,64,(19,3))
    interact(11,8,64,(11,9))
    capture("relay")
    interact(15,14,128,(15,13))
    through(1,c,(3,14),(3,13))
    interact(6,8,64,(6,9))
    capture("stacks")
    interact(17,3,32,(18,3))
    interact(16,15,64,(16,16))
    interact(15,7,64,(15,8),close_text=False)
    capture("tape-menu")
    key(1)
    frames(180)
    assert read("sLockFieldControls",1)
    capture("tape-play")
    game["close"]()
    save_reload("archive-save")
    through(1,b,(22,3),(22,4))
    through(2,c,(22,3),(22,4))
    through(0,b,(3,14),(3,13))
    through(0,a,(22,14),(22,13))
    through(0,YARD,(2,8),(2,9))
    through(0,TOWN,(40,29),(40,30))
    for x in range(8,14):
        bump((x,30),128)
    for x in (7,14):
        bump((x,31),128)
    capture("gym-roof",blocked=8)
    through(2,GYM,(6,19),(6,18))
    through(2,BALANCE,(3,3),(3,4))
    interact(5,2,64,(5,3))
    interact(15,3,64,(15,4))
    with tempfile.TemporaryDirectory(prefix="mahogany-rink-") as tmp:
        seq=0

        def film(count,button=0):
            nonlocal seq
            for _ in range(count):
                frames(4,button)
                assert lib.emu_image(str(Path(tmp)/f"{seq:04d}.png").encode())
                seq+=1

        def slide(start,button,end):
            walk(start)
            film(10)
            film(4,button)
            film(35)
            assert pos()==end,(current(),start,pos(),end)

        slide((4,5),16,(11,5))
        capture("balance-slide")
        slide((15,8),32,(7,8))
        through(1,ICE,(3,3),(3,4))
        interact(5,2,64,(5,3))
        interact(15,3,64,(15,4))
        interact(16,11,64,(16,12))
        slide((4,6),16,(7,6))
        capture("rink-turn")
        slide((7,6),128,(7,9))
        capture("rink-stop")
        slide((7,9),32,(4,9))
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate","15",
                        "-i",str(Path(tmp)/"%04d.png"),"-vf","scale=480:320:flags=neighbor",
                        "-pix_fmt","yuv420p","-movflags","+faststart",str(out/"ice-courts.mp4")],
                       check=True)
    through(0,BALANCE,(16,12),(16,11))
    through(0,GYM,(9,3),(9,4))
    through(1,TOWN,(11,35),(11,36))
    connection(ROAD)
    for point in ((21,20),(37,19),(25,13),(24,15),(9,19),(40,9),(51,16),(44,20)):
        walk(point)
    connection(TOWN)
    connection(RIDGE)
    connection(LAKE)
    capture("north-return")
