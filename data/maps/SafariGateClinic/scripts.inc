SafariGateClinic_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Johto_LedgerSafariRespawn
    map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
    .byte 0

Johto_LedgerSafariRespawn::
    setrespawn HEAL_LOCATION_LEDGER_SAFARI
    end

Johto_LedgerSafariNurse::
    setvar VAR_0x800B, LOCALID_LEDGER_SAFARI_NURSE
    call Common_EventScript_PkmnCenterNurse
    waitmessage
    waitbuttonpress
    release
    end
