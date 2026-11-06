"""Deterministic census of the visible map, independent of military strength."""
import math
import random

TARGET_POPULATION = 10_000_000
URBAN_FRACTION = .22

# These describe the same ground and crops used by province descriptions.
# Rural density ceilings prevent a large, remote province becoming a metropolis.
RURAL_WEIGHT = {1: .06, 2: .10, 3: .40, 4: .90, 5: 4.2,
                6: 1.8, 7: .18, 8: .035, 9: .008}
RURAL_CEILING = {1: 16, 2: 24, 3: 100, 4: 180, 5: 700,
                 6: 280, 7: 35, 8: 8, 9: 2}
FARM_LIFT = {'Rice': 2.4, 'Sugar': 2.0, 'Wheat': 1.8, 'Tobacco': 1.6,
             'Copra': 1.5, 'Spices': 1.5, 'Rubber': 1.4, 'Hemp': 1.4,
             'Coffee': 1.4, 'Quinine': 1.2, 'Sago': 1.15}


def apportion(total, weights, ceilings=None):
    """Allocate whole people exactly, with deterministic ties and optional caps."""
    if not weights:
        return {}
    result = {key: 0 for key in weights}
    active = {k: max(0.0, v) for k, v in weights.items()}
    left = total
    while active:
        mass = sum(active.values())
        shares = {k: left*(v/mass if mass else 1/len(active))
                  for k, v in active.items()}
        capped = [k for k in active if ceilings is not None
                  and shares[k] > ceilings[k]]
        if not capped:
            for k, value in shares.items():
                result[k] = int(value)
            remainder = left-sum(result[k] for k in active)
            for k in sorted(active, key=lambda k: (-(shares[k]-int(shares[k])), k))[:remainder]:
                result[k] += 1
            return result
        for k in capped:
            result[k] = ceilings[k]
            left -= ceilings[k]
            del active[k]
    if left:
        raise ValueError('The rural census exceeds the available habitable land')
    return result


def mark_routes(landform):
    """Sample full line segments so sparse hand-drawn strokes count throughout."""
    for p in landform.provinces:
        p['river'] = p['mouth'] = p['road'] = False
    for kind, strokes in (('river', landform.rivers), ('road', landform.roads)):
        for stroke in strokes:
            path = stroke['path']
            for a, b in zip(path, path[1:]):
                steps = max(1, math.ceil(math.dist(a, b)))
                for n in range(steps+1):
                    x, y = (a[j]+(b[j]-a[j])*n/steps for j in (0, 1))
                    p = landform.province_at(x, y)
                    if p is not None and p['land'] == stroke['land']:
                        p[kind] = True
            if kind == 'river':
                # Drawn courses may run either direction. Only an established
                # coastal outlet is a mouth; a tributary's junction is not.
                ends = path[-2:]
                if stroke.get('drawn'):
                    if stroke.get('mouth') is None:continue
                    ends = path[:2] if stroke.get('downstream_end') == 0 else path[-2:]
                for x, y in ends:
                    p = landform.province_at(x, y)
                    if p is not None and p['land'] == stroke['land']:
                        p['mouth'] = True


def settlement_label(people, district_people):
    """Settlement size, with a modest allowance for a substantial district hub."""
    if people >= 50_000 or (people >= 25_000 and district_people >= 250_000):
        return 'City'
    if people >= 2_500 or (people >= 1_500 and district_people >= 30_000):
        return 'Town'
    return 'Village' if people >= 300 else 'Anchorage'


def port_levels(bases, landform):
    """Compare coastal centres globally, using residents and district output.

    Population and export tonnage each contribute half the score. Scaling
    the combined scores across the whole sector makes the lowest level 1
    and the highest level 5 without tying any level to a settlement label.
    """
    ports = [b for b in bases if b.naval]
    if not ports:
        return {}
    output = {b.id: sum(p['output'] for p in landform.provinces_of(b.id)
                       if p['resource']) for b in ports}
    max_people = max(1, max(b.people for b in ports))
    max_output = max(1, max(output.values()))
    scores = {b.id: .5*b.people/max_people + .5*output[b.id]/max_output
              for b in ports}
    low, high = min(scores.values()), max(scores.values())
    if high == low:
        return {b.id: 3 for b in ports}
    return {bid: 1+min(4, int(4*(score-low)/(high-low)+.5))
            for bid, score in scores.items()}


def take_census(landform, bases=()):
    from landform import ISLAND_DENSITY, OUTLYING_DENSITY
    if not landform.provinces:
        return
    mark_routes(landform)
    names = {l['id']: l['name'].replace(' Island', '').replace(' Islet', '')
             for l in landform.board.land}
    seats = {}
    for base in bases:
        p = landform.province_at(base.x, base.y)
        if p is not None and p.get('base') == base.id:
            seats[base.id] = p
    weights, caps = {}, {}
    for p in landform.provinces:
        access = 1.0 + .65*p['road'] + .45*p['river'] + .25*p['mouth']
        if p['shore'] <= 2:
            access += .35
        elif not p['road'] and not p['river']:
            access *= .40
        farm = FARM_LIFT.get(p['resource'], 1.0)
        history = ISLAND_DENSITY.get(names.get(p['land']), OUTLYING_DENSITY)
        spread = random.Random(landform.seed ^ (p['id']*2654435761)).uniform(.9, 1.1)
        weights[p['id']] = p['area']*RURAL_WEIGHT.get(p['biome'], .4)*access*farm*history*spread
        caps[p['id']] = int(p['area']*RURAL_CEILING.get(p['biome'], 100))
    urban_total = round(TARGET_POPULATION*URBAN_FRACTION) if seats else 0
    rural = apportion(TARGET_POPULATION-urban_total, weights, caps)
    for p in landform.provinces:
        p['rural_people'] = rural[p['id']]
        p['centre_people'] = 0
        p['people'] = rural[p['id']]
    # A larger hinterland supports a greater share of concentrated employment.
    # Grade never feeds back into the count, and no game RNG is consumed.
    country = {b.id: sum(rural[p['id']] for p in landform.provinces_of(b.id))
               for b in bases}
    urban_weights = {bid: max(1, country[bid])*(.10+.14*min(1, country[bid]/200_000))
                     for bid in seats}
    urban = apportion(urban_total, urban_weights)
    for bid, p in seats.items():
        p['centre_people'] += urban[bid]
        p['people'] += urban[bid]
    for base in bases:
        held = landform.provinces_of(base.id)
        base.people = urban.get(base.id, 0)
        base.district_people = sum(p['people'] for p in held)
        base.place = settlement_label(base.people, base.district_people)
        base.territory = len(held)
        base.acreage = sum(p['area'] for p in held)
        base.outgrown = False
