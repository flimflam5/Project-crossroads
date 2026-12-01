"""Check New Bark DS permission masks, all warp returns and approach corridors."""
import json
from collections import deque

from build_hgss_new_bark import OWNED
from build_hgss_new_bark_art import ROOT,words
from build_hgss_new_bark_rooms import ROOMS,scene,mid
from build_hgss_new_bark_town import TOWN,DOORS


def main():
    maps={p.parent.name:json.loads(p.read_text()) for p in (ROOT/'data/maps').glob('*/map.json')}
    names={m['id']:n for n,m in maps.items()}
    layouts={l['id']:l for l in json.loads((ROOT/'data/layouts/layouts.json').read_text())['layouts']}
    for name in sorted(OWNED):
        m=maps[name];l=layouts[m['layout']];cells=words(ROOT/l['blockdata_filepath']);w=l['width']
        dry={(i%w,i//w) for i,c in enumerate(cells) if not c&0xc00 and c>>12==3}
        anchors={(e['x'],e['y']) for e in m['warp_events']}
        npcs={(e['x'],e['y']) for e in m['object_events']}
        assert npcs<=dry,(name,'NPC in collision',npcs-dry)
        assert not npcs&anchors
        spawn=(8,33) if name==TOWN else next(iter(sorted(dry-anchors-npcs)))
        q=deque([spawn]);seen={spawn};walk=(dry|{p for p in anchors if not cells[p[1]*w+p[0]]&0xc00})-npcs
        def near(x,y):return [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]
        while q:
            for pos in near(*q.popleft()):
                if pos in walk and pos not in seen:
                    seen.add(pos);q.append(pos)
        blocked_doors={(x,y) for x,y in anchors if (x,y+1) in seen and cells[y*w+x]&0xc00 and (x,y) in {(8,32),(22,38),(35,32)} and name==TOWN}
        assert walk<=seen,(name,'isolated dry cells',walk-seen)
        assert anchors<=seen|blocked_doors,(name,'unreachable doors',anchors-seen-blocked_doors)
        for s in m['bg_events']+m['object_events']:
            assert any(p in seen for p in near(s['x'],s['y'])),(name,s['script'],'unreachable')
        for i,e in enumerate(m['warp_events']):
            dest=maps[names[e['dest_map']]]
            back=dest['warp_events'][int(e['dest_warp_id'])]
            assert back['dest_map']==m['id'],(name,i,'wrong return map')
            assert int(back['dest_warp_id'])==i,(name,i,'wrong return threshold')
            assert any(p in seen-anchors for p in near(e['x'],e['y'])),(name,i,'no run-out')
        if name in ROOMS:
            s=scene(name)
            assert dry==s['walk']
            assert anchors=={(e['x'],e['y']) for e in s['warps']}
        print(name,len(dry),'dry tiles,',len(anchors),'reachable and reciprocal thresholds')
    t=maps[TOWN]
    assert [(e['x'],e['y'],e['dest_map']) for e in t['warp_events']]==[(x,y,mid(n)) for x,y,n in DOORS]
    route=maps['JohtoRoute29'];back=next(e for e in route['connections'] if e['map']==t['id'])
    assert back['offset']==-t['connections'][0]['offset']
    town=words(ROOT/layouts[t['layout']]['blockdata_filepath'])
    for x in range(7):
        for y in range(5,26):
            assert (town[y*48+x]&1023)<512,(x,y,'private metatile visible across Route 29 seam')
    heal=next(h for h in json.loads((ROOT/'src/data/heal_locations.json').read_text())['heal_locations'] if h['id']=='HEAL_LOCATION_NEW_BARK_TOWN')
    assert (heal['x'],heal['y'])==(8,33) and heal['respawn_map']=='MAP_NEW_BARK_TOWN_POKEMON_CENTER_1_F'

if __name__=='__main__':main()
