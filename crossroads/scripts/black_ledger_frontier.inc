@ Black Ledger Frontier competitions for the five Route 40 courts.

BlackLedgerFrontier_NeedParty::
	msgbox BlackLedgerFrontier_Text_NeedParty, MSGBOX_DEFAULT
	release
	end

BlackLedgerFrontier_Lost::
	special BlackLedgerFrontier_Abort
	msgbox BlackLedgerFrontier_Text_Lost, MSGBOX_DEFAULT
	release
	end

BlackLedgerFrontier_WonRun::
	special BlackLedgerFrontier_GiveReward
	special BlackLedgerFrontier_Finish
	msgbox BlackLedgerFrontier_Text_WonRun, MSGBOX_DEFAULT
	release
	end

BlackLedgerFrontier_Tower::
	lock
	faceplayer
	special BlackLedgerFrontier_HasParty
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_NeedParty
	setvar VAR_0x8004, 0
	special BlackLedgerFrontier_GetBest
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox BlackLedgerFrontier_Text_TowerIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerFrontier_Decline
	special BlackLedgerFrontier_BeginTower
	goto BlackLedgerFrontier_TowerLoop

BlackLedgerFrontier_TowerLoop::
	special BlackLedgerFrontier_GetRound
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox BlackLedgerFrontier_Text_Round, MSGBOX_DEFAULT
	cleartrainerflag TRAINER_CROSSROADS_STEEL_STUDENT
	trainerbattle_single TRAINER_CROSSROADS_STEEL_STUDENT, BlackLedgerFrontier_Text_TowerFight, BlackLedgerFrontier_Text_TowerDefeat
	special BlackLedgerFrontier_DidWin
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_Lost
	special BlackLedgerFrontier_GetRound
	goto_if_eq VAR_RESULT, 7, BlackLedgerFrontier_WonRun
	special BlackLedgerFrontier_Advance
	goto BlackLedgerFrontier_TowerLoop

BlackLedgerFrontier_Factory::
	lock
	faceplayer
	special BlackLedgerFrontier_HasParty
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_NeedParty
	msgbox BlackLedgerFrontier_Text_FactoryIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerFrontier_Decline
	special BlackLedgerFrontier_BeginFactory
	goto BlackLedgerFrontier_FactoryLoop

BlackLedgerFrontier_FactoryLoop::
	special BlackLedgerFrontier_GetRound
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox BlackLedgerFrontier_Text_Round, MSGBOX_DEFAULT
	cleartrainerflag TRAINER_CROSSROADS_STEEL_STUDENT
	trainerbattle_single TRAINER_CROSSROADS_STEEL_STUDENT, BlackLedgerFrontier_Text_FactoryFight, BlackLedgerFrontier_Text_FactoryDefeat
	special BlackLedgerFrontier_DidWin
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_Lost
	special BlackLedgerFrontier_GetRound
	goto_if_eq VAR_RESULT, 7, BlackLedgerFrontier_WonRun
	msgbox BlackLedgerFrontier_Text_SwapAsk, MSGBOX_YESNO
	call_if_eq VAR_RESULT, YES, BlackLedgerFrontier_FactoryDoSwap
	special BlackLedgerFrontier_Advance
	goto BlackLedgerFrontier_FactoryLoop

BlackLedgerFrontier_FactoryDoSwap::
	special BlackLedgerFrontier_FactorySwap
	msgbox BlackLedgerFrontier_Text_Swapped, MSGBOX_DEFAULT
	return

BlackLedgerFrontier_Hall::
	lock
	faceplayer
	special BlackLedgerFrontier_HasParty
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_NeedParty
	msgbox BlackLedgerFrontier_Text_HallIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerFrontier_Decline
	msgbox BlackLedgerFrontier_Text_HallFightAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerFrontier_HallFight
	msgbox BlackLedgerFrontier_Text_HallFlyAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerFrontier_HallFly
	msgbox BlackLedgerFrontier_Text_HallGhostAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerFrontier_HallGhost
	setvar VAR_0x8004, 3
	goto BlackLedgerFrontier_HallStart

BlackLedgerFrontier_HallFight::
	setvar VAR_0x8004, 0
	goto BlackLedgerFrontier_HallStart
BlackLedgerFrontier_HallFly::
	setvar VAR_0x8004, 1
	goto BlackLedgerFrontier_HallStart
BlackLedgerFrontier_HallGhost::
	setvar VAR_0x8004, 2
	goto BlackLedgerFrontier_HallStart

BlackLedgerFrontier_HallStart::
	special BlackLedgerFrontier_SetHallType
	special BlackLedgerFrontier_BeginHall
	goto BlackLedgerFrontier_HallLoop

