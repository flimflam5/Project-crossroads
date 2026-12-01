JohtoRoute32_PokemonCenter_1F_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Route32Center_OnTransition
    map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
    .byte 0

Route32Center_OnTransition::
    setrespawn HEAL_LOCATION_JOHTO_ROUTE32
    end

Route32Center_Nurse::
    setvar VAR_0x800B, LOCALID_JOHTO_ROUTE32_NURSE
    call Common_EventScript_PkmnCenterNurse
    waitmessage
    waitbuttonpress
    release
    end

Route32Center_Fisher::
    msgbox Route32Center_FisherText, MSGBOX_NPC
    end
Route32Center_FisherText:
    .string "See the pier up the road?\n"
    .string "I fish off the far end.$"

Route32Center_Walker::
    msgbox Route32Center_WalkerText, MSGBOX_NPC
    end
Route32Center_WalkerText:
    .string "Which item should my POKéMON\n"
    .string "hold for the walk through the cave?$"

Route32Center_Collector::
    msgbox Route32Center_CollectorText, MSGBOX_NPC
    end
Route32Center_CollectorText:
    .string "I collect APRICORNS. Have you\n"
    .string "seen the trees near AZALEA?$"
