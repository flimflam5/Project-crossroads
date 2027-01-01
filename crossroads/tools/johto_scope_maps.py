"""Maps in the western/eastern collision-and-texture repair scope.

Pokémon Centers, New Bark through Goldenrod, and Routes 29–34 stay out.

SUPERSEDED by the separate pret/pokecrystal Johto map port. Kept only so the
partial audit inventory is not lost.
"""

CITIES = (
    "EcruteakCity",
    "OlivineCity",
    "CianwoodCity",
    "MahoganyTown",
    "BlackthornCity",
)

ROUTES = tuple(f"JohtoRoute{n}" for n in range(35, 49))

# Prefixes that belong to an in-scope city, route, or landmark reached from them.
PREFIXES = CITIES + ROUTES + (
    "NationalPark",
    "RuinsOfAlph",
    "LakeOfRage",
    "MtMortar",
    "IcePath",
    "DragonsDen",
    "WhirlIslands",
    "DarkCave",
    "CliffCave",
    "CliffEdgeGate",
    "CliffObservatory",
    "Safari",
    "Frontier",
    "Blackthorn",
    "Mahogany",
    "Cianwood",
    "Ecruteak",
    "Olivine",
)

# Centers are converted by a parallel agent.
CENTER_MARKERS = ("PokemonCenter",)

# Early-game towns/routes owned by other agents.
OUT_OF_SCOPE_PREFIXES = (
    "NewBark",
    "Cherrygrove",
    "Violet",
    "Azalea",
    "Goldenrod",
    "SproutTower",
    "UnionCave",
    "SlowpokeWell",
    "IlexForest",
    "TohjoFalls",
) + tuple(f"JohtoRoute{n}" for n in range(29, 35))


def is_center(name):
    return any(marker in name for marker in CENTER_MARKERS)


def in_scope(name):
    if is_center(name):
        return False
    if name.startswith(OUT_OF_SCOPE_PREFIXES):
        return False
    if name.startswith(PREFIXES) or name in CITIES or name in ROUTES:
        return True
    return False


def scoped_names(registered_names):
    return [name for name in registered_names if in_scope(name)]
