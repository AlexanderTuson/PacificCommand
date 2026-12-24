"""Broad suitability bands for the 1942 Atlas, not parcel or cultivar forecasts."""

from dataclasses import dataclass

import numpy as np


FROZEN = ("Glaciers", "Polar ice", "Snowfields", "Barren peaks", "Tundra")
WET = ("Mangroves", "Tropical wetlands", "Marsh", "Salt flats")
FOREST = ("Rainforest", "Monsoon forest", "Cloud forest", "Deciduous forest",
          "Temperate forest", "Mixed forest", "Temperate rainforest", "Montane forest")
GRASS = ("Grassland", "Savanna", "Steppe", "Highland grassland", "Forest steppe", "Heathland")
CULTIVABLE = ("Floodplain", "River delta", "Fertile plains", "Cropland", "Grassland")


@dataclass(frozen=True)
class Profile:
    commodity: str
    name: str
    annual: tuple
    rain: tuple
    elevation: tuple
    relief: float
    preferred: tuple
    driver: str
    yield_per_ha: float
    minimum_warmth: float = 11
    irrigation: bool = False
    class_name: str = "agriculture"


# Ranges are intentionally broad. The 15 km native grid describes landscapes.
# Yields are planning defaults in t per worked hectare (forestry and grazing use
# the same unit for annual sustainable area-based output). Keep these independent
# from the opening scenario's demand and inspect the resulting food balances.
PROFILES = (
    Profile("rice", "Lowland rice", (13, 33), (650, 3100), (0, 600), 390,
            ("Floodplain", "River delta", "Fertile plains", "Cropland"), "paddy", 2.45, 19, True),
    Profile("rice", "Upland rice", (17, 31), (900, 3000), (90, 1050), 440,
            ("Monsoon forest", "Fertile plains", "Savanna"), "terrace", 1.35, 21),
    Profile("wheat", "Rain-fed grain", (5, 25), (330, 1320), (0, 1750), 570,
            ("Fertile plains", "Cropland", "Grassland", "Forest steppe", "Mediterranean"), "grain", 1.65, 12),
    Profile("wheat", "Irrigated winter grain", (7, 29), (40, 670), (0, 850), 430,
            ("Floodplain", "River delta", "Steppe", "Semi-desert", "Fertile plains"), "irrigated", 2.15, 13, True),
    Profile("livestock", "Mixed grazing", (0, 29), (190, 1700), (0, 2200), 860,
            GRASS, "pasture", .36, 8),
    Profile("wool", "Sheep grazing", (-2, 25), (180, 1250), (0, 2300), 790,
            GRASS, "pasture", .023, 8),
    Profile("fruit", "Temperate orchards", (6, 21), (420, 1600), (0, 1200), 680,
            ("Deciduous forest", "Mixed forest", "Fertile plains", "Grassland", "Mediterranean"), "terrace", 7.5, 13, True),
    Profile("fruit", "Warm-climate orchards", (17, 30), (550, 2350), (0, 1150), 660,
            ("Monsoon forest", "Savanna", "Fertile plains", "Floodplain", "Cropland"), "terrace", 9, 19, True),
    Profile("cotton", "Cotton fields", (15, 30), (420, 1250), (0, 1150), 490,
            ("Savanna", "Fertile plains", "Cropland", "Grassland"), "terrace", .65, 21, True),
    # The traded commodity is raw sugar, so the yield is sugar equivalent,
    # after cane-to-sugar recovery, rather than the fresh weight of stalks.
    Profile("sugar", "Sugarcane estates", (18, 31), (790, 2400), (0, 650), 450,
            ("Fertile plains", "Savanna", "Monsoon forest", "Floodplain"), "terrace", 4.5, 22, True),
    Profile("rubber", "Rubber estates", (21, 32), (1050, 3650), (0, 650), 610,
            ("Rainforest", "Monsoon forest", "Volcanic"), "plantation", .82, 23),
    Profile("tea", "Hill tea gardens", (11, 25), (1000, 3100), (180, 2200), 920,
            ("Cloud forest", "Montane forest", "Monsoon forest", "Temperate rainforest", "Highland grassland"), "hills", .72, 15),
    Profile("tea", "Warm foothill tea gardens", (18, 28), (1200, 3000), (70, 700), 650,
            ("Monsoon forest", "Cloud forest", "Volcanic"), "hills", .86, 20),
    Profile("coffee", "Highland Arabica coffee", (14, 24), (950, 2600), (430, 2300), 925,
            ("Cloud forest", "Montane forest", "Volcanic", "Monsoon forest"), "hills", .57, 17),
    Profile("coffee", "Warm-climate Robusta coffee", (20, 30), (1250, 3250), (45, 900), 650,
            ("Rainforest", "Monsoon forest", "Volcanic"), "plantation", .77, 22),
    Profile("cocoa", "Shaded cacao farms", (21, 32), (1100, 3450), (0, 750), 620,
            ("Rainforest", "Monsoon forest", "Volcanic"), "plantation", .49, 23),
    Profile("spices", "Pepper and tropical aromatic trees", (20, 32), (1100, 3450), (20, 1050), 680,
            ("Rainforest", "Monsoon forest", "Volcanic"), "plantation", .62, 22),
    Profile("spices", "Hill spices and aromatic rhizomes", (15, 28), (740, 2700), (180, 1850), 770,
            ("Monsoon forest", "Cloud forest", "Montane forest", "Volcanic"), "hills", .56, 19),
    Profile("spices", "Dry-season seed spices", (12, 27), (310, 1000), (0, 1500), 560,
            ("Savanna", "Mediterranean", "Steppe", "Grassland"), "terrace", .4, 17, True),
    Profile("tobacco", "Tobacco on drained terraces", (14, 29), (500, 1700), (0, 1050), 540,
            ("Fertile plains", "Savanna", "Mediterranean", "Cropland"), "terrace", .95, 19),
    Profile("wine", "Vineyards", (9, 22), (340, 1100), (15, 1200), 700,
            ("Mediterranean", "Grassland", "Forest steppe", "Volcanic"), "terrace", 2.8, 15),
    Profile("olives", "Olive groves", (11, 24), (270, 900), (10, 1150), 720,
            ("Mediterranean", "Steppe", "Grassland"), "terrace", 2.65, 16),
    Profile("silk", "Mulberry and silkworm farms", (11, 26), (550, 1650), (0, 1100), 600,
            ("Fertile plains", "Deciduous forest", "Monsoon forest", "Cropland"), "terrace", .075, 15),
    Profile("incense", "Dryland resin groves", (14, 30), (145, 850), (20, 1650), 850,
            ("Semi-desert", "Steppe", "Savanna", "Mediterranean"), "woodland", .08, 18, class_name="forestry"),
    Profile("incense", "Humid forest aromatics", (20, 31), (1150, 3500), (0, 1100), 850,
            ("Rainforest", "Monsoon forest"), "woodland", .11, 22, class_name="forestry"),
    Profile("timber", "Managed timber forest", (-7, 27), (420, 3200), (0, 2200), 1300,
            FOREST + ("Taiga",), "forest", 1.75, 5, class_name="forestry"),
    Profile("hardwood", "Managed hardwood forest", (13, 32), (750, 4000), (0, 1650), 1250,
            FOREST, "forest", .73, 17, class_name="forestry"),
    Profile("furs", "Cold forest trapping district", (-12, 12), (220, 2100), (0, 1900), 1050,
            ("Taiga", "Mixed forest", "Temperate forest", "Forest steppe"), "trapping", .0012, 3, class_name="forestry"),
    Profile("salt", "Coastal salt pans", (11, 33), (70, 1100), (0, 125), 310,
            ("Salt flats", "Semi-desert", "Steppe", "Mediterranean", "Savanna"), "saltern", 1.25, 16),
    Profile("salt", "Inland salt flats", (5, 32), (45, 480), (0, 1400), 360,
            ("Salt flats", "Semi-desert"), "evaporite", .87, 11),
)

