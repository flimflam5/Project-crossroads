RuinsOfAlph_NortheastChamber_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, RuinsOfAlph_NortheastChamber_OnTransition
    .byte 0
RuinsOfAlph_NortheastChamber_OnTransition::
    special Crossroads_AlphSetChamberReturn
    end
RuinsOfAlph_NortheastChamber_Puzzle::
    lockall
    fadescreen FADE_TO_BLACK
    setvar VAR_0x8004, 0
    setvar VAR_0x8005, FALSE
    special DoSlidingPuzzle
    goto_if_eq VAR_RESULT, TRUE, RuinsOfAlph_NortheastChamber_Puzzle_Success
    releaseall
    end
RuinsOfAlph_NortheastChamber_Puzzle_Success::
    warp MAP_RUINS_OF_ALPH_UNDERGROUND_HALL, 25, 6
    waitstate
    releaseall
    end

RuinsOfAlph_NortheastChamber_HiddenGate::
    msgbox RuinsOfAlph_NortheastChamber_HiddenGate_Text, MSGBOX_SIGN
    end
RuinsOfAlph_NortheastChamber_HiddenGate_Text:
    .string "ESCAPE$"
RuinsOfAlph_NortheastChamber_EscapeRopeUsed::
    lockall
    setmetatile 5, 1, 40, FALSE
    special DrawWholeMapView
    releaseall
    end
