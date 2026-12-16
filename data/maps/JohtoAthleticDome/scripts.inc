JohtoAthleticDome_MapScripts::
    .byte 0
BLPark_Drinks::
    lock
    faceplayer
    message gText_HowMayIServeYou
    waitmessage
    pokemart BLPark_DrinksList
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

    .align 2
BLPark_DrinksList:
    .2byte ITEM_FRESH_WATER
    .2byte ITEM_SODA_POP
    .2byte ITEM_LEMONADE
    pokemartlistend
