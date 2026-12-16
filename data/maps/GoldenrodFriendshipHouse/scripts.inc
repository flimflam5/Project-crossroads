GoldenrodFriendshipHouse_MapScripts::
    .byte 0
GoldenrodReadFriendship::
    lock
    faceplayer
    specialvar VAR_RESULT, GetLeadMonFriendship
    goto_if_ge VAR_RESULT, 150, GoldenrodFriendshipClose
    msgbox GoldenrodFriendshipNew, MSGBOX_DEFAULT
    release
    end
GoldenrodFriendshipClose:
    msgbox GoldenrodFriendshipStrong, MSGBOX_DEFAULT
    release
    end
GoldenrodFriendshipNew:
    .string "The POKéMON at the front of your\nparty is still getting to know you.$"
GoldenrodFriendshipStrong:
    .string "The POKéMON at the front of your\nparty seems comfortable with you.$"
