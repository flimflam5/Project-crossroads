"""Compare donor and installed resources by RGB555 pixel, alpha and attribute."""
from PIL import Image
from build_hgss_route31_assets import ROOT, WESTERN, DONOR, OUT, SEAM_IDS, colors, metatile_slots, shorts


def validate():
    original=(DONOR/"johto_general_hns",DONOR/"cherrygrove_city_hns")
    installed=(ROOT/"data/tilesets/primary/general",ROOT/OUT)
    def reader(dirs,width,secondary_bank):
        tiles=[Image.open(d/"tiles.png") for d in dirs]
        defs=[shorts(d/"metatiles.bin") for d in dirs]
        pals=[colors(dirs[i>=secondary_bank]/"palettes"/f"{i:02}.pal") for i in range(13)]
        attrs=[shorts(d/"metatile_attributes.bin") for d in dirs]
        def inspect(id_):
            group,base=divmod(id_,width); output=[]
            for ref in defs[group][base*8:(base+1)*8]:
                layer,slot=divmod(ref&1023,width)
                x,y=slot%16*8,slot//16*8
                pixels=tiles[layer].crop((x,y,x+8,y+8))
                if ref&0x400:pixels=pixels.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if ref&0x800:pixels=pixels.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                palette=pals[ref>>12]
                output.extend(-1 if c==0 else palette[c] for c in pixels.tobytes())
            return output,attrs[group][base]
        return inspect
    old,new=reader(original,640,7),reader(installed,512,6)
    for source,destination in metatile_slots().items():
        pixels,attr=old(source);packed,new_attr=new(destination)
        assert pixels==packed,(source,destination,"pixel or transparency")
        wanted=(attr&~255) | {0xf0:0,0x69:0x60}.get(attr&255,attr&255)
        assert new_attr==wanted,(source,destination,"attribute")
    western=reader((installed[0],WESTERN),512,6)
    for id_ in SEAM_IDS:assert western(id_)==new(id_),("Cherrygrove boundary art",id_)
    print(f"PASS {len(metatile_slots())} complete RGB555 metatiles, transparency, attributes and {len(SEAM_IDS)} original boundary metatiles")


if __name__=="__main__":
    validate()
