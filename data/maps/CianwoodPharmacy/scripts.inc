CianwoodPharmacy_MapScripts::
    .byte 0

Coast_CianwoodPharmacy_Clerk::
    lock
    faceplayer
    message Coast_CianwoodPharmacy_Greeting
    waitmessage
    pokemart Coast_CianwoodPharmacy_Stock
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

Coast_CianwoodPharmacy_Greeting:
    .string "We stock travel supplies and\n"
    .string "herbal remedies for the crossing.$"

    .align 2
Coast_CianwoodPharmacy_Stock:
    .2byte ITEM_POKE_BALL, ITEM_POTION, ITEM_ANTIDOTE, ITEM_PARALYZE_HEAL
    .2byte ITEM_ENERGY_POWDER, ITEM_ENERGY_ROOT, ITEM_HEAL_POWDER, ITEM_REVIVAL_HERB
    pokemartlistend
