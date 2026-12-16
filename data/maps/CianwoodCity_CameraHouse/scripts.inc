CianwoodCity_CameraHouse_MapScripts::
    .byte 0

Tidelands_Photographer::
    lock
    faceplayer
    msgbox Tidelands_Prompt, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Tidelands_Decline
    closemessage
    delay 28
    playse SE_CLICK
    fadescreen FADE_TO_WHITE
    fadescreen FADE_FROM_WHITE
    msgbox Tidelands_Portrait, MSGBOX_DEFAULT
    release
    end
Tidelands_Decline:
    msgbox Tidelands_Album, MSGBOX_DEFAULT
    release
    end
Tidelands_Prompt:
    .string "I'm testing the flash. Can you\nstand still for a moment?$"
Tidelands_Portrait:
    .string "Perfect! I can see every crease\nin that tie.$"
Tidelands_Album:
    .string "Have a look at the prints in\nthe case by the window.$"
