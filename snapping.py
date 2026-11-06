"""Conservative endpoint repairs after the original curve smoothing.

The raw drawing is never changed. An uncertain gap beats an invented join.
"""
import math

SNAP_PLACE = .5
SNAP_JOIN = .5
SNAP_RIVER = .5
SNAP_SEA = 1.0  # one land-raster cell
COAST_RESTORE = 2.0  # only restore a crossing already in the original drawing
EPS = 1e-7


def project(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = dx*dx+dy*dy
    t = max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/length)) if length else 0
    q = [a[0]+t*dx, a[1]+t*dy]
    return math.dist(p, q), q, t


def _key(stroke):
    path = tuple(tuple(p) for p in stroke['path'])
    return (str(stroke.get('land')), min(path, path[::-1]))


def _direction(path, end, span=.1):
    tip = path[end]
    points = path[1:] if end == 0 else reversed(path[:-1])
    direction = [0, 0]
    for p in points:
        d = math.dist(tip, p)
        if d > .1:
            direction = [(tip[0]-p[0])/d, (tip[1]-p[1])/d]
            if d >= span:return direction
    return direction


def _approaches(path, end, point):
    tip = path[end]
    d = math.dist(tip, point)
    if d < .05:
        return True
    direction = _direction(path, end)
    return sum(direction[k]*(point[k]-tip[k])/d for k in (0, 1)) >= .35


def _dry_link(land, a, b, island):
    steps = max(1, math.ceil(math.dist(a, b)*10))
    owner = getattr(land, 'owner', {})
    for n in range(steps+1):
        cell = tuple(int(a[k]+(b[k]-a[k])*n/steps) for k in (0, 1))
        if not land.solid(*cell) or (cell in owner and owner[cell] != island):
            return False
    return True


def _candidates(land, source, end, targets, limit):
    tip = source['path'][end]
    found = []
    for target in targets:
        if target is source or target.get('land') != source.get('land'):
            continue
        best = None
        path = target['path']
        for n, (a, b) in enumerate(zip(path, path[1:])):
            d, q, t = project(tip, a, b)
            if d > limit or not _approaches(source['path'], end, q):
                continue
            span = math.dist(a, b)
            interior = not (n == 0 and t < EPS or n == len(path)-2 and t > 1-EPS)
            if d > .05 and interior and span:
                direction = _direction(source['path'], end)
                if abs(sum(direction[k]*(b[k]-a[k])/span for k in (0, 1))) > .9:
                    continue
            if not _dry_link(land, tip, q, source.get('land')):
                continue
            neighbour = source['path'][1 if end == 0 else -2]
            if math.dist(neighbour,q)<.05 or not _dry_link(land,neighbour,q,source.get('land')):
                continue
            option = (d, tuple(q), n, t)
            if best is None or option < best:
                best = option
        if best is not None:
            found.append((*best, target))
    return sorted(found, key=lambda c: (c[0], c[1], _key(c[4])))


def _unique(candidates):
    if not candidates:
        return None
    first = candidates[0]
    if any(c[0] <= first[0]+.1 and math.dist(c[1], first[1]) > .1
           for c in candidates[1:]):
        return None
    return first


def _water(land, p):
    return not land.solid(int(p[0]), int(p[1]))


def _mouth_candidate(land, river, end):
    tip = river['path'][end]
    hint = river.get('coast_hints',{}).get(end)
    if hint is not None:
        return list(hint) if math.dist(tip,hint)<=COAST_RESTORE else None
    if _water(land, tip):
        return list(tip)
    dx, dy = _direction(river['path'], end)
    if not (dx or dy):
        return None
    # Follow the drawn bearing, never turn sideways to an unrelated bay.
    for n in range(1, math.ceil(SNAP_SEA/.05)+1):
        distance = min(SNAP_SEA, n*.05)
        p = [tip[0]+dx*distance, tip[1]+dy*distance]
        if _water(land, p):
            return p
    return None


