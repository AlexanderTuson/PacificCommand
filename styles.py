"""How an officer prefers to carry out an order.

A style changes decisions, never statistics. High command says what is to
be done — raid his commerce, take that harbour, bring his fleet to action
— and the officer holding the command decides how. Two commanders given
the same order should visibly do it differently and both should still
carry it out.

Styles are expressed as *knobs* rather than as branches, for two reasons.
Branching on style names produces contradictions the moment an officer has
two of them ("Bold" and "Preserving" both rewriting the same if); and a
knob composes — Bold lowers the margin he needs before engaging, Preserving
pulls damaged ships out sooner, and an officer who is both fights early
and sends his cripples home, which is a coherent person rather than a
broken one.

Every knob has a neutral value. An officer with no styles reads exactly as
the fleet average, which is also what an officer from an older save gets.
"""

# The knobs, with what they mean and the value that means 'no opinion'.
#
#   margin        superiority wanted before accepting action (lower = bolder)
#   break_off     how readily he disengages when outmatched (lower = sooner)
#   stand_off     preferred engagement range, as a share of gun range
#   pursue        willingness to chase a retreating enemy
#   detach        hull share at which a damaged ship is sent home (higher = sooner)
#   endurance     how long he will stay out before going back for stores
#   concentrate   preference for mass over coverage
#   disperse      preference for several independent squadrons
#   screen_first  how far he goes after escorts before their charges
#   capital       how far out of his way he goes for heavy ships
#   flank         appetite for sending a division round the enemy's flank
#   reserve       share of the force held back to strike after the enemy commits
#   ambush        prefers waiting on a chokepoint to searching
#   objective     how firmly he ignores targets that are not the mission
#   adapt         how readily he changes plan once made
#   opportunism   how far he will go for an isolated or weakened enemy
#   protect       weight given to covering the vulnerable and the damaged
#   mutual        how closely he keeps his divisions in support
#   staged        prepares and executes in deliberate phases
#   fast          prefers speed over weight when choosing ships
NEUTRAL = {
    'margin': 1.00, 'break_off': 1.00, 'stand_off': 1.00, 'pursue': 1.00,
    'detach': 1.00, 'endurance': 1.00, 'concentrate': 1.00, 'disperse': 1.00,
    'screen_first': 0.0, 'capital': 0.0, 'flank': 0.0, 'reserve': 0.0,
    'ambush': 0.0, 'objective': 0.0, 'adapt': 0.0, 'opportunism': 0.0,
    'protect': 0.0, 'mutual': 0.0, 'staged': 0.0, 'fast': 0.0,
}

