"""Pre-rendered chart terrain: shelf waters, green lowlands, hill-shaded mountain ranges and rivers.

The picture is drawn once per board (deterministic from the board seed) and then cropped and scaled
for the current view. It is purely cosmetic; navigation still uses the land polygons.
"""
import math
import random
import pygame as pg
from geography import WIDTH, HEIGHT, inside

OCEAN_TOP = (52, 146, 212)
OCEAN_BOTTOM = (62, 156, 220)
SHELF = [(92, 176, 228), (112, 188, 234), (136, 202, 240), (164, 220, 246)]
LAND = (142, 178, 98)
LAND_LIGHT = (160, 192, 106)
LAND_DARK = (112, 150, 82)
SAND = (214, 204, 148)
OUTLINE = (24, 48, 76)
PEAK_LIT = (222, 205, 160)
PEAK_MID = (190, 168, 124)
PEAK_SHADE = (140, 118, 88)
RIVER = (74, 148, 206)


def _fat_outline(surface, color, points, width):
    """Closed polyline with round joins, so wide shelf rings have no gaps."""
    pg.draw.lines(surface, color, True, points, width)
    r = width // 2
    if r >= 2:
        for p in points:
            pg.draw.circle(surface, color, p, r)


def _interior_walk(rng, polygon, start, heading, steps, step_len, wobble):
    """A meandering path that stays inside the polygon; used for ridgelines."""
    path = [start]
    x, y = start
    for _ in range(steps):
        for _try in range(8):
            a = heading + rng.uniform(-wobble, wobble) * (1 + _try * .4)
            nx, ny = x + math.cos(a) * step_len, y + math.sin(a) * step_len
            if inside((nx, ny), polygon) and inside((nx + math.cos(a) * 3, ny + math.sin(a) * 3), polygon):
                heading = a
                x, y = nx, ny
                path.append((x, y))
                break
        else:
            break
    return path


def _principal_heading(polygon):
    cx = sum(p[0] for p in polygon) / len(polygon)
    cy = sum(p[1] for p in polygon) / len(polygon)
    sxx = sum((p[0] - cx) ** 2 for p in polygon)
    syy = sum((p[1] - cy) ** 2 for p in polygon)
    sxy = sum((p[0] - cx) * (p[1] - cy) for p in polygon)
    return .5 * math.atan2(2 * sxy, sxx - syy), (cx, cy)


def _random_interior(rng, land, tries=60):
    x0, y0, x1, y1 = land['bounds']
    for _ in range(tries):
        p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
        if inside(p, land['polygon']):
            return p
    return (land['x'], land['y'])


