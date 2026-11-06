"""What an officer is good at, and exactly how much good it does.

Every trait is a small relative modifier to one named statistic. Nothing
here is flavour: if a trait says four per cent it multiplies the base
figure by 1.04, and if the mechanic it would modify does not exist then
the trait is not in this file.

The rules, in one place because they are easy to get wrong:

  * Percentages are relative. Accurate Gunner takes a 40% chance of a hit
    to 41.2%, not to 43%.
  * A captain's traits reach his own ship. A flag officer's reach every
    eligible ship in his force, his own included.
  * The same trait never stacks. Two Accurate Gunners in one force is
    worth exactly one.
  * Different traits do combine, but the total improvement to any single
    statistic is capped at ten per cent.
  * Everything is computed from the base figure when it is needed. No
    stored value is ever modified, so no bonus can be applied twice, left
    behind after a reassignment, or compounded by a save and reload.
"""

# The statistics a trait can touch. Each is read at the point of use and
# never written back.
SPEED = 'speed'                  # a ship's maximum speed
GUN_RANGE = 'gun_range'          # how far her guns reach
GUN_DAMAGE = 'gun_damage'        # weight of a gun hit
GUN_HIT = 'gun_hit'              # probability a salvo straddles
GUN_CYCLE = 'gun_cycle'          # time between salvoes (lower is better)
TORPEDO_SPEED = 'torpedo_speed'
TORPEDO_DAMAGE = 'torpedo_damage'
FIRE_CONTROL = 'fire_control'    # how fast fires are put out
FLOOD_CONTROL = 'flood_control'  # how fast flooding is contained
GUN_ARMOUR = 'gun_armour'        # incoming gunfire damage (lower is better)
ENGINE_GUARD = 'engine_guard'    # speed lost to engine damage (lower is better)
TURN_RATE = 'turn_rate'
LOOKOUT = 'lookout'              # visual detection range
SHORE_DAMAGE = 'shore_damage'    # gunfire against coastal batteries
LANDING = 'landing'              # marine landing progress
AMMO_USE = 'ammo_use'            # rounds spent per salvo (lower is better)
AMMO_FILL = 'ammo_fill'          # replenishment rate alongside
REPAIR = 'repair'                # hull repair rate alongside
TORPEDO_FILL = 'torpedo_fill'    # torpedo replenishment alongside

# Traits whose statistic is better when it goes *down*. The cap applies to
# the improvement either way, so a 3% reduction counts as 3% towards it.
LOWER_IS_BETTER = frozenset({GUN_CYCLE, GUN_ARMOUR, ENGINE_GUARD, AMMO_USE})

# Which classes a trait is worth anything to. An empty set means all.
ALL = frozenset()
DESTROYERS = frozenset({'DD'})
CRUISERS = frozenset({'CL', 'CA'})
BATTLESHIPS = frozenset({'BB'})
TRANSPORTS = frozenset({'AP', 'AK'})
TORPEDO_CRAFT = frozenset({'DD', 'CL', 'CA'})


class Trait:
    """One named aptitude: the statistic it moves, by how much, for whom."""

    __slots__ = ('name', 'stat', 'amount', 'classes', 'blurb')

    def __init__(self, name, stat, amount, classes=ALL, blurb=''):
        self.name = name
        self.stat = stat
        self.amount = amount          # +.04 is four per cent better
        self.classes = classes
        self.blurb = blurb

    def applies(self, kind):
        return not self.classes or kind in self.classes

    @property
    def effect(self):
        """The line shown on an officer's panel, exact and scoped."""
        return f'{self.name}: {self.blurb}'


TRAITS = [
    Trait('Destroyer Specialist', SPEED, .04, DESTROYERS,
          'destroyer maximum speed +4%'),
    Trait('Cruiser Specialist', GUN_RANGE, .04, CRUISERS,
          'cruiser gun range +4%'),
    Trait('Battleship Specialist', GUN_DAMAGE, .04, BATTLESHIPS,
          'battleship gun damage +4%'),
    Trait('Accurate Gunner', GUN_HIT, .03, ALL,
          'gun hit probability +3%'),
    Trait('Rapid Fire', GUN_CYCLE, .03, ALL,
          'gun salvo cooldown -3%'),
    Trait('Torpedo Marksman', TORPEDO_SPEED, .04, TORPEDO_CRAFT,
          'torpedo speed +4%'),
    Trait('Torpedo Warhead Expert', TORPEDO_DAMAGE, .04, TORPEDO_CRAFT,
          'torpedo damage +4%'),
    Trait('Fire-control Drills', FIRE_CONTROL, .08, ALL,
          'fires put out 8% faster'),
    Trait('Flooding-control Drills', FLOOD_CONTROL, .08, ALL,
          'flooding contained 8% faster'),
    Trait('Hull Preservation', GUN_ARMOUR, .03, ALL,
          'incoming gunfire damage -3%'),
    Trait('Engine Preservation', ENGINE_GUARD, .05, ALL,
          'speed lost to engine damage -5%'),
    Trait('Ship Handler', TURN_RATE, .05, ALL,
          'rate of turn +5%'),
    Trait('Lookout Drills', LOOKOUT, .04, ALL,
          'visual detection range +4%'),
    Trait('Coastal Bombardier', SHORE_DAMAGE, .05, ALL,
          'gunfire against coastal batteries +5%'),
    Trait('Landing Coordinator', LANDING, .04, TRANSPORTS,
          'supported landing progress +4%'),
    Trait('Transport Specialist', SPEED, .04, TRANSPORTS,
          'transport maximum speed +4%'),
    Trait('Ammunition Economiser', AMMO_USE, .05, ALL,
          'ammunition spent on gunfire -5%'),
    Trait('Replenishment Organiser', AMMO_FILL, .06, ALL,
          'ammunition replenishment in port +6%'),
    Trait('Repair Organiser', REPAIR, .05, ALL,
          'hull repair in port +5%'),
    Trait('Torpedo Quartermaster', TORPEDO_FILL, .06, ALL,
          'torpedo replenishment in port +6%'),
]
BY_NAME = {t.name: t for t in TRAITS}

# No single statistic may be improved by more than this, however many
# officers contribute to it.
CAP = .10


def resolve(names, kind):
    """Turn a set of trait names into multipliers for one ship.

    `names` is every trait reaching this ship from every officer who has a
    say in her — already de-duplicated, because the same trait twice is
    worth no more than once. Returns {statistic: multiplier}, with the
    total improvement to each statistic capped.
    """
    gain = {}
    for name in names:
        trait = BY_NAME.get(name)
        if trait is None or not trait.applies(kind):
            continue
        gain[trait.stat] = gain.get(trait.stat, 0.0)+trait.amount
    out = {}
    for stat, amount in gain.items():
        amount = min(CAP, amount)
        out[stat] = 1.0-amount if stat in LOWER_IS_BETTER else 1.0+amount
    return out
