SafariPlains_MapScripts::
    .byte 0

SafariPlains_Directions::
    msgbox SafariPlains_Directions_Text, MSGBOX_SIGN
    end
SafariPlains_Directions_Text:
    .string "PLAINS. North to Forest.\nEast to Meadow. South to the\pgate. West to Swamp.$"

SafariPlains_Visitor::
    msgbox SafariPlains_Visitor_Text, MSGBOX_NPC
    end
SafariPlains_Visitor_Text:
    .string "Look at the tips of the\ngrass. You can see a gust of\pwind cross the plains before\nyou feel it.$"

SafariTrailhead::
    msgbox SafariTrailhead_Text, MSGBOX_SIGN
    end
SafariTrailhead_Text:
    .string "NORTH TRAIL. Twelve habitats\nbeyond the flowers. Follow\pthe signposts back to the\nplains to return here.$"
