"""Which officer should have which ship.

A recommendation, not a rule: nothing here appoints anybody, it only sorts
the list so the obvious candidate is near the top and says why.

The judgement is deliberately spread across six things, because any one of
them on its own gets a navy wrong. Rate a man on his aptitudes alone and a
captain with three ships to his name and no particular talent never gets a
command, which is the opposite of how a real list works — a record *is* an
aptitude, and the heaviest single component here is what he has actually
done. Rate him on record alone and a destroyer man who has never been near
a battle line gets a battleship.

  rank         the rate the class is normally commanded by          20
  record       ships sunk and actions fought, weighted by the       28
               size of the action
  sea time     how long he has held a command at all                10
  this class   days spent commanding a ship of this very class      16
  aptitudes    the traits that reach a hull of this class           12
  style        how his preferences suit the job the class does      14

An officer with no traits and no style is not thereby a bad officer. He
simply scores nothing from the last twenty-six and everything from the
other seventy-four, which is why a captain credited with three sinkings
outranks an untried man with two aptitudes.
"""
import styles as style_book
import traits as trait_book
from officers import COMMAND_RANK, rank_index

# What each class wants out of the man commanding her, as weights on the
# style knobs. The knobs are in styles.py; a weight says how much this
# class cares about a commander whose preference sits above neutral.
#
# Signs matter and are easy to get backwards. 'margin' is the superiority
# he wants before accepting action, so a *low* margin is a bold officer: a
# battleship wants that and takes a negative weight, a loaded transport
# wants the opposite and takes a positive one.
CLASS_WANTS = {
    # The line of battle: goes for the heavy ships, keeps its divisions
    # together, and is not looking for a way out.
    'BB': {'capital': 1.0, 'concentrate': .6, 'mutual': .4, 'stand_off': .4,
           'margin': -.5, 'break_off': -.4, 'fast': -.3},
    # A heavy cruiser is the ship you send out alone: reach, independence,
    # and an eye for something weaker than herself.
    'CA': {'opportunism': .9, 'endurance': .7, 'fast': .5, 'capital': .3,
           'break_off': .4, 'objective': -.3},
    # A light cruiser leads the screen and covers what cannot take a hit.
    'CL': {'screen_first': .8, 'protect': .6, 'fast': .6, 'mutual': .5,
           'flank': .3},
    # Destroyers: speed, torpedoes, and the nerve to go in close.
    'DD': {'fast': 1.0, 'screen_first': .7, 'ambush': .6, 'flank': .4,
           'protect': .4, 'stand_off': -.8, 'margin': -.3},
    # A loaded transport wants a careful man who finishes the job he was
    # given and does not go chasing anything.
    'AP': {'protect': 1.0, 'staged': .7, 'objective': .7, 'margin': .8,
           'pursue': -.7, 'opportunism': -.5},
    'AK': {'protect': .8, 'objective': .6, 'margin': .8, 'pursue': -.7,
           'opportunism': -.4},
}

# The most each part may contribute. They sum to 100, and a recommendation
# is added on top of that — a man you have marked yourself can score over a
# hundred, which is the point of marking him.
WEIGHTS = {'rank': 18, 'record': 30, 'sea': 10, 'class': 14,
           'traits': 12, 'style': 12, 'commendation': 9}


def class_days(world, officer, kind):
    """Days this officer has had a ship of this class, finished or current."""
    total = 0.0
    for entry in officer.commands:
        if entry.get('kind') != kind:
            continue
        end = entry['to'] if entry['to'] is not None else world.time
        total += max(0.0, end-entry['from'])/1440.0
    return total


def battle_weight(world, officer):
    """Actions fought, each counted for how big an action it was.

    A fleet action with thirty hulls in it and half a dozen sunk is worth
    more on a record than a two-ship brush with a straggler, and the
    chronicle knows the difference.
    """
    index = {b.name: b for b in world.battles}
    total = 0.0
    for name in officer.battles:
        battle = index.get(name)
        if battle is None:
            total += 1.0
            continue
        total += 1.0+min(2.0, len(battle.participants)/8.0+len(battle.losses)/3.0)
    return total


def trait_value(officer, kind):
    """How much this officer's aptitudes are worth to a hull of this class."""
    total = 0.0
    for name in officer.traits:
        trait = trait_book.BY_NAME.get(name)
        if trait is not None and trait.applies(kind):
            total += abs(trait.amount)
    return total


