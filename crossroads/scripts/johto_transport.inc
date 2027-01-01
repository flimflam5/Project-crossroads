@ Intercity rail and Cianwood Aqua boarding. No tickets, badges or story flags.
@ Destination warps use existing city heal arrivals or the Goldenrod station hall.

LedgerRail_Clerk::
	lock
	faceplayer
	msgbox LedgerRail_Prompt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, LedgerRail_Cancel
	message LedgerRail_Choose
	waitmessage
	dynmultichoice 0, 0, FALSE, 6, 0, DYN_MULTICHOICE_CB_NONE, LedgerRail_NewBark, LedgerRail_Cherrygrove, LedgerRail_Violet, LedgerRail_Azalea, LedgerRail_Goldenrod, LedgerRail_Ecruteak, LedgerRail_Olivine, LedgerRail_Cianwood, LedgerRail_Mahogany, LedgerRail_Blackthorn, LedgerRail_CancelChoice
	switch VAR_RESULT
	case 0, LedgerRail_GoNewBark
	case 1, LedgerRail_GoCherrygrove
	case 2, LedgerRail_GoViolet
	case 3, LedgerRail_GoAzalea
	case 4, LedgerRail_GoGoldenrod
	case 5, LedgerRail_GoEcruteak
	case 6, LedgerRail_GoOlivine
	case 7, LedgerRail_GoCianwood
	case 8, LedgerRail_GoMahogany
	case 9, LedgerRail_GoBlackthorn
LedgerRail_Cancel:
	release
	end

LedgerRail_GoNewBark:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_NEW_BARK_TOWN, 8, 33
	waitstate
	release
	end
LedgerRail_GoCherrygrove:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_CHERRYGROVE_CITY, 52, 8
	waitstate
	release
	end
LedgerRail_GoViolet:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_VIOLET_CITY, 49, 56
	waitstate
	release
	end
LedgerRail_GoAzalea:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_AZALEA_TOWN, 9, 14
	waitstate
	release
	end
LedgerRail_GoGoldenrod:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_GOLDENROD_RAIL_STATION, 10, 13
	waitstate
	release
	end
LedgerRail_GoEcruteak:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_ECRUTEAK_CITY, 45, 56
	waitstate
	release
	end
LedgerRail_GoOlivine:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_OLIVINE_CITY, 16, 34
	waitstate
	release
	end
LedgerRail_GoCianwood:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_CIANWOOD_CITY, 9, 32
	waitstate
	release
	end
LedgerRail_GoMahogany:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_MAHOGANY_TOWN, 34, 33
	waitstate
	release
	end
LedgerRail_GoBlackthorn:
	msgbox LedgerRail_Depart, MSGBOX_DEFAULT
	closemessage
	warp MAP_BLACKTHORN_CITY, 9, 33
	waitstate
	release
	end

LedgerRail_Prompt:
	.string "JOHTO RAIL\nIntercity trains are running.\nBoard a train?$"
LedgerRail_Choose:
	.string "Where will you ride?$"
LedgerRail_Depart:
	.string "The train is ready.\nPlease stand clear of the doors.$"
LedgerRail_NewBark:
	.string "NEW BARK TOWN$"
LedgerRail_Cherrygrove:
	.string "CHERRYGROVE CITY$"
LedgerRail_Violet:
	.string "VIOLET CITY$"
LedgerRail_Azalea:
	.string "AZALEA TOWN$"
LedgerRail_Goldenrod:
	.string "GOLDENROD CITY$"
LedgerRail_Ecruteak:
	.string "ECRUTEAK CITY$"
LedgerRail_Olivine:
	.string "OLIVINE CITY$"
LedgerRail_Cianwood:
	.string "CIANWOOD CITY$"
LedgerRail_Mahogany:
	.string "MAHOGANY TOWN$"
LedgerRail_Blackthorn:
	.string "BLACKTHORN CITY$"
LedgerRail_CancelChoice:
	.string "CANCEL$"

LedgerAqua_CianwoodSailor::
	lock
	faceplayer
	msgbox LedgerAqua_CianwoodPrompt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, LedgerAqua_CianwoodCancel
	msgbox LedgerAqua_CianwoodDepart, MSGBOX_DEFAULT
	closemessage
	warp MAP_SS_AQUA_1F, 24, 18
	waitstate
LedgerAqua_CianwoodCancel:
	release
	end
LedgerAqua_CianwoodPrompt:
	.string "S.S. AQUA is waiting offshore.\nSail to OLIVINE CITY?$"
LedgerAqua_CianwoodDepart:
	.string "All aboard. Next stop, OLIVINE.$"
