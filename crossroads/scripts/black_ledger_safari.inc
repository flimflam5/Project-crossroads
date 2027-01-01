@ Black Ledger Safari Game. Reception clerk, habitat wardens and session exits.

BlackLedgerSafari_EventScript_TimesUp::
	lockall
	playse SE_DING_DONG
	msgbox BlackLedgerSafari_Text_TimesUp, MSGBOX_DEFAULT
	goto BlackLedgerSafari_EventScript_ReturnToDesk

BlackLedgerSafari_EventScript_OutOfBalls::
	lockall
	playse SE_DING_DONG
	msgbox BlackLedgerSafari_Text_OutOfBalls, MSGBOX_DEFAULT
	goto BlackLedgerSafari_EventScript_ReturnToDesk

BlackLedgerSafari_EventScript_OutOfBallsMidBattle::
	special BlackLedgerSafari_Retire
	setwarp MAP_SAFARI_RECEPTION, 7, 10
	end

BlackLedgerSafari_EventScript_RetirePrompt::
	lockall
	msgbox BlackLedgerSafari_Text_RetireAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerSafari_EventScript_ReturnToDesk
	releaseall
	end

BlackLedgerSafari_EventScript_ReturnToDesk::
	special BlackLedgerSafari_Retire
	warp MAP_SAFARI_RECEPTION, 7, 10
	waitstate
	end

BlackLedgerSafari_Clerk::
	lock
	faceplayer
	special BlackLedgerSafari_GetMode
	goto_if_eq VAR_RESULT, 1, BlackLedgerSafari_Clerk_InSession
	goto_if_eq VAR_RESULT, 3, BlackLedgerSafari_Clerk_InSession
	msgbox BlackLedgerSafari_Text_Welcome, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerSafari_Clerk_RulesOnly
	msgbox BlackLedgerSafari_Text_PickMode, MSGBOX_DEFAULT
	msgbox BlackLedgerSafari_Text_ClassicAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerSafari_Clerk_Classic
	msgbox BlackLedgerSafari_Text_TimedAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerSafari_Clerk_Timed
	msgbox BlackLedgerSafari_Text_QuietAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerSafari_Clerk_Quiet
	goto BlackLedgerSafari_Clerk_Field

BlackLedgerSafari_Clerk_Classic::
	special BlackLedgerSafari_CanAffordFee
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerSafari_Clerk_NoMoney
	special BlackLedgerSafari_StartClassic
	msgbox BlackLedgerSafari_Text_ClassicStart, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_Clerk_Timed::
	special BlackLedgerSafari_CanAffordFee
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerSafari_Clerk_NoMoney
	special BlackLedgerSafari_StartTimed
	msgbox BlackLedgerSafari_Text_TimedStart, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_Clerk_Quiet::
	special BlackLedgerSafari_StartQuiet
	msgbox BlackLedgerSafari_Text_QuietStart, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_Clerk_Field::
	special BlackLedgerSafari_StartField
	msgbox BlackLedgerSafari_Text_FieldStart, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_Clerk_NoMoney::
	msgbox BlackLedgerSafari_Text_NoMoney, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_Clerk_RulesOnly::
	msgbox BlackLedgerSafari_Text_Rules, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_Clerk_InSession::
	msgbox BlackLedgerSafari_Text_EndSessionAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerSafari_Clerk_RulesOnly
	special BlackLedgerSafari_Retire
	msgbox BlackLedgerSafari_Text_SessionEnded, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_HabitatWarden::
	lock
	faceplayer
	special BlackLedgerSafari_GetHabitatSetup
	copyvar VAR_0x8005, VAR_RESULT
	msgbox BlackLedgerSafari_Text_WardenAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerSafari_HabitatWarden_Explain
	special BlackLedgerSafari_CycleHabitatSetup
	goto BlackLedgerSafari_HabitatWarden_Explain

BlackLedgerSafari_HabitatWarden_Explain::
	special BlackLedgerSafari_GetHabitatSetup
	goto_if_eq VAR_RESULT, 1, BlackLedgerSafari_HabitatWarden_Lure
	goto_if_eq VAR_RESULT, 2, BlackLedgerSafari_HabitatWarden_Rare
	msgbox BlackLedgerSafari_Text_SetupNative, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_HabitatWarden_Lure::
	msgbox BlackLedgerSafari_Text_SetupLure, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_HabitatWarden_Rare::
	msgbox BlackLedgerSafari_Text_SetupRare, MSGBOX_DEFAULT
	release
	end

BlackLedgerSafari_Text_Welcome:
	.string "Welcome to the Johto Safari\nReserve. Start a capture walk?$"

BlackLedgerSafari_Text_PickMode:
	.string "Choose a capture mode. Classic\nand Timed Hunt use Safari Balls.$"

BlackLedgerSafari_Text_ClassicAsk:
	.string "Classic Safari: ¥500, 30 Safari\nBalls, 600 steps. Start?$"

BlackLedgerSafari_Text_TimedAsk:
	.string "Timed Hunt: ¥500, 30 Safari\nBalls, 300 steps. Start?$"

BlackLedgerSafari_Text_QuietAsk:
	.string "Quiet Survey: fewer encounters,\nyour own balls. Start?$"

BlackLedgerSafari_Text_ClassicStart:
	.string "Classic Safari is open. Throw\nbait or mud, then a Safari Ball.\lThe desk will call you back.$"

BlackLedgerSafari_Text_TimedStart:
	.string "Timed Hunt is open. You have\n300 steps and 30 Safari Balls.$"

BlackLedgerSafari_Text_QuietStart:
	.string "Quiet Survey is open. Walk the\nhabitats and catch as you like.$"

BlackLedgerSafari_Text_FieldStart:
	.string "Field Battle is open. Battle\nwild Pokemon and use your own\lballs. No step limit.$"

BlackLedgerSafari_Text_Rules:
	.string "Each habitat warden can set\nNative, Lure or Rare Watch.\lPeak and marsh walks have their\lown encounter ground.$"

BlackLedgerSafari_Text_NoMoney:
	.string "The Safari fee is ¥500.$"

BlackLedgerSafari_Text_EndSessionAsk:
	.string "A Safari Game is underway.\nEnd the session now?$"

BlackLedgerSafari_Text_SessionEnded:
	.string "Session closed. Field Battle\nrules are back in place.$"

BlackLedgerSafari_Text_TimesUp:
	.string "Ding-dong! Your Safari time\nis up.$"

BlackLedgerSafari_Text_OutOfBalls:
	.string "You are out of Safari Balls.$"

BlackLedgerSafari_Text_RetireAsk:
	.string "Leave the Safari Game and\nreturn to reception?$"

BlackLedgerSafari_Text_WardenAsk:
	.string "Change this habitat's watch?\nNative, Lure, then Rare Watch.$"

BlackLedgerSafari_Text_SetupNative:
	.string "Native Watch: the usual local\nPokemon are out today.$"

BlackLedgerSafari_Text_SetupLure:
	.string "Lure Watch: more encounters,\nmostly the common locals.$"

BlackLedgerSafari_Text_SetupRare:
	.string "Rare Watch: fewer encounters,\nbut the uncommon locals show.$"
