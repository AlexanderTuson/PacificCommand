"""Name generator for the persona system.

The data lives in `persona_data`, one module per power. This file holds the
rules that turn it into officer names and ship names.

Two layers, kept apart on purpose.

A CULTURE holds real material from one people: given names, surnames, and
real ship names by class. Nothing in a culture is invented or hybrid. A
culture that already has an officer tradition in `officer_names` can point at
it with an 'officers' key instead of repeating the names.

A PERSONA is a recipe over three cultures: a root and two extras, one
destroyer theme, and its own fused officer names. Officers may be fused; ships
never are.

Ship classes, as designed in PERSONAS.md:
    BB  the grand things of the culture (mountains, rulers, great battles,
        sacred places, the realm itself)
    CA  heavy cruisers: real places (cities, provinces, rivers, ranges)
    CL  light cruisers: real famous people, taken whole from one culture
    DD  one uniform theme per persona, real words for it in each culture
    AP, AK  real harbours, trading posts and landfalls

Officer names are drawn in four kinds, a quarter each:
    fused   hybrid given name + hybrid surname (persona-specific)
    short   a short given name or nickname + a plain surname
    mono    given name and surname from one culture
    dual    given name from one culture, surname from another
Surnames are never reused within one navy, as in officer_names.

All text is plain ASCII with no diacritics. '~' inside a name is a space.
"""
import random

import officer_names
from persona_data import CULTURES, PERSONAS

SHORT_LIMIT = 6          # letters, when a culture gives no short list
FUSED_GIVEN_LIMIT = 9    # letters, for built fused given names
FEMALE_SHARE = .10
KINDS = ('fused', 'short', 'mono', 'dual')


def _words(text):
    return [w.replace('~', ' ') for w in text.split()]


_CACHE = {}


def _cached(key, build):
    if key not in _CACHE:
        _CACHE[key] = build()
    return _CACHE[key]


def culture_given(key, sex):
    c = CULTURES[key]
    field = 'given_f' if sex == 'f' else 'given_m'
    if field in c:
        return _words(c[field])
    male, female = officer_names.given_names(c['officers'])
    return list(female if sex == 'f' else male)


def culture_short(key, sex):
    c = CULTURES[key]
    field = 'short_f' if sex == 'f' else 'short_m'
    if field in c:
        return _words(c[field])
    shorts = [n for n in culture_given(key, sex) if len(n) <= SHORT_LIMIT]
    return shorts or culture_given(key, sex)


def culture_surnames(key):
    """(handwritten core, composed overflow). The core is always tried first."""
    def build():
        c = CULTURES[key]
        if 'surnames' in c:
            # Handwritten names lead; an existing tradition supplies overflow.
            tail = []
            if c.get('officers'):
                _core, tail = officer_names.surname_tiers(c['officers'])
            return _words(c['surnames']), list(tail)
        core, tail = officer_names.surname_tiers(c['officers'])
        return list(core), list(tail)
    return _cached(('sur', key), build)


def cultures_of(persona):
    return [persona['root']] + list(persona['extras'])


def fused_surnames(persona):
    """Handwritten fused surnames, then every left+right combination."""
    def build():
        core = _words(persona['fused_surnames'])
        seen = {n.lower() for n in core}
        tail = []
        for a in _words(persona.get('fused_left', '')):
            for b in _words(persona.get('fused_right', '')):
                name = a + b
                if name.lower() not in seen:
                    seen.add(name.lower())
                    tail.append(name)
        return core, tail
    return _cached(('fus', persona['title']), build)


def _surname_from(rng, core, tail, used):
    """An unused surname: from the core if one is left, else the overflow."""
    for pool in (core, tail):
        free = [s for s in pool if s.lower() not in used]
        if free:
            return rng.choice(free)
    return None


def fused_givens(persona, sex):
    """Handwritten fused given names, plus left+right combinations for men."""
    def build():
        names = _words(persona['fused_given_' + sex])
        # Hand-written hybrids can run long; drop the unwieldy ones if
        # enough sayable names remain.
        short = [n for n in names if len(n) <= FUSED_GIVEN_LIMIT + 1]
        if len(short) >= 8:
            names = short
        if sex == 'm':
            seen = {n.lower() for n in names}
            for a in _words(persona.get('fused_given_left', '')):
                for b in _words(persona.get('fused_given_right', '')):
                    # Keep them sayable: nothing over nine letters.
                    if len(a + b) <= FUSED_GIVEN_LIMIT and (a + b).lower() not in seen:
                        seen.add((a + b).lower())
                        names.append(a + b)
        return names
    return _cached(('fgv', persona['title'], sex), build)