def style_value(officer, kind):
    """How far his preferences lean the way this class needs, −1 to 1."""
    wants = CLASS_WANTS.get(kind)
    if not wants or not officer.styles:
        return 0.0
    knobs = style_book.profile(officer.styles)
    score = weight = 0.0
    for knob, want in wants.items():
        drift = knobs.get(knob, 0.0)-style_book.NEUTRAL.get(knob, 0.0)
        score += drift*want
        weight += abs(want)
    return max(-1.0, min(1.0, score/max(.001, weight)*2.2))


def appraise(world, officer, kind):
    """(score out of 100, [reasons]) for putting this officer in this class.

    The reasons are what the recommendation is shown with. A number nobody
    can argue with is a number nobody trusts.
    """
    if officer.flag:
        return 0, ['of flag rank — commands a force, not a ship']
    if not officer.available:
        return 0, ['not on the active list']
    reasons = []

    wanted = COMMAND_RANK.get(kind, 'Commander')
    gap = rank_index(officer.rank)-rank_index(wanted)
    rank = (WEIGHTS['rank'] if gap == 0 else
            WEIGHTS['rank']*.65 if abs(gap) == 1 else WEIGHTS['rank']*.25)
    if gap == 0:
        reasons.append(f'{officer.rank.lower()}, the rate she is commanded by')
    elif gap > 0:
        reasons.append(f'senior for the rate by {gap} step'+('s' if gap > 1 else ''))
    else:
        reasons.append(f'junior for the rate by {-gap} step'+('s' if gap < -1 else ''))

    actions = battle_weight(world, officer)
    # A sinking is still the thing worth most, but it is no longer the only
    # thing that counts. Damage done carries real weight on its own, so the
    # captain who fought a cruiser to a standstill and lost the kill to
    # somebody else's last salvo is not recorded as having done nothing —
    # about four hundred tons of damage is worth as much as one sinking.
    hurt = getattr(officer, 'damage', 0.0)
    record = min(1.0, officer.kills*.22+hurt/1800.0+actions*.08)
    if officer.kills:
        reasons.append(f'{officer.kills} sunk')
    if hurt >= 25:
        reasons.append(f'{hurt:.0f} damage done')
    if officer.battles:
        reasons.append(f'{len(officer.battles)} action'+('s' if len(officer.battles) > 1 else ''))
    if not officer.kills and not officer.battles and hurt < 25:
        reasons.append('no record yet')

    sea = min(1.0, officer.seniority/2600.0)

    days = class_days(world, officer, kind)
    in_class = min(1.0, days/26.0)
    if days >= 1:
        reasons.append(f'{days:.0f} days in the class')

    aptitude = min(1.0, trait_value(officer, kind)/.10)
    fitting = [n for n in officer.traits
               if (trait_book.BY_NAME.get(n) or trait_book.TRAITS[0]).applies(kind)]
    if fitting:
        reasons.append(', '.join(fitting).lower())

    lean = style_value(officer, kind)
    if officer.styles and abs(lean) > .15:
        reasons.append(('suits her' if lean > 0 else 'ill-suited')+' by temperament')

    # Your own judgement, and the only part of this that arithmetic cannot
    # reach. Three recommendations are worth about as much as a sinking and
    # a half, they never expire, and they are the reason a man can score
    # over a hundred: if you have marked him twice, he should be at the top
    # of the list whatever the figures say.
    marks = len(getattr(officer, 'commendations', ()))
    if marks:
        reasons.insert(0, f'{marks}× mentioned in despatches')

    score = (rank
             + WEIGHTS['record']*record
             + WEIGHTS['sea']*sea
             + WEIGHTS['class']*in_class
             + WEIGHTS['traits']*aptitude
             + WEIGHTS['style']*(lean+1)/2
             + WEIGHTS['commendation']*min(3, marks))
    return int(round(max(0, min(127, score)))), reasons


def best_for(world, kind, side=None, limit=None, pool=None):
    """The officers most worth giving a ship of this class, best first."""
    side = world.me if side is None else side
    officers = pool if pool is not None else world.officers
    graded = []
    for officer in officers:
        if officer.side != side or officer.flag or not officer.available:
            continue
        score, reasons = appraise(world, officer, kind)
        graded.append((score, officer, reasons))
    graded.sort(key=lambda row: (-row[0], -row[1].seniority, row[1].id))
    return graded[:limit] if limit else graded


def best_class(world, officer):
    """The class this officer is best suited to, and the score."""
    if officer.flag:
        return None, 0
    best, pick = -1, None
    for kind in CLASS_WANTS:
        score, _ = appraise(world, officer, kind)
        if score > best:
            best, pick = score, kind
    return pick, best
