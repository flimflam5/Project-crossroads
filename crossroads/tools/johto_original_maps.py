"""Integrate original Black Ledger maps without disturbing the legacy map tables."""
import importlib
import json
from pathlib import Path
import re
import struct
from subprocess import check_output

ROOT = Path(__file__).resolve().parents[2]
BASELINE = '189325b4ed2b00ce86f36b7bf2413ad5faf32459'
MODULES = ('goldenrod', 'forest', 'coast', 'mahogany', 'safari', 'mountains', 'frontier', 'tohjo',
           'exchange', 'athletics', 'underworks', 'summit', 'tidelands', 'courts', 'habitats', 'woodgate')

# The two shipping groups are frozen. Each WarpData index is a signed byte,
# and 127 denotes a dynamic warp. Keep space for future additions in group 77.
DISTRICTS = 'gMapGroup_CrossroadsJohtoDistricts'
def location(linear):
    assert 0 <= linear < 240 + 127
    if linear >= 240:
        return 77, linear-240
    return (76, linear-127) if linear >= 127 else (75, linear)


def registered(groups):
    result = {}
    for number, key in enumerate(('gMapGroup_CrossroadsOlivine',
                                  'gMapGroup_CrossroadsJohtoExpansion', DISTRICTS), 75):
        if key not in groups:
            continue
        assert groups['group_order'][number] == key and len(groups[key]) <= 127
        for index, name in enumerate(groups[key]):
            assert name not in result and location(len(result)) == (number,index)
            result[name] = number,index
    return result


def available():
    return tuple(importlib.import_module('build_johto_' + suffix) for suffix in MODULES
                 if (Path(__file__).parent / f'build_johto_{suffix}.py').is_file())


def append_plans(plans, modules):
    existing = {p['name'] for p in plans}
    for module in modules:
        for name, parent in module.NEW:
            if name not in existing:
                plans.append(dict(name=name, parent=parent, kind='original', cluster='west',
                                  status='runtime-review-pending'))
                existing.add(name)


def layout_name(name):
    return re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', name).upper()


def baseline_file(path):
    return check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)


def baseline_header(name):
    return json.loads(baseline_file(f'data/maps/{name}/map.json'))


def unpack(blob):
    return struct.unpack(f'<{len(blob)//2}H', blob)


def pack(values):
    return struct.pack(f'<{len(values)}H', *values)


def actor(x, y, graphic, script, facing='DOWN'):
    return dict(graphics_id='OBJ_EVENT_GFX_'+graphic, x=x, y=y, elevation=3,
                movement_type='MOVEMENT_TYPE_FACE_'+facing, movement_range_x=0,
                movement_range_y=0, trainer_type='TRAINER_TYPE_NONE',
                trainer_sight_or_berry_tree_id='0', script=script, flag='0')


def portal(x, y, map_id, ordinal):
    return dict(x=x,y=y,elevation=0,dest_map=map_id,dest_warp_id=str(ordinal))


def new_header(name, section, music, *, outdoor=False):
    return dict(id='MAP_'+layout_name(name), name=name,
                layout='LAYOUT_LEDGER_'+layout_name(name), music=music, region='REGION_HOENN',
                region_map_section=section, requires_flash=False,
                weather='WEATHER_SUNNY' if outdoor else 'WEATHER_NONE',
                map_type='MAP_TYPE_ROUTE' if outdoor else 'MAP_TYPE_INDOOR', allow_cycling=outdoor,
                allow_escaping=False, allow_running=True, show_map_name=outdoor,
                battle_scene='MAP_BATTLE_SCENE_NORMAL', connections=None,
                object_events=[], warp_events=[], coord_events=[], bg_events=[])


def register_layout(header, layouts, by_layout, width, height, primary, secondary, write, border):
    name = header['name']
    layout = dict(id=header['layout'], name='Ledger'+name+'_Layout', width=width, height=height,
                  primary_tileset=primary, secondary_tileset=secondary,
                  border_filepath=f'data/layouts/Ledger{name}/border.bin',
                  blockdata_filepath=f'data/layouts/Ledger{name}/map.bin',
                  layout_version='emerald')
    existing = by_layout.get(layout['id'])
    if existing is None:
        layouts.append(layout)
        by_layout[layout['id']] = layout
    else:
        assert existing == layout, (name, existing, layout)
    write(layout['border_filepath'], pack([border]*4))
    return layout


def stair_pair(first, from_xy, second, to_xy):
    a = first['warp_events']
    b = second['warp_events']
    a.append(portal(*from_xy, second['id'], len(b)))
    b.append(portal(*to_xy, first['id'], len(a)-1))


def write_save_cases(maps, owned, new_names, write):
    """Keep save handling in sync with the exact rebuilt set and moved local actors."""
    cases = ''.join(f'    case {maps[name]["id"]}:\n'
                    f'        return gMapHeader.mapLayoutId == {maps[name]["layout"]};\n'
                    for name in sorted(owned))
    write('src/data/johto_original_map_cases.inc',cases)
    moved = []
    for name in sorted(owned-set(new_names)):
        old = baseline_header(name)
        new = maps[name]
        actors = []
        for i,(former,current) in enumerate(zip(old['object_events'],new['object_events']),1):
            if former['script'] != current['script']:
                continue
            old_xy=(former['x'],former['y'])
            new_xy=(current['x'],current['y'])
            if old_xy != new_xy and former['movement_type'].startswith('MOVEMENT_TYPE_FACE_'):
                actors.append(f'        MigrateStationaryActor({i}, {old_xy[0]}, {old_xy[1]}, '
                              f'{new_xy[0]}, {new_xy[1]}, {current["graphics_id"]}, {current["movement_type"]});\n')
        if actors:
            moved.append(f'    case {new["id"]}:\n'+''.join(actors)+'        break;\n')
    write('src/data/johto_original_actor_moves.inc',''.join(moved))