def officer_name(persona, rng, used_surnames, kind=None):
    """One officer, as (kind, 'Given Surname'). Surnames never repeat."""
    sex = 'f' if rng.random() < FEMALE_SHARE else 'm'
    cultures = cultures_of(persona)
    kind = kind or rng.choice(KINDS)
    for attempt in (kind, 'mono', 'dual'):
        if attempt == 'fused':
            given = rng.choice(fused_givens(persona, sex))
            surname = _surname_from(rng, *fused_surnames(persona), used_surnames)
        elif attempt == 'short':
            given = rng.choice(culture_short(rng.choice(cultures), sex))
            home = rng.choice(cultures)
            surname = _surname_from(rng, *culture_surnames(home), used_surnames)
        elif attempt == 'mono':
            home = rng.choice(cultures)
            given = rng.choice(culture_given(home, sex))
            surname = _surname_from(rng, *culture_surnames(home), used_surnames)
        else:
            a, b = rng.sample(cultures, 2)
            given = rng.choice(culture_given(a, sex))
            surname = _surname_from(rng, *culture_surnames(b), used_surnames)
        if surname:
            used_surnames.add(surname.lower())
            return attempt, f'{given} {surname}'
    # Last resort: any surname left anywhere in the persona, fused or not.
    pools = [culture_surnames(c) for c in cultures] + [fused_surnames(persona)]
    rng.shuffle(pools)
    for core, tail in pools:
        surname = _surname_from(rng, core, tail, used_surnames)
        if surname:
            used_surnames.add(surname.lower())
            home = rng.choice(cultures)
            return 'dual', f'{rng.choice(culture_given(home, sex))} {surname}'
    raise RuntimeError('every surname in every culture of this persona is taken')


def ship_pool(persona):
    """Ship names per class, interleaved so the root leads and extras follow."""
    cultures = cultures_of(persona)
    theme = persona['dd_theme']
    weights = [2] + [1] * (len(cultures) - 1)         # root two to one

    def gather(field, sub=None):
        banks = []
        for key in cultures:
            c = CULTURES[key]
            text = c[field].get(sub, '') if sub else c[field]
            banks.append(_words(text))
        out, seen = [], set()
        cursors = [0] * len(banks)
        while any(cursors[i] < len(banks[i]) for i in range(len(banks))):
            for i, bank in enumerate(banks):
                for _ in range(weights[i]):
                    if cursors[i] < len(bank):
                        name = bank[cursors[i]]
                        cursors[i] += 1
                        if name.lower() not in seen:
                            seen.add(name.lower())
                            out.append(name)
        return out

    harbours = gather('harbours')
    return {
        'BB': gather('BB'), 'CA': gather('CA'), 'CL': gather('CL'),
        'DD': gather('themes', theme),
        'AP': harbours[0::2], 'AK': harbours[1::2],
    }


MINIMUM = {'BB': 12, 'CA': 14, 'CL': 12, 'DD': 8, 'harbours': 10}


def audit(persona):
    """Problems to fix before a persona is used."""
    problems = []
    pool = ship_pool(persona)
    seen = {}
    for cls, names in pool.items():
        for n in names:
            if n.lower() in seen and seen[n.lower()] != cls:
                problems.append(f'{n} is in both {seen[n.lower()]} and {cls}')
            seen.setdefault(n.lower(), cls)
    for key in cultures_of(persona):
        c = CULTURES[key]
        for field, need in (('BB', 12), ('CA', 14), ('CL', 10)):
            if len(_words(c[field])) < need:
                problems.append(f'{key}: {field} has {len(_words(c[field]))}, wants {need}')
        if len(_words(c['harbours'])) < 10:
            problems.append(f'{key}: harbours short')
        for text in [v for f, v in c.items() if isinstance(v, str)]:
            if not text.isascii():
                problems.append(f'{key}: non-ASCII text')
        core, tail = culture_surnames(key)
        if len(core) + len(tail) < 60:
            problems.append(f'{key}: only {len(core) + len(tail)} surnames')
    core, tail = fused_surnames(persona)
    if len(core) + len(tail) < 60:
        problems.append(f'fused surnames: only {len(core) + len(tail)}')
    if not pool['DD']:
        problems.append('no destroyer names')
    return problems


def sample(persona_key, officers=24, seed=7):
    persona = PERSONAS[persona_key]
    print(persona['title'], '|', persona['leader'])
    print('  cultures:', ', '.join(cultures_of(persona)), '| destroyers:', persona['dd_theme'])
    rng = random.Random(seed)
    used = set()
    print('\nOFFICERS')
    for _ in range(officers):
        kind, name = officer_name(persona, rng, used)
        print(f'  {kind:6} {name}')
    print('\nSHIPS')
    for cls, names in ship_pool(persona).items():
        print(f'  {cls}: {", ".join(names[:14])}  ({len(names)})')
    print('\nAUDIT', audit(persona) or 'clean')


def stress(persona_key, navy=400, seed=1):
    """Can the persona name a whole navy without running out of surnames?"""
    persona = PERSONAS[persona_key]
    rng = random.Random(seed)
    used, counts = set(), {k: 0 for k in KINDS}
    for _ in range(navy):
        kind, _name = officer_name(persona, rng, used)
        counts[kind] += 1
    return counts


if __name__ == '__main__':
    import sys
    for key in (sys.argv[1:] or list(PERSONAS)):
        sample(key)
        print('  400-officer navy, kinds actually drawn:', stress(key))
        print()