BlackLedgerFrontier_HallLoop::
	special BlackLedgerFrontier_GetRound
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox BlackLedgerFrontier_Text_Round, MSGBOX_DEFAULT
	cleartrainerflag TRAINER_CROSSROADS_STEEL_STUDENT
	trainerbattle_single TRAINER_CROSSROADS_STEEL_STUDENT, BlackLedgerFrontier_Text_HallFight, BlackLedgerFrontier_Text_HallDefeat
	special BlackLedgerFrontier_DidWin
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_Lost
	special BlackLedgerFrontier_GetRound
	goto_if_eq VAR_RESULT, 3, BlackLedgerFrontier_WonRun
	special BlackLedgerFrontier_Advance
	goto BlackLedgerFrontier_HallLoop

BlackLedgerFrontier_Arcade::
	lock
	faceplayer
	special BlackLedgerFrontier_HasParty
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_NeedParty
	msgbox BlackLedgerFrontier_Text_ArcadeIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerFrontier_Decline
	msgbox BlackLedgerFrontier_Text_ArcadeSunAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerFrontier_ArcadeSun
	msgbox BlackLedgerFrontier_Text_ArcadeRainAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerFrontier_ArcadeRain
	msgbox BlackLedgerFrontier_Text_ArcadeSandAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BlackLedgerFrontier_ArcadeSand
	setvar VAR_0x8004, 3
	goto BlackLedgerFrontier_ArcadeStart

BlackLedgerFrontier_ArcadeSun::
	setvar VAR_0x8004, 0
	goto BlackLedgerFrontier_ArcadeStart
BlackLedgerFrontier_ArcadeRain::
	setvar VAR_0x8004, 1
	goto BlackLedgerFrontier_ArcadeStart
BlackLedgerFrontier_ArcadeSand::
	setvar VAR_0x8004, 2
	goto BlackLedgerFrontier_ArcadeStart

BlackLedgerFrontier_ArcadeStart::
	special BlackLedgerFrontier_SetArcadeWeather
	special BlackLedgerFrontier_ApplyArcadeWeather
	special BlackLedgerFrontier_BeginArcade
	goto BlackLedgerFrontier_ArcadeLoop

BlackLedgerFrontier_ArcadeLoop::
	special BlackLedgerFrontier_GetRound
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox BlackLedgerFrontier_Text_Round, MSGBOX_DEFAULT
	cleartrainerflag TRAINER_CROSSROADS_STEEL_STUDENT
	trainerbattle_single TRAINER_CROSSROADS_STEEL_STUDENT, BlackLedgerFrontier_Text_ArcadeFight, BlackLedgerFrontier_Text_ArcadeDefeat
	special BlackLedgerFrontier_DidWin
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_Lost
	special BlackLedgerFrontier_GetRound
	goto_if_eq VAR_RESULT, 3, BlackLedgerFrontier_WonRun
	special BlackLedgerFrontier_Advance
	goto BlackLedgerFrontier_ArcadeLoop

BlackLedgerFrontier_Castle::
	lock
	faceplayer
	special BlackLedgerFrontier_HasParty
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_NeedParty
	msgbox BlackLedgerFrontier_Text_CastleIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerFrontier_Decline
	special BlackLedgerFrontier_BeginCastle
	goto BlackLedgerFrontier_CastleLoop

BlackLedgerFrontier_CastleLoop::
	special BlackLedgerFrontier_GetRound
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox BlackLedgerFrontier_Text_Round, MSGBOX_DEFAULT
	cleartrainerflag TRAINER_CROSSROADS_STEEL_STUDENT
	trainerbattle_single TRAINER_CROSSROADS_STEEL_STUDENT, BlackLedgerFrontier_Text_CastleFight, BlackLedgerFrontier_Text_CastleDefeat
	special BlackLedgerFrontier_DidWin
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_Lost
	special BlackLedgerFrontier_GetRound
	goto_if_eq VAR_RESULT, 3, BlackLedgerFrontier_WonRun
	special BlackLedgerFrontier_CastlePoints
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox BlackLedgerFrontier_Text_CastleShop, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackLedgerFrontier_CastleNext
	msgbox BlackLedgerFrontier_Text_CastlePotionAsk, MSGBOX_YESNO
	call_if_eq VAR_RESULT, YES, BlackLedgerFrontier_CastlePotion
	msgbox BlackLedgerFrontier_Text_CastleHealAsk, MSGBOX_YESNO
	call_if_eq VAR_RESULT, YES, BlackLedgerFrontier_CastleHeal
BlackLedgerFrontier_CastleNext::
	special BlackLedgerFrontier_Advance
	goto BlackLedgerFrontier_CastleLoop

