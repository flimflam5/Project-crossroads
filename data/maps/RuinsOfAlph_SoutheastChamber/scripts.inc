RuinsOfAlph_SoutheastChamber_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, RuinsOfAlph_SoutheastChamber_OnTransition
    .byte 0
RuinsOfAlph_SoutheastChamber_OnTransition::
    special Crossroads_AlphSetChamberReturn
    end
RuinsOfAlph_SoutheastChamber_Puzzle::
    lockall
    fadescreen FADE_TO_BLACK
    setvar VAR_0x8004, 2
    setvar VAR_0x8005, FALSE
    special DoSlidingPuzzle
    goto_if_eq VAR_RESULT, TRUE, RuinsOfAlph_SoutheastChamber_Puzzle_Success
    releaseall
    end
RuinsOfAlph_SoutheastChamber_Puzzle_Success::
    warp MAP_RUINS_OF_ALPH_UNDERGROUND_HALL, 25, 42
    waitstate
    releaseall
    end

RuinsOfAlph_SoutheastChamber_HiddenGate::
    msgbox RuinsOfAlph_SoutheastChamber_HiddenGate_Text, MSGBOX_SIGN
    end
RuinsOfAlph_SoutheastChamber_HiddenGate_Text:
    .string "FLASH\n"
    .string "The HIVE BADGE is needed.$"
RuinsOfAlph_SoutheastChamber_FlashUsed::
    lockall
    goto_if_unset FLAG_BADGE02_GET, RuinsOfAlph_SoutheastChamber_FlashNeedsBadge
    setmetatile 5, 1, 40, FALSE
    special DrawWholeMapView
    releaseall
    end
RuinsOfAlph_SoutheastChamber_FlashNeedsBadge::
    msgbox RuinsOfAlph_SoutheastChamber_FlashNeedsBadge_Text, MSGBOX_DEFAULT
    releaseall
    end
RuinsOfAlph_SoutheastChamber_FlashNeedsBadge_Text:
    .string "FLASH can open this wall only\n"
    .string "with the HIVE BADGE.$"
