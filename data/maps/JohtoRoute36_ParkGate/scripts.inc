JohtoRoute36_ParkGate_MapScripts::
    map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, Qa10_EcruteakCity_EastGate_ArrivalFacing_Table
    map_script MAP_SCRIPT_ON_RETURN_TO_FIELD, Qa10_EcruteakCity_EastGate_ArrivalFacing
    .byte 0

Route36Park_Attendant::
    msgbox Route36Park_Attendant_Text, MSGBOX_NPC
    end
Route36Park_Attendant_Text:
    .string "NATIONAL PARK is through\nthe west door.$"

Route36Park_Parkkeeper::
    msgbox Route36Park_Parkkeeper_Text, MSGBOX_NPC
    end
Route36Park_Parkkeeper_Text:
    .string "The east exit leads to\nROUTE 36.$"
