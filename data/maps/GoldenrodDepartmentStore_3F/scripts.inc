GoldenrodDepartmentStore_3F_MapScripts::
    .byte 0
GoldenrodBikeMechanic::
    lock
    faceplayer
    checkitem ITEM_MACH_BIKE, 1
    goto_if_eq VAR_RESULT, TRUE, MauvilleCity_BikeShop_EventScript_AskSwitchBikes
    checkitem ITEM_ACRO_BIKE, 1
    goto_if_eq VAR_RESULT, TRUE, MauvilleCity_BikeShop_EventScript_AskSwitchBikes
    msgbox GoldenrodBikeWorkshop, MSGBOX_DEFAULT
    release
    end
GoldenrodBikeWorkshop:
    .string "We service MACH and ACRO BIKES.\nBring one in and we can swap it.$"

GoldenrodLightPuzzle::
    lock
    msgbox GoldenrodLightsFirst, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, GoldenrodLightsRetry
    msgbox GoldenrodLightsSecond, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, GoldenrodLightsRetry
    msgbox GoldenrodLightsSolved, MSGBOX_DEFAULT
    release
    end
GoldenrodLightsRetry:
    msgbox GoldenrodLightsReset, MSGBOX_DEFAULT
    release
    end
GoldenrodLightsFirst:
    .string "LIGHT BOARD: Red, green, red.\nWas the first light red?$"
GoldenrodLightsSecond:
    .string "Were the first and middle lights\nthe same color?$"
GoldenrodLightsSolved:
    .string "The lamps flash in order.\nYou cleared the board.$"
GoldenrodLightsReset:
    .string "The board resets. Try again\nwhenever you like.$"

GoldenrodSupplyClerk::
    lock
    faceplayer
    message gText_HowMayIServeYou
    waitmessage
    pokemart GoldenrodSupplyStock
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

GoldenrodTravelClerk::
    lock
    faceplayer
    message gText_HowMayIServeYou
    waitmessage
    pokemart GoldenrodTravelStock
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

    .align 2
GoldenrodSupplyStock:
    .2byte ITEM_POTION
    .2byte ITEM_ANTIDOTE
    .2byte ITEM_PARALYZE_HEAL
    .2byte ITEM_AWAKENING
    pokemartlistend
GoldenrodTravelStock:
    .2byte ITEM_POKE_BALL
    .2byte ITEM_GREAT_BALL
    .2byte ITEM_REPEL
    .2byte ITEM_ESCAPE_ROPE
    pokemartlistend