BlackLedgerFrontier_CastlePotion::
	special BlackLedgerFrontier_CastleBuyPotion
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_CastleNoPoints
	msgbox BlackLedgerFrontier_Text_CastleBought, MSGBOX_DEFAULT
	return
BlackLedgerFrontier_CastleHeal::
	special BlackLedgerFrontier_CastleBuyHeal
	goto_if_eq VAR_RESULT, FALSE, BlackLedgerFrontier_CastleNoPoints
	msgbox BlackLedgerFrontier_Text_CastleBought, MSGBOX_DEFAULT
	return
BlackLedgerFrontier_CastleNoPoints::
	msgbox BlackLedgerFrontier_Text_CastleNoPoints, MSGBOX_DEFAULT
	return

BlackLedgerFrontier_Decline::
	msgbox BlackLedgerFrontier_Text_Decline, MSGBOX_DEFAULT
	release
	end

BlackLedgerFrontier_Text_NeedParty:
	.string "You need a Pokemon that can\nbattle before you enter.$"

BlackLedgerFrontier_Text_Lost:
	.string "The run is over. Rest, then\ntry the court again.$"

BlackLedgerFrontier_Text_WonRun:
	.string "Run complete. Take the purse\nand the prize.$"

BlackLedgerFrontier_Text_Decline:
	.string "Come back when you want a\nranked set.$"

BlackLedgerFrontier_Text_Round:
	.string "Battle {STR_VAR_1}.$"

BlackLedgerFrontier_Text_TowerIntro:
	.string "Battle Tower: seven 3-on-3\nbouts with your own party.\lBest streak {STR_VAR_1}. Enter?$"

BlackLedgerFrontier_Text_FactoryIntro:
	.string "Battle Factory: rent a team of\nthree and win seven bouts.\lYou may swap the set once\lafter a win. Enter?$"

BlackLedgerFrontier_Text_HallIntro:
	.string "Battle Hall: pick a type and\nwin three ranked matches.\lEnter?$"

BlackLedgerFrontier_Text_ArcadeIntro:
	.string "Battle Arcade: pick the weather\nand win three matches under it.\lEnter?$"

BlackLedgerFrontier_Text_CastleIntro:
	.string "Battle Castle: 30 points, three\nmatches. Spend points on\lsupplies between bouts. Enter?$"

BlackLedgerFrontier_Text_TowerFight:
	.string "Tower challenger ready!$"
BlackLedgerFrontier_Text_TowerDefeat:
	.string "A clean Tower win.$"
BlackLedgerFrontier_Text_FactoryFight:
	.string "Factory bout. Read the loaners!$"
BlackLedgerFrontier_Text_FactoryDefeat:
	.string "The loaners held.$"
BlackLedgerFrontier_Text_HallFight:
	.string "Hall match. Type rules first.$"
BlackLedgerFrontier_Text_HallDefeat:
	.string "The Hall records the win.$"
BlackLedgerFrontier_Text_ArcadeFight:
	.string "Arcade match. Weather is live.$"
BlackLedgerFrontier_Text_ArcadeDefeat:
	.string "The dial resets after this.$"
BlackLedgerFrontier_Text_CastleFight:
	.string "Castle match. Watch your bag.$"
BlackLedgerFrontier_Text_CastleDefeat:
	.string "The keep yields.$"

BlackLedgerFrontier_Text_SwapAsk:
	.string "Swap to the second rental set?$"
BlackLedgerFrontier_Text_Swapped:
	.string "The second rental set is ready.$"
BlackLedgerFrontier_Text_HallFightAsk:
	.string "Fighting-type Hall?$"
BlackLedgerFrontier_Text_HallFlyAsk:
	.string "Flying-type Hall?$"
BlackLedgerFrontier_Text_HallGhostAsk:
	.string "Ghost-type Hall?$"
BlackLedgerFrontier_Text_ArcadeSunAsk:
	.string "Harsh sunlight?$"
BlackLedgerFrontier_Text_ArcadeRainAsk:
	.string "Rain?$"
BlackLedgerFrontier_Text_ArcadeSandAsk:
	.string "Sandstorm?$"
BlackLedgerFrontier_Text_CastleShop:
	.string "Castle points left: {STR_VAR_1}.\nBuy supplies?$"
BlackLedgerFrontier_Text_CastlePotionAsk:
	.string "Hyper Potion for 8 points?$"
BlackLedgerFrontier_Text_CastleHealAsk:
	.string "Full Heal for 10 points?$"
BlackLedgerFrontier_Text_CastleBought:
	.string "Added to your bag.$"
BlackLedgerFrontier_Text_CastleNoPoints:
	.string "Not enough Castle points.$"
