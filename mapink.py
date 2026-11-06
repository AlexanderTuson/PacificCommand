"""Hand-drawn rivers and roads, kept beside the save and laid over the map.

The generator makes a passable map. It does not make *your* map. This holds
whatever you draw on the chart and puts it in place of what was generated,
island by island: the moment you draw on an island, that island is yours and
nothing is generated there again.

What is stored is only what you drew — strokes as lists of points in nautical
miles — and the list of islands you have taken
over. Everything derived from them (which cells count as water to cross,
where a road meets a river and therefore needs a bridge, how wide a river
draws) is recomputed on the way in, so the drawn features behave exactly like
the generated ones everywhere else in the game.

The file is keyed to the map seed. The map never changes from campaign to
campaign, so a drawing made today is still in the right place next year; if
the seed ever does change, the old ink is ignored rather than scattered over
the wrong coastline.
"""
import json
import math
import os

INK_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map_ink.json')

RIVER, ROAD = 'river', 'road'
# Hamlets were a third kind of mark. They were never places anything
# happened at and they cluttered the chart, so the tool is gone. The field
# stays so an ink file written when they existed still loads; whatever is
# in it is read and ignored.
HAMLET = 'hamlet'
KINDS = (RIVER, ROAD)


class MapInk:
    """The strokes and marks you have drawn, and the islands you have taken."""

    def __init__(self, seed):
        self.seed = seed
        self.rivers = []        # {'path': [[x, y], ...], 'land': id}
        self.roads = []
        self.hamlets = []       # {'x': x, 'y': y, 'name': str, 'land': id}
        self.hand = set()       # island ids where nothing is generated
        self.dirty = False

    # -- the file --------------------------------------------------------

    # The path is resolved when the call is made, not when the method is
    # defined, so pointing INK_FILE somewhere else actually works. Bound as
    # a default argument it did not, and a test run quietly overwrote the
    # real map.
    @classmethod
    def load(cls, seed, path=None):
        path = path or INK_FILE
        ink = cls(seed)
        try:
            with open(path, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            return ink
        # Ink drawn against a different map would land in the sea.
        if data.get('seed') != seed:
            return ink
        ink.rivers = _strokes(data.get('rivers'))
        ink.roads = _strokes(data.get('roads'))
        # Hamlets are no longer part of the game. An older file may still
        # carry some; they are dropped on the way in rather than refused,
        # so a map drawn before they went still loads whole.
        ink.hamlets = []
        ink.hand = set(data.get('hand', ()))
        return ink

    def save(self, path=None):
        path = path or INK_FILE
        payload = {'seed': self.seed, 'rivers': self.rivers, 'roads': self.roads,
                   'hand': sorted(self.hand)}
        tmp = path+'.tmp'
        with open(tmp, 'w', encoding='utf-8') as fh:
            json.dump(payload, fh)
        os.replace(tmp, path)
        self.dirty = False

    def empty(self):
        return not (self.rivers or self.roads or self.hamlets or self.hand)

    def bank(self, kind):
        return {RIVER: self.rivers, ROAD: self.roads}[kind]

    # -- drawing ---------------------------------------------------------

    def add_stroke(self, kind, points, land_id):
        """Record a finished river or road. Its island becomes hand-drawn."""
        if len(points) < 2:
            return False
        self.bank(kind).append({'path': [[float(p[0]), float(p[1])] for p in points],
                                'land': land_id})
        if land_id is not None:
            self.hand.add(land_id)
        self.dirty = True
        return True


    def undo(self, kind):
        bank = self.bank(kind)
        if not bank:
            return False
        bank.pop()
        self.dirty = True
        return True

    def erase_near(self, x, y, reach=7.0):
        """Rub out whichever drawn thing lies closest to a point."""
        best = None
        for kind in (RIVER, ROAD):
            for n, item in enumerate(self.bank(kind)):
                for px, py in item['path']:
                    d = (px-x)**2+(py-y)**2
                    if best is None or d < best[0]:
                        best = (d, kind, n)
        if best is None or best[0] > reach*reach:
            return None
        _d, kind, n = best
        self.bank(kind).pop(n)
        self.dirty = True
        return kind

    def take(self, land_id):
        """Claim an island: whatever was generated on it goes away."""
        if land_id is None or land_id in self.hand:
            return False
        self.hand.add(land_id)
        self.dirty = True
        return True

    def restore(self, land_id):
        """Give an island back to the generator, drawings and all."""
        if land_id is None or land_id not in self.hand:
            return False
        self.hand.discard(land_id)
        self.rivers = [s for s in self.rivers if s['land'] != land_id]
        self.roads = [s for s in self.roads if s['land'] != land_id]
        self.hamlets = [h for h in self.hamlets if h['land'] != land_id]
        self.dirty = True
        return True

    def count(self, land_id):
        """What has been drawn on one island, for the editor's readout."""
        return (sum(1 for s in self.rivers if s['land'] == land_id),
                sum(1 for s in self.roads if s['land'] == land_id),
                sum(1 for h in self.hamlets if h['land'] == land_id))


def _strokes(raw):
    out = []
    for item in raw or ():
        path = [[float(p[0]), float(p[1])] for p in item.get('path', ())]
        if len(path) > 1:
            out.append({'path': path, 'land': item.get('land')})
    return out


def island_under(board, x, y, reach=40.0):
    """Which landmass a chart position belongs to, or None if it is open sea.

    The land raster answers this exactly wherever the point is actually on
    land, which is what matters: a stroke laid near the edge of a big island
    used to be filed under whichever small neighbour happened to have the
    nearer centre, and then vanished when that island was not the one being
    drawn on. Only a point in the water falls back to a guess, and that
    guess is biased by island size so a big coastline wins over a distant
    islet's middle.
    """
    land = getattr(board, 'landform', None)
    if land is not None:
        owner = getattr(land, 'owner', None)
        if owner:
            got = owner.get((int(x), int(y)))
            if got is not None:
                return got
    best = None
    for mass in board.land:
        gap = math.hypot(mass['x']-x, mass['y']-y)-mass['r']
        if best is None or gap < best[0]:
            best = (gap, mass['id'])
    if best is None or best[0] > reach:
        return None
    return best[1]