# Each style nudges a few knobs and leaves the rest alone. Nothing here
# sets a knob far enough to make a commander suicidal or to let him walk
# away from the job he was given: 'margin' never goes below .62, and no
# style touches whether the mission is carried out at all.
STYLES = {
    'Bold': (
        'accepts greater risk and commits on a smaller margin',
        {'margin': .70, 'break_off': 1.30, 'pursue': 1.25, 'detach': .85}),
    'Methodical': (
        'prepares support and works through an operation in stages',
        {'staged': 1.0, 'margin': 1.15, 'adapt': -.3, 'mutual': .5}),
    'Raiding': (
        'fast forces, a short attack and an early withdrawal',
        {'fast': 1.0, 'break_off': .70, 'stand_off': 1.10, 'endurance': 1.2,
         'margin': 1.10, 'pursue': .70}),
    'Concentrating': (
        'masses the force and wants local superiority before fighting',
        {'concentrate': 1.6, 'disperse': .5, 'margin': 1.25, 'mutual': .8}),
    'Dispersing': (
        'works several independent squadrons for coverage',
        {'disperse': 1.7, 'concentrate': .6, 'mutual': -.4}),
    'Protective': (
        'stands between the enemy and whatever cannot take a hit',
        {'protect': 1.0, 'margin': 1.10, 'mutual': .7, 'pursue': .80}),
    'Preserving': (
        'sends damaged ships back early and keeps the fleet in being',
        {'detach': 1.35, 'break_off': .78, 'margin': 1.12}),
    'Persistent': (
        'stays out longer and works through setbacks',
        {'endurance': 1.6, 'break_off': 1.15, 'detach': .80}),
    'Adaptive': (
        'changes route, formation and plan readily as things develop',
        {'adapt': 1.0, 'opportunism': .4}),
    'Opportunistic': (
        'takes isolated and weakened enemies wherever they turn up',
        {'opportunism': 1.0, 'objective': -.3, 'pursue': 1.15}),
    'Stand-off': (
        'holds the range the guns like and declines close action',
        {'stand_off': 1.18, 'pursue': .85}),
    'Close-action': (
        'closes the range and brings torpedoes to bear',
        {'stand_off': .74, 'margin': .88, 'pursue': 1.10}),
    'Flanking': (
        'detaches a division onto the enemy flank or line of retreat',
        {'flank': 1.0, 'mutual': -.3}),
    'Mutual-support': (
        'keeps the divisions inside supporting distance',
        {'mutual': 1.0, 'flank': -.4, 'disperse': .7}),
    'Pursuing': (
        'presses a beaten enemy while its destruction looks achievable',
        {'pursue': 1.45, 'objective': -.2}),
    'Objective-focused': (
        'does the job as given and ignores what is incidental to it',
        {'objective': 1.0, 'opportunism': -.4, 'pursue': .80}),
    'Ambushing': (
        'waits on the narrows rather than searching the open sea',
        {'ambush': 1.0, 'endurance': 1.15}),
    'Counterattacking': (
        'holds a reserve and strikes once the enemy has committed',
        {'reserve': 1.0, 'margin': 1.08, 'pursue': 1.10}),
    'Screen-breaking': (
        'kills the escorts first to uncover what they are guarding',
        {'screen_first': 1.0}),
    'Capital-hunting': (
        'goes for the heavy ships when the chance is a real one',
        {'capital': 1.0, 'margin': .92}),
}

# Pairs that would describe one officer as two opposite people. Never
# issued together.
INCOMPATIBLE = (
    {'Bold', 'Preserving'}, {'Concentrating', 'Dispersing'},
    {'Stand-off', 'Close-action'}, {'Flanking', 'Mutual-support'},
    {'Pursuing', 'Objective-focused'}, {'Raiding', 'Persistent'},
    {'Methodical', 'Adaptive'}, {'Opportunistic', 'Objective-focused'},
    {'Raiding', 'Concentrating'}, {'Bold', 'Stand-off'},
)

# How far a knob may be pushed by any combination of styles, so two
# compatible styles pulling the same way cannot produce a commander who
# refuses every action or takes every one.
LIMITS = {
    'margin': (.62, 1.45), 'break_off': (.60, 1.55), 'stand_off': (.68, 1.30),
    'pursue': (.55, 1.70), 'detach': (.70, 1.50), 'endurance': (.70, 2.0),
    'concentrate': (.50, 1.90), 'disperse': (.45, 1.90),
}


def compatible(style, held):
    return not any(style in pair and pair & set(held) for pair in INCOMPATIBLE)


def profile(names):
    """Compose a set of styles into one set of knobs."""
    knobs = dict(NEUTRAL)
    for name in names:
        rules = STYLES.get(name)
        if not rules:
            continue
        for knob, value in rules[1].items():
            if knob in LIMITS or knob in ('margin', 'break_off', 'stand_off',
                                          'pursue', 'detach', 'endurance',
                                          'concentrate', 'disperse'):
                # Multiplicative knobs compose by multiplying.
                knobs[knob] = knobs.get(knob, 1.0)*value
            else:
                # Additive leanings simply add, and may cancel out.
                knobs[knob] = knobs.get(knob, 0.0)+value
    for knob, (low, high) in LIMITS.items():
        knobs[knob] = max(low, min(high, knobs[knob]))
    for knob in ('screen_first', 'capital', 'flank', 'reserve', 'ambush',
                 'objective', 'adapt', 'opportunism', 'protect', 'mutual',
                 'staged', 'fast'):
        knobs[knob] = max(-1.0, min(1.6, knobs[knob]))
    return knobs


def describe(name):
    rules = STYLES.get(name)
    return f'{name}: {rules[0]}' if rules else name