def _peak(surface, rng, x, y, h, ppn):
    """One hill-shaded mountain, lit from the north-west."""
    h *= ppn
    w = h * rng.uniform(.8, 1.1)
    apex = (x + rng.uniform(-.15, .15) * w, y - h)
    left, right, base = (x - w, y), (x + w, y), (x + w * .1, y + h * .12)
    pg.draw.polygon(surface, PEAK_MID, [left, apex, right, base])
    pg.draw.polygon(surface, PEAK_LIT, [left, apex, (x + w * .1, y + h * .12)])
    pg.draw.polygon(surface, PEAK_SHADE, [apex, right, base])
    pg.draw.line(surface, (112, 92, 68), apex, base, max(1, ppn // 3))


def _draw_land(main, land, ppn, seed):
    rng = random.Random(seed * 131 + land['id'])
    polygon = land['polygon']
    x0, y0, x1, y1 = land['bounds']
    pad = 3
    ox, oy = int((x0 - pad) * ppn), int((y0 - pad) * ppn)
    w, h = int((x1 - x0 + 2 * pad) * ppn) + 1, int((y1 - y0 + 2 * pad) * ppn) + 1
    local = lambda p: (p[0] * ppn - ox, p[1] * ppn - oy)
    pts = [local(p) for p in polygon]

    detail = pg.Surface((w, h), pg.SRCALPHA)
    pg.draw.polygon(detail, LAND, pts)
    big = land['r'] >= 35
    medium = land['r'] >= 10

    # Pale beach and a lighter coastal strip; darker highlands are blended in later.
    pg.draw.lines(detail, SAND, True, pts, max(2, int(ppn * 1.4)))
    pg.draw.lines(detail, LAND_LIGHT, True, pts, max(2, int(ppn * .6)))

    # Mottled vegetation.
    blobs = int(land['r'] * (5 if big else 2 if medium else .5))
    for _ in range(blobs):
        p = _random_interior(rng, land, 6)
        c = rng.choice(((152, 186, 102), (134, 172, 94), (128, 166, 90), (150, 184, 104)))
        r = rng.uniform(2, 6) * ppn
        pg.draw.circle(detail, c, local(p), int(r))

    rivers = []
    ridges = []
    if medium:
        heading, centre = _principal_heading(polygon)
        spines = rng.randint(2, 4) if big else 1
        for n in range(spines):
            start = _random_interior(rng, land) if n else centre
            if not inside(start, polygon):
                start = _random_interior(rng, land)
            steps = rng.randint(9, 18) if big else rng.randint(5, 9)
            for sign in (0, math.pi):
                path = _interior_walk(rng, polygon, start, heading + sign + rng.uniform(-.5, .5), steps, 4.2 if big else 3.2, .5)
                if len(path) > 1:
                    ridges.append(path)
            if big:
                for p in ridges[-1][::3]:  # side spurs
                    for side in (-1, 1):
                        spur = _interior_walk(rng, polygon, p, heading + side * math.pi / 2 + rng.uniform(-.6, .6), rng.randint(1, 4), 4.5, .6)
                        if len(spur) > 1:
                            ridges.append(spur)

        # Foothills first (darker green swells), then the peaks on top.
        for path in ridges:
            for p in path:
                for _ in range(4):
                    q = (p[0] + rng.gauss(0, 3.6), p[1] + rng.gauss(0, 3.6))
                    if inside(q, polygon):
                        pg.draw.circle(detail, rng.choice(((116, 154, 86), (122, 160, 90), (108, 146, 82))), local(q), int(rng.uniform(2, 4.5) * ppn))

        peaks = []
        for path in ridges:
            for p in path:
                for _ in range(rng.randint(1, 3) if big else rng.randint(1, 2)):
                    q = (p[0] + rng.gauss(0, 1.8), p[1] + rng.gauss(0, 1.8))
                    size = rng.uniform(1.6, 3.8) if big else rng.uniform(1.3, 2.6)
                    if all(inside(c, polygon) for c in ((q[0] - size, q[1]), (q[0] + size, q[1]), (q[0], q[1] - size))):
                        peaks.append((q[1], q[0], size))
        for qy, qx, size in sorted(peaks):
            _peak(detail, rng, *local((qx, qy)), size, ppn)

        # Rivers come from the board itself, so the chart shows the same
        # watercourses the harbour survey was built on.
        for course in land.get('rivers', []):
            line = [local(p) for p in course]
            if len(line) > 1:
                rivers.append(line)
        for line in rivers:
            pg.draw.lines(detail, (96, 162, 212), False, line, max(2, int(ppn * .8)))
            pg.draw.lines(detail, RIVER, False, line, max(1, int(ppn * .45)))
    else:
        for _ in range(int(2 + land['r'] / 2)):
            p = _random_interior(rng, land, 6)
            pg.draw.circle(detail, (92, 134, 76, 220), local(p), max(1, int(ppn * .9)))

    # Clip all detail to the coastline.
    mask = pg.Surface((w, h), pg.SRCALPHA)
    pg.draw.polygon(mask, (255, 255, 255, 255), pts)
    detail.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MIN)
    main.blit(detail, (ox, oy))
    pg.draw.lines(main, OUTLINE, True, [(p[0] * ppn, p[1] * ppn) for p in polygon], max(2, int(ppn * .55)))


# What each biome looks like from above. The relief is carried entirely by
# the shading, so these are flat ground colours with no hills drawn into them.
BIOME_COLOUR = {
    1: (86, 128, 92),     # mangrove, dark and wet
    2: (116, 150, 104),   # marsh
    3: (84, 140, 72),     # jungle
    4: (120, 164, 90),    # forest
    5: (170, 190, 112),   # plains
    6: (196, 192, 122),   # savanna
    7: (140, 162, 100),   # highland
    8: (150, 158, 106),   # mountain
    9: (172, 172, 142),   # peak
}
# Bare rock, blended in as the ground rises.
ROCK = (168, 162, 134)
ROAD = (188, 166, 126)
ROAD_EDGE = (132, 112, 80)
BRIDGE = (236, 222, 190)


def _terrain_image(board):
    """One pixel a nautical mile: biome colour under a hill-shaded relief.

    The mountains used to be little drawn triangles stamped on top of a flat
    wash, which looked like symbols on a tourist map rather than ground. They
    are gone. What makes a range read as a range here is the light: the slope
    of the height field is measured in both directions and the ground colour
    is lifted on the north-west faces and dropped on the south-east ones, the
    way a shaded relief map does it. The picture is then scaled up, which
    softens it into something that looks like country.

    Built once and scaled, rather than drawn feature by feature: painting a
    hundred and fifty thousand cells at chart resolution would take longer
    than the rest of the board put together.
    """
    land = getattr(board, 'landform', None)
    image = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
    if land is None:
        return image
    height = land.height
    biome = land.biome
    solid = board._solid
    SPAN = 2          # how far apart the samples are, in miles
    GAIN = 15.0       # how hard the light falls across a slope
    for (x, y) in land.cells:
        i = y * WIDTH + x
        here = height[i]
        colour = BIOME_COLOUR.get(biome[i], (140, 170, 100))
        west = height[i - SPAN] if (x - SPAN, y) in solid else here
        east = height[i + SPAN] if (x + SPAN, y) in solid else here
        north = height[i - SPAN * WIDTH] if (x, y - SPAN) in solid else here
        south = height[i + SPAN * WIDTH] if (x, y + SPAN) in solid else here
        # Gradient, then the component facing the light in the north-west.
        gx = (east - west) / (2.0 * SPAN * 255.0)
        gy = (south - north) / (2.0 * SPAN * 255.0)
        # The shadows are held back harder than the highlights: a chart that
        # is readable matters more than one that is correctly lit, and deep
        # shadow on a hillside hides whatever is drawn over it.
        lit = 1.0 + max(-.24, min(.30, -(gx + gy) * .7071 * GAIN))
        # High ground loses its green and goes to rock, gradually.
        bare = max(0.0, (here / 255.0 - .62)) * 1.6
        if bare > 0:
            bare = min(.62, bare)
            colour = tuple(colour[k] + (ROCK[k] - colour[k]) * bare for k in range(3))
        image.set_at((x, y), (max(0, min(255, int(colour[0] * lit))),
                              max(0, min(255, int(colour[1] * lit))),
                              max(0, min(255, int(colour[2] * lit))), 255))
    return image


def _draw_water_and_ways(surface, board, ppn):
    """Rivers from the computed drainage, then the roads and their bridges."""
    land = getattr(board, 'landform', None)
    if land is None:
        return
    for river in land.rivers:
        path = [(p[0] * ppn, p[1] * ppn) for p in river['path']]
        if len(path) < 2:
            continue
        # Width follows how much country drains through here, so a headwater
        # stream is a thread and the main valley is a river. The courses are
        # already cut back to the shoreline, so none of this reaches the sea.
        volume = river['flow']
        wide = max(1, int(ppn * (.22 + min(1.1, (volume / 1100.0) ** .55))))
        pg.draw.lines(surface, (64, 112, 152), False, path, wide + max(1, ppn // 3))
        pg.draw.lines(surface, RIVER, False, path, wide)
    for road in getattr(board, 'roads', ()):
        path = [(p[0] * ppn, p[1] * ppn) for p in road['path']]
        if len(path) < 2:
            continue
        # Thin enough to read as a road rather than a ribbon laid over the
        # island, but with an edge, so it still shows at a distant zoom.
        pg.draw.lines(surface, ROAD_EDGE, False, path, max(2, int(ppn * .80)))
        pg.draw.lines(surface, ROAD, False, path, max(1, int(ppn * .40)))
    for bridge in getattr(board, 'bridges', ()):
        x, y = bridge['x'] * ppn, bridge['y'] * ppn
        r = max(2, int(ppn * .6))
        pg.draw.rect(surface, BRIDGE, (x - r, y - r // 2, r * 2, r), border_radius=1)


def build_terrain(board, ppn=4):
    """The whole board as a Surface at ``ppn`` pixels per nautical mile."""
    surface = base_terrain(board, ppn)
    if getattr(board, 'landform', None) is not None:
        _draw_water_and_ways(surface, board, ppn)
        for land in board.land:
            poly = [(p[0] * ppn, p[1] * ppn) for p in land['polygon']]
            pg.draw.lines(surface, OUTLINE, True, poly, max(2, int(ppn * .55)))
    return surface


def base_terrain(board, ppn=4):
    """Everything that a drawn river or road cannot change: sea, shelf, ground.

    Split out from the rest so the map editor can put a stroke on the chart
    without repainting six hundred thousand cells of hill shading. The base
    is built once; each edit copies it and draws the waterways over the copy.
    """
    w, h = WIDTH * ppn, HEIGHT * ppn
    surface = pg.Surface((w, h)).convert()
    for row in range(0, h, 4):
        t = row / h
        c = tuple(int(OCEAN_TOP[i] + (OCEAN_BOTTOM[i] - OCEAN_TOP[i]) * t) for i in range(3))
        pg.draw.rect(surface, c, (0, row, w, 4))
    rng = random.Random(board.seed + 7)
    # Faint swell marks keep the open ocean from looking flat.
    for _ in range(1400):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        length = rng.uniform(3, 9) * ppn / 2
        pg.draw.line(surface, (78, 164, 224), (x, y), (x + length, y + rng.uniform(-1, 1) * ppn / 4), max(1, ppn // 4))

    scale = ppn / 4
    widths = [int(v * scale) for v in (52, 38, 26, 16)]
    for land in board.land:
        poly = [(p[0] * ppn, p[1] * ppn) for p in land['polygon']]
        size = max(.5, min(1, land['r'] / 25))
        for colour, width in zip(SHELF, widths):
            _fat_outline(surface, colour, poly, max(2, int(width * (.45 + .55 * size))))
    if getattr(board, 'landform', None) is not None:
        # The land itself comes from the landform model, so what is drawn is
        # the same ground the game reasons about.
        image = pg.transform.smoothscale(_terrain_image(board), (w, h))
        surface.blit(image, (0, 0))
        for land in board.land:
            poly = [(p[0] * ppn, p[1] * ppn) for p in land['polygon']]
            pg.draw.lines(surface, SAND, True, poly, max(2, int(ppn * 1.0)))
    else:
        for land in board.land:
            _draw_land(surface, land, ppn, board.seed)
    return surface


class TerrainView:
    """Caches terrain mip levels and the scaled crop for the current view."""

    def __init__(self):
        self.board = None
        self.base = None
        self.stamp = None
        self.levels = {}
        self.cache_key = None
        self.cache = None

    def ensure(self, board):
        stamp = getattr(board, 'ink_stamp', 0)
        if self.board is board and self.stamp == stamp:
            return
        if self.board is not board:
            self.board = board
            self.base = base_terrain(board, 4)
        self.stamp = stamp
        self._compose(board)

    def _compose(self, board):
        """Lay the waterways over the base and start the zoom levels again.

        This is what runs after every stroke in the map editor, so it copies
        the finished ground rather than painting it again, and it builds only
        the full-size picture: scaling that down to the smaller zoom levels
        costs more than everything else put together, so each one waits until
        something actually asks to be drawn at it.
        """
        full = self.base.copy()
        if getattr(board, 'landform', None) is not None:
            _draw_water_and_ways(full, board, 4)
            for land in board.land:
                poly = [(p[0] * 4, p[1] * 4) for p in land['polygon']]
                pg.draw.lines(full, OUTLINE, True, poly, 2)
        self.levels = {4: full}
        self.cache_key = None

    def _level(self, n):
        got = self.levels.get(n)
        if got is None:
            got = pg.transform.smoothscale(self.levels[4], (WIDTH * n, HEIGHT * n))
            self.levels[n] = got
        return got

    def draw(self, screen, board, rect, centre, scale):
        self.ensure(board)
        key = (rect.size, round(centre[0], 2), round(centre[1], 2), round(scale, 4))
        if key != self.cache_key:
            level = 1 if scale <= 1 else 2 if scale <= 2 else 4
            src = self._level(level)
            left = centre[0] - rect.w / 2 / scale
            top = centre[1] - rect.h / 2 / scale
            right = left + rect.w / scale
            bottom = top + rect.h / scale
            vx0, vy0 = max(0, left), max(0, top)
            vx1, vy1 = min(WIDTH, right), min(HEIGHT, bottom)
            self.cache = None
            if vx1 > vx0 and vy1 > vy0:
                crop = pg.Rect(int(vx0 * level), int(vy0 * level), max(1, int((vx1 - vx0) * level)), max(1, int((vy1 - vy0) * level)))
                crop.clamp_ip(src.get_rect())
                dest = (max(1, round((vx1 - vx0) * scale)), max(1, round((vy1 - vy0) * scale)))
                image = pg.transform.smoothscale(src.subsurface(crop), dest)
                self.cache = (image, (round((vx0 - left) * scale), round((vy0 - top) * scale)))
            self.cache_key = key
        if self.cache:
            screen.blit(self.cache[0], (rect.x + self.cache[1][0], rect.y + self.cache[1][1]))