def _rivers(land, rivers, tally, audit):
    drained, pending = [], []
    for r in rivers:
        r['mouth'] = r['downstream_end'] = r['drains_to'] = None
        hints=r.get('coast_hints',{})
        choices = [(end, _mouth_candidate(land, r, end)) for end in (hints or (0, -1))]
        choices = [(end, p) for end, p in choices if p is not None]
        if len(choices) == 1:
            end, p = choices[0]
            before = list(r['path'][end])
            r['mouth'], r['downstream_end'] = p, end
            if math.dist(before, p) > EPS:
                r['path'].insert(0, p) if end == 0 else r['path'].append(p)
                tally['mouths'] += 1
                audit['changes'].append({'kind': 'mouth', 'stroke': r.get('stroke_id'),
                                         'before': before, 'after': p})
            drained.append(r)
        elif len(choices) > 1:
            audit['issues'].append({'kind': 'ambiguous river outlets', 'stroke': r.get('stroke_id')})
        elif hints:
            audit['issues'].append({'kind':'original coastline gap exceeds repair limit', 'stroke':r.get('stroke_id')})
        else:
            pending.append(r)
    # Grow a directed forest from proven outlets: no cycles or second mouths.
    # A river reaching the sea never has its headwater snapped to another one.
    while pending:
        accepted = []
        for r in pending:
            options = []
            for end in (0, -1):
                c = _unique(_candidates(land, r, end, drained, SNAP_RIVER))
                if c is not None:
                    options.append((end, c))
            if len(options) != 1:
                continue
            end, c = options[0]
            before = list(r['path'][end])
            r['path'][end] = list(c[1])
            r['downstream_end'], r['drains_to'] = end, c[4].get('stroke_id')
            tally['tributaries'] += 1
            audit['changes'].append({'kind': 'tributary', 'stroke': r.get('stroke_id'),
                                     'target': r['drains_to'], 'before': before, 'after': list(c[1])})
            accepted.append(r)
        if not accepted:
            break
        drained.extend(accepted)
        pending = [r for r in pending if r not in accepted]
    audit['issues'].extend({'kind': 'unresolved river outlet', 'stroke': r.get('stroke_id')}
                           for r in pending)


def _roads(land, roads, places, tally, audit):
    locked, proposals = set(), []
    for r in roads:
        for end in (0, -1):
            c = _unique(_candidates(land, r, end, roads, SNAP_JOIN))
            if c is not None:
                proposals.append((c[0], _key(r), end, r, c))
    for _, _, end, r, c in sorted(proposals, key=lambda p: p[:3]):
        target, segment = c[4], c[2]
        token = (id(r), end)
        if token in locked:
            continue
        d, q, t = project(c[1], target['path'][segment], target['path'][segment+1])
        if d > EPS:
            continue
        before = list(r['path'][end])
        r['path'][end] = list(c[1])
        locked.add(token)
        # Lock receiving end segments so the junction cannot move away later.
        if segment == 0:
            locked.add((id(target), 0))
        if segment == len(target['path'])-2:
            locked.add((id(target), -1))
        if math.dist(before, c[1]) > EPS:
            tally['junctions'] += 1
            audit['changes'].append({'kind': 'junction', 'stroke': r.get('stroke_id'),
                                     'target': target.get('stroke_id'), 'before': before, 'after': list(c[1])})
    marks = []
    if places is not None:
        marks = [(p, None) for p in places]
    else:
        board = land.board
        for site in list(getattr(board, 'sites', ()))+list(getattr(board, 'inland_sites', ())):
            if site.get('place'):
                marks.append((site['point'], site.get('land')))
    for r in roads:
        for end in (0, -1):
            if (id(r), end) in locked:
                continue
            tip = r['path'][end]
            candidates = [(math.dist(tip, p), tuple(p)) for p, island in marks
                          if island in (None, r.get('land')) and math.dist(tip, p) <= SNAP_PLACE
                          and _approaches(r['path'], end, p)
                          and _dry_link(land, tip, p, r.get('land'))]
            candidates.sort()
            if not candidates or (len(candidates)>1 and candidates[1][0]<candidates[0][0]+.1):
                continue
            d, p = candidates[0]
            if d > EPS:
                r['path'][end] = list(p)
                tally['settlements'] += 1
                audit['changes'].append({'kind': 'settlement', 'stroke': r.get('stroke_id'),
                                         'before': list(tip), 'after': list(p)})


def snap_drawn(land, places=None):
    rivers = sorted((r for r in land.rivers if r.get('drawn') and len(r['path']) >= 2), key=_key)
    roads = sorted((r for r in land.roads if r.get('drawn') and len(r['path']) >= 2), key=_key)
    tally = dict.fromkeys(('mouths', 'tributaries', 'settlements', 'junctions'), 0)
    audit = {'changes': [], 'issues': []}
    _rivers(land, rivers, tally, audit)
    _roads(land, roads, places, tally, audit)
    land.connection_audit = audit
    return tally


def segment_crossing(a, b, c, d):
    """An actual crossing, not two painted lines merely being near each other."""
    rx,ry=b[0]-a[0],b[1]-a[1]
    sx,sy=d[0]-c[0],d[1]-c[1]
    cross=rx*sy-ry*sx
    if abs(cross)<EPS:return None  # collinear roads do not get rows of bridges
    qx,qy=c[0]-a[0],c[1]-a[1]
    t=(qx*sy-qy*sx)/cross;u=(qx*ry-qy*rx)/cross
    if -EPS<=t<=1+EPS and -EPS<=u<=1+EPS:
        return [a[0]+t*rx,a[1]+t*ry]
    return None