COLD_SEASON_MINIMUM = {
    "Rubber estates": 14, "Shaded cacao farms": 15,
    "Warm-climate Robusta coffee": 12, "Highland Arabica coffee": 5,
    "Hill tea gardens": 2, "Warm foothill tea gardens": 8,
    "Pepper and tropical aromatic trees": 13, "Hill spices and aromatic rhizomes": 6,
    "Humid forest aromatics": 12, "Warm-climate orchards": 8,
    "Tobacco on drained terraces": 1, "Sugarcane estates": 8,
    "Olive groves": -1, "Vineyards": -9,
}


def near_center(values, limits):
    low, high = limits
    return 1 - np.minimum(1, np.abs(2 * (values - low) / (high - low) - 1) ** 2)


def score_profile(grid, profile):
    land = grid.land & ~grid.in_biomes(FROZEN + WET)
    if profile.driver in {"forest", "woodland", "trapping", "pasture"}:
        land = grid.land & ~grid.in_biomes(("Glaciers", "Polar ice", "Snowfields", "Barren peaks") + WET)
    if profile.driver in {"saltern", "evaporite"}:
        land = grid.land & ~grid.in_biomes(FROZEN + ("Mangroves", "Tropical wetlands", "Marsh"))
    biome_match = grid.in_biomes(profile.preferred)
    wet_cells = grid.in_biomes(("Floodplain", "River delta"))
    dry_irrigation = grid.irrigable & (grid.rain < profile.rain[0]) & profile.irrigation
    if profile.driver == "paddy":
        # A dry river reach can support a narrow irrigated grain belt even
        # where water-intensive paddy is a poor choice.
        dry_irrigation &= grid.rain >= 380
    allowed = (
        land
        & (grid.annual >= profile.annual[0]) & (grid.annual <= profile.annual[1])
        & (grid.warm >= profile.minimum_warmth)
        & (grid.rain <= profile.rain[1]) & ((grid.rain >= profile.rain[0]) | dry_irrigation)
        & (grid.elevation >= profile.elevation[0]) & (grid.elevation <= profile.elevation[1])
        & (grid.relief <= profile.relief)
    )
    if profile.name in COLD_SEASON_MINIMUM:
        allowed &= grid.cold >= COLD_SEASON_MINIMUM[profile.name]
    relief_preference = 1 - np.minimum(grid.relief / profile.relief, 1)
    water = np.where(dry_irrigation, .60, near_center(grid.rain, profile.rain))
    terrain = relief_preference
    if profile.driver == "paddy":
        allowed &= grid.valley | (biome_match & ~grid.in_biomes(("Floodplain", "River delta")))
        terrain = np.where(wet_cells, .95, .55 * relief_preference + .28 * grid.valley)
    elif profile.driver == "irrigated":
        allowed &= grid.irrigable
        terrain = np.where(wet_cells, .92, .65)
        water = np.full(grid.shape, .71, dtype=np.float32)
    elif profile.driver == "grain":
        allowed &= ~grid.in_biomes(("Rainforest", "Cloud forest", "Sand desert", "Rocky desert", "Taiga"))
        terrain = relief_preference * .65 + np.where(wet_cells, .12, .35)
    elif profile.driver in {"terrace", "plantation", "hills"}:
        allowed &= ~grid.in_biomes(("Cold desert", "Sand desert", "Rocky desert", "Taiga"))
        if profile.driver in {"hills", "plantation"} or profile.commodity in {"wine", "olives", "tobacco"}:
            allowed &= ~wet_cells
        if profile.driver == "hills":
            terrain = .45 + .55 * near_center(grid.relief, (0, profile.relief))
        else:
            terrain = np.where(wet_cells, relief_preference * .48, relief_preference)
    elif profile.driver in {"forest", "trapping"}:
        allowed &= biome_match
    elif profile.driver == "pasture":
        allowed &= biome_match | grid.in_biomes(("Fertile plains", "Cropland"))
    elif profile.driver == "woodland":
        allowed &= biome_match
    elif profile.driver == "saltern":
        allowed &= (grid.coast_distance <= 34) & ~wet_cells
    elif profile.driver == "evaporite":
        allowed &= grid.in_biomes(("Salt flats",)) & (grid.coast_distance > 30)
    climate = near_center(grid.annual, profile.annual)
    # Settlement access changes development and priority, but never overrides a hard constraint.
    suitability = .31 * climate + .23 * water + .25 * terrain + .21 * biome_match
    return np.where(allowed, suitability, 0).astype(np.float32)
