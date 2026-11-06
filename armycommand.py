"""The army half of the opponent's brain: raising troops and using them.

The fleet has had a staff for several versions. The army had nobody at
all: divisions appeared in transports' holds for free, were put on a
beach, besieged whatever they had been landed on and then stood there
for the rest of the war. Nothing marched, nothing concentrated, nothing
was ever bought and nothing was ever dug.

This is the staff that does those things, and it is deliberately laid
out in the same three speeds as `aicommand`:

  Every four hours, with the fleet's conference, it decides what it
  wants under arms — how many divisions and of which arms — and orders
  one at a time from the settlements that can raise them.

  Every five minutes it gives every division ashore a job. That is the
  part that matters: the rule the whole thing is built round is that a
  division does not attack until the ground it is attacking over is
  held in strength, because feeding divisions into a fight one at a
  time is the single thing that loses a land campaign.

  And where it is holding rather than attacking, it digs.

The arms are used for what they are good at rather than counted as
equal: the guns stand off behind the fighting, armour is kept out of
jungle and mountain where it is worth less than the infantry it
displaced, and marines are held back for the transports.
"""
import math

ARMS = ('Infantry', 'Marines', 'Artillery', 'Armour')


class ArmyCommand:
    """Land-campaign thinking, mixed into the World."""

    # -- what the staff wants under arms ----------------------------------

    # The shape of the army used to be four percentage shares applied
    # to a total — 45% infantry, 20% marines, 20% guns, 15% armour.
    # It is now two explicit things, a garrison and a field force,
    # because the shares could not say the one thing that matters:
    # that the infantry are owed to the towns and the rest are not.
    # Rounded against a small total they also gave a one-harbour
    # realm a tank division, which `max(1, …)` per arm then patched.
    #
    # **What an army opens with, rolled inside a band**, the same way
    # the fleet is. The bands overlap hard on purpose: a one-harbour
    # realm can draw five infantry and an eight-settlement power can
    # draw five too, so a great power is reliably larger and never
    # reliably safe. Malay with five divisions on eight settlements
    # cannot cover its own ground, which is the opening a small power
    # needs if it is ever to take a city and keep it.
    #
    # There is no establishment behind these. They are a starting
    # position and nothing else: a realm grows its army for as long as
    # it can pay for one, and what separates a great power from a
    # small one over a campaign is trade, not what it was handed.
    ARMY_BANDS = (
        (8, {'Infantry': (5, 10), 'Marines': (2, 4),
             'Artillery': (1, 3), 'Armour': (1, 3)}),
        (7, {'Infantry': (5, 9), 'Marines': (1, 3),
             'Artillery': (1, 3), 'Armour': (1, 2)}),
        (5, {'Infantry': (4, 8), 'Marines': (1, 3),
             'Artillery': (1, 2), 'Armour': (0, 2)}),
        (4, {'Infantry': (3, 7), 'Marines': (1, 2),
             'Artillery': (1, 2), 'Armour': (0, 1)}),
        (3, {'Infantry': (3, 6), 'Marines': (1, 2),
             'Artillery': (0, 2), 'Armour': (0, 1)}),
        (2, {'Infantry': (2, 5), 'Marines': (0, 2),
             'Artillery': (0, 1), 'Armour': (0, 1)}),
        (0, {'Infantry': (2, 5), 'Marines': (0, 1),
             'Artillery': (0, 1), 'Armour': (0, 1)}),
    )

    # And the kind of army a realm has a taste for, rolled once at the
    # founding beside its navy's. It leans the opening draw and then
    # decides what the depots raise for the rest of the campaign.
    ARMY_CHARACTER = {
        'Line':       {'Infantry': 3.0, 'Marines': 1.0,
                       'Artillery': 1.3, 'Armour': 0.9},
        'Amphibious': {'Infantry': 1.6, 'Marines': 3.0,
                       'Artillery': 1.0, 'Armour': 0.7},
        'Gunnery':    {'Infantry': 1.8, 'Marines': 0.9,
                       'Artillery': 3.0, 'Armour': 1.0},
        'Mechanised': {'Infantry': 1.6, 'Marines': 0.9,
                       'Artillery': 1.2, 'Armour': 3.0},
    }
    # Orders placed per conference. Raising the whole establishment in one
    # afternoon empties the treasury and the granary at a stroke.
    ARMY_PER_CYCLE = 2
    # What the staff sets aside for the army, per division it is short.
    #
    # Measured before this existed: the opponent's treasury sat between
    # twenty and two hundred and fifty credits for the whole of a
    # twenty-day war, because the yards bought a destroyer the moment
    # there was money for one and the land staff — which would not spend
    # below a floor — therefore never spent at all. Twelve divisions were
    # ordered in twenty days, and after the opening its army never
    # attacked anything again. The fleet still has first call; it simply
    # no longer has every call.
    # The land staff's share of the treasury, held back from the yards.
    # A third, and the smaller share of the two, because a hull takes
    # longer to replace than a regiment and a navy that falls behind
    # does not catch up.
    ARMY_PURSE = .33
    ARMY_RESERVE_CAP = 1200.0

    # -- how it fights ----------------------------------------------------

    # Divisions this far apart are one force for the purpose of counting
    # whether there is enough of it to attack with.
    CONCENTRATE = 14.0
    # And how much more of it than the enemy has the staff wants before it
    # goes forward. Below this it falls back on the rally point and waits
    # for the rest, which is the whole of the difference between an army
    # and a queue of divisions.
    ARMY_MARGIN = 1.3
    # Once it is winning it presses: a force that only ever attacks at
    # four to three never finishes anything.
    ARMY_PURSUIT = 1.05
    # How far behind the fighting the guns stand. Inside their own reach,
    # outside everybody else's.
    GUN_LINE = 6.0
    # Armour is not sent into country where it is worth less than the foot
    # it displaced.
    ARMOUR_GROUND = .75
    # How near a settlement counts as garrisoning it.
    GARRISON_REACH = 3.0

    # How far an objective has to have moved before the order is given
    # again. Without this the staff re-issues every march every five
    # minutes as the enemy shifts a hundred yards, which throws away the
    # route each time and costs more than the thinking does.
    ORDER_SLACK = 2.5

    # -- reading the land -------------------------------------------------

    def send_troops(self, u, order, point, target=None):
        """Order a division somewhere, unless that is where it is going.

        `order_troops` already declines to re-plan an identical order.
        This is the looser test it cannot make for itself: an objective
        that has shuffled a mile is the same objective.
        """
        if (u.order == order and u.target == target and u.destination
                and math.dist(u.destination, point) <= self.ORDER_SLACK):
            return False
        return bool(self.order_troops([u.id], order, point, target))

    def land_of(self, point):
        """Which landmass a point stands on, or None for water."""
        lf = self.board.landform
        return lf.island_at(int(point[0]), int(point[1]))

    def nearest_shore(self, point, reach=14.0):
        """Dry ground near a point at sea, searched outward in rings."""
        for radius in (0.0, 2.0, 4.0, 7.0, 10.0, reach):
            for n in range(12):
                a = math.tau*n/12
                spot = self.dry_ground([point[0]+math.cos(a)*radius,
                                        point[1]+math.sin(a)*radius])
                if spot is not None:
                    return spot
        return None

    def army_of(self, side):
        return [u for u in self.infantry
                if u.side == side and u.alive and not u.embarked]

    def berths(self, side):
        """How many regiments this side's shipping could carry at once."""
        from simulation import LIFT
        return sum(LIFT.get(s.kind, 0) for s in self.ships
                   if s.side == side and s.alive and s.kind == 'AP')

    def army_counts(self, side):
        """What is under arms and on order, by arm."""
        counts = {arm: 0 for arm in ARMS}
        for u in self.infantry:
            if u.side == side and u.alive:
                counts[u.kind] = counts.get(u.kind, 0)+1
        for q in self.build_queue:
            if q['side'] == side and q['item'] in counts:
                counts[q['item']] += 1
        return counts

    def army_band(self, side):
        """The band this country's ground puts it in."""
        seats = sum(1 for i in self.islands if i.side == side)
        return next(row for floor, row in self.ARMY_BANDS if seats >= floor)

    def army_character(self, side):
        held = self.powers.get(side)
        name = getattr(held, 'army', '') if held is not None else ''
        return self.ARMY_CHARACTER.get(name, self.ARMY_CHARACTER['Line'])

    def roll_army(self, side):
        """This realm's opening army, drawn for this campaign."""
        band = self.army_band(side)
        taste = self.army_character(side)
        return {arm: self.roll_within(lo, hi, taste.get(arm, 1.0))
                for arm, (lo, hi) in band.items()}

    def army_shape(self, side):
        """What this army is trying to look like, as shares of itself.

        **No establishment and no ceiling**, exactly as the fleet has
        none: a realm raises troops for as long as it can feed and pay
        them. The character decides the shape it grows into; trade and
        conquest decide the size.
        """
        taste = self.army_character(side)
        total = sum(taste.values()) or 1.0
        return {arm: weight/total for arm, weight in taste.items()}

    def next_division(self, side, counts):
        """The arm this army most wants raised next."""
        shape = self.army_shape(side)
        under = sum(counts.values())+1
        return max(shape, key=lambda arm: shape[arm]*under-counts.get(arm, 0))

    def army_reserve(self, side):
        """Credits the yards may not touch, because the army wants them.

        The fleet's purchasing asks this before every order. Nothing is
        held back from a side whose army is already at establishment,
        so a navy fighting for the sea alone is not taxed for an army
        it does not need.
        """
        if side not in self.army_sides:
            return 0.0
        if not self.recruiting_bases(side):
            # Nothing to spend it on. Money held against an order that
            # cannot be placed is money thrown away twice.
            return 0.0
        # A flat share of the purse, because there is no establishment
        # left to be short of. This used to be `ARMY_SHARE` per
        # division the army wanted and did not have, which answered
        # the question "how far below the target are we" — a question
        # with no meaning once a realm simply grows for as long as it
        # can pay. The two services split the treasury instead, and
        # the land staff's share is the smaller because a hull takes
        # longer to replace than a regiment.
        return min(self.ARMY_RESERVE_CAP,
                   max(0.0, self.money.get(side, 0.0))*self.ARMY_PURSE)

    def lift_reserve(self, side):
        """Credits the barracks may not touch, because the army needs
        ships to go anywhere in.

        The mirror of `army_reserve`, and it was missing. The yards ask
        the land staff's permission before every hull; the land staff
        asked nobody, so a realm that lost its transports spent
        everything it earned on divisions and never got another.
        Measured on seed 1: Red was down to no lift by the third day,
        went on raising infantry every day for a week on a treasury
        that never rose above 250, and ended the campaign with
        twenty-four divisions standing on Hold — every one of them on
        an island with no enemy on it and no way to reach one.

        Nothing is held back once the realm has its transports, or
        where it has no yard to build them in.
        """
        from simulation import CATALOG
        afloat = sum(1 for s in self.ships
                     if s.side == side and s.alive and not s.convoy
                     and s.kind == 'AP')
        afloat += sum(1 for q in self.build_queue
                      if q['side'] == side and q['item'] == 'AP')
        if afloat >= self.TRANSPORTS:
            return 0.0
        if not any(i.side == side and self.can_build_at(side, i)
                   for i in self.islands):
            return 0.0
        return float(CATALOG['AP'][0])

    def recruiting_bases(self, side, arm=None):
        """Where it can raise men, best first.

        A town with a short queue and no enemy standing on it. A place
        actually under attack is no use at all: the division arrives into
        the middle of a battle it is too small to affect.

        Marines are raised at harbours. Everything else can come from the
        inland towns, which have no slipway and no other use — but a
        marine division raised three days' march from the water is a
        marine division that misses the landing it was bought for.
        """
        foes = [u for u in self.infantry
                if self.at_war(side, u.side) and u.alive and not u.embarked]
        out = []
        for i in self.islands:
            if not self.can_recruit_at(side, i):
                continue
            if arm == 'Marines' and not i.naval:
                continue
            near = min((math.dist([i.x, i.y], [u.x, u.y]) for u in foes),
                       default=1e9)
            if near < 6.0:
                continue
            queued = sum(1 for q in self.build_queue if q['base'] == i.id)
            if queued >= 5:
                continue
            out.append((queued, -i.level, near, i))
        out.sort(key=lambda row: (row[0], row[2], row[1]))
        return [row[3] for row in out]

    def army_purchase(self, side):
        """Raise the arm this army is furthest from the shape it wants.

        Not "shortest of the establishment" — there is no
        establishment. It raises what its character says it is light
        on relative to the army it already has, for as long as the
        treasury and the granary will carry it.
        """
        if not self.recruiting_bases(side):
            return 0
        from simulation import CATALOG
        held = self.lift_reserve(side)
        placed = 0
        for _ in range(self.ARMY_PER_CYCLE):
            counts = self.army_counts(side)
            order = sorted(ARMS, key=lambda a: -(
                self.army_shape(side).get(a, 0.0)*(sum(counts.values())+1)
                - counts.get(a, 0)))
            for arm in order:
                if self.money.get(side, 0.0)-CATALOG[arm][0] < held:
                    continue
                base = next((b for b in self.recruiting_bases(side, arm)
                             if not self.build_error(side, b.id, arm)), None)
                if base is None:
                    continue
                ok, _why = self.purchase(side, base.id, arm)
                if ok:
                    placed += 1
                    self.chronicle.record(self.time, 'troops_ordered',
                                          side=side, item=arm, base=base.id,
                                          have=counts[arm])
                    break
            else:
                # Nothing could be raised anywhere this cycle.
                break
        return placed

    # A homecoming used to add men to the garrison of the place the
    # division went home to, as flavour. Measured: the Malay Sultanate
    # stood down three divisions on its first conference and its
    # capital went from a garrison of 50 to 400, which is six times
    # what any other settlement in the sector carries — because every
    # transport was lying at the same harbour, so every homecoming
    # landed in the same place. That is a large balance change arriving
    # by the back door of a detail, and nothing had measured whether
    # the sector wants it. The men are discharged and that is all.

    # `where_she_stands`, `dischargeable`, `stand_down` and `army_stand_down` stood here,
    # and they went with the establishment, as `lay_up_fleet` did on
    # the naval side. Discharging men only made sense while there was
    # a target to come back down to. A realm keeps what it has raised,
    # and what a reverse costs it is the ground and the trade that
    # were paying for the army.

    # -- putting them where they are wanted -------------------------------

    def men_near(self, units, point, reach):
        return sum(u.strength for u in units
                   if math.dist([u.x, u.y], point) <= reach)

    def rally_point(self, side, land, toward):
        """Where a force that is not yet strong enough gathers.

        The nearest settlement of ours on this ground to the trouble —
        somewhere with a reason to be defended, which is also where
        reinforcements are going to arrive.
        """
        places = [i for i in self.islands
                  if i.side == side and self.land_of([i.x, i.y]) == land]
        if not places:
            return None
        pick = min(places, key=lambda i: math.dist([i.x, i.y], toward))
        return [pick.x, pick.y]

    def may_march_on(self, side, island):
        """Whether the land staff may put this place under siege.

        Ground belonging to somebody we are at war with, and nothing
        else. This was `i.side != side`, which read correctly while
        'not mine' and 'the enemy's' were the same thing — and with
        thirteen countries on the board meant that any army sharing an
        island with a neighbour marched on its towns, and `provoke`
        turned each of those into a war nobody had decided to fight.
        Measured at seven wars by the second day and ten of thirteen
        countries fighting, which is why a peacetime establishment
        saved nothing: there was no peacetime.

        Wars still start — but at sea, where `best_objective` weighs
        `NEW_WAR` before it opens a landing on a country we are not
        fighting. That makes going to war a decision somebody takes
        rather than a thing the marching orders do by themselves.
        """
        return island.side != side and self.at_war(side, island.side)

    def army_orders(self, side):
        """Give every division ashore a job, landmass by landmass."""
        mine = self.army_of(side)
        if not mine:
            return
        theirs = [u for u in self.infantry
                  if self.at_war(side, u.side) and u.alive and not u.embarked]
        grounds = {}
        for u in mine:
            grounds.setdefault(self.land_of([u.x, u.y]), []).append(u)
        for land, ours in grounds.items():
            if land is None:
                continue
            enemy = [u for u in theirs if self.land_of([u.x, u.y]) == land]
            hostile = [i for i in self.islands
                       if self.may_march_on(side, i)
                       and self.land_of([i.x, i.y]) == land]
            # A division standing in a town we are marching on is that
            # town's garrison, not a field army to be run down: the way
            # to deal with it is to besiege the place it is holding,
            # which fights it where it stands and takes the ground when
            # it breaks. Chasing it instead takes nothing.
            #
            # This was `if enemy: fight_for elif hostile: advance_on`,
            # written when a settlement stood empty and the only troops
            # on an island were a field army. Giving every settlement a
            # garrison made `enemy` permanently non-empty, so the staff
            # never reached `advance_on` — the one place a Besiege order
            # is ever issued — and it became unreachable code on any
            # contested island. Measured over six days of a land war
            # between Malay and Marudu: twelve of thirteen divisions
            # marching every day, six divisions lost between them, and
            # not one of his towns ever with a single division of ours
            # inside reach of it.
            # Incursions first: enemy troops standing on ground of ours
            # are a thing to be beaten, and nothing else matters while
            # they are there. Otherwise the objective is the town, and
            # whatever is defending it gets fought on the way in —
            # `field_combat` does not need to be asked.
            ours_here = [i for i in self.islands if i.side == side
                         and self.land_of([i.x, i.y]) == land]
            incursion = [u for u in enemy
                         if any(math.dist([u.x, u.y], [i.x, i.y])
                                <= self.CONCENTRATE for i in ours_here)]
            if incursion:
                self.fight_for(side, land, ours, incursion)
            elif hostile:
                self.advance_on(side, land, ours, hostile)
            elif enemy:
                self.fight_for(side, land, ours, enemy)
            else:
                self.hold_the_ground(side, land, ours)

    def fight_for(self, side, land, ours, enemy):
        """There is an enemy army on this ground. Beat it.

        Every division is measured against the odds where it would be
        fighting rather than against the odds overall, because the whole
        of a land campaign is whether the men arrive together.
        """
        focus = min(enemy, key=lambda e: min(math.dist([e.x, e.y], [u.x, u.y])
                                             for u in ours))
        spot = [focus.x, focus.y]
        us = self.men_near(ours, spot, self.CONCENTRATE)
        them = self.men_near(enemy, spot, self.CONCENTRATE)
        pressing = us >= them*self.ARMY_MARGIN
        rally = self.rally_point(side, land, spot)
        for u in ours:
            if u.order == 'Retreat':
                continue
            mark = min(enemy, key=lambda e: math.dist([e.x, e.y], [u.x, u.y]))
            goal = [mark.x, mark.y]
            if u.kind == 'Artillery':
                self.post_guns(u, goal, rally)
                continue
            if u.kind == 'Armour' and not pressing:
                # Tanks are not a garrison. Out of reach until the
                # infantry have made somewhere for them to go through.
                if rally:
                    self.send_troops(u, 'March', rally)
                continue
            if u.kind == 'Armour':
                ground = self.board.landform.armour_at(int(goal[0]),
                                                       int(goal[1]))
                if ground < self.ARMOUR_GROUND:
                    if rally:
                        self.send_troops(u, 'March', rally)
                    continue
            # A division already in contact is committed. Ordering it to
            # fall back on the rally point in the middle of an action it
            # is winning throws the action away and gets it caught on the
            # march, which is worth a third of its cover.
            engaged = (math.dist([u.x, u.y], goal) <= self.CONTACT*1.5
                       and us >= them*self.ARMY_PURSUIT)
            if pressing or engaged:
                self.send_troops(u, 'March', goal)
            elif rally and math.dist([u.x, u.y], rally) > self.GARRISON_REACH:
                self.send_troops(u, 'March', rally)
            else:
                self.dig_or_hold(side, u)

    def post_guns(self, u, goal, rally):
        """Artillery stands off behind the line and shoots over it.

        Inside its own eight miles, outside everything else's three, and
        on the bearing the rest of the army is coming from — so when the
        line gives way the guns are behind it rather than in front.
        """
        back = rally or [u.x, u.y]
        dx, dy = back[0]-goal[0], back[1]-goal[1]
        span = math.hypot(dx, dy) or 1.0
        point = [goal[0]+dx/span*self.GUN_LINE, goal[1]+dy/span*self.GUN_LINE]
        ashore = self.dry_ground(point)
        if ashore is None:
            return
        if math.dist([u.x, u.y], ashore) <= 1.5:
            if u.order != 'Hold':
                self.order_troops([u.id], 'Hold')
            return
        self.send_troops(u, 'March', ashore)

    def advance_on(self, side, land, ours, hostile):
        """No enemy army here, but ground that is not ours yet. Take it.

        One objective at a time, and the nearest weak one first. A staff
        that sends one division at each of four settlements takes none
        of them.
        """
        garrison = self.garrison_duty(side, land, ours)
        field = [u for u in ours if u not in garrison]
        if not field:
            return
        centre = [sum(u.x for u in field)/len(field),
                  sum(u.y for u in field)/len(field)]

        def worth(i):
            return (math.dist([i.x, i.y], centre)
                    + i.garrison*.25 + (40 if i.capital else 0))
        prize = min(hostile, key=worth)
        for u in field:
            if u.kind == 'Artillery':
                self.post_guns(u, [prize.x, prize.y],
                               self.rally_point(side, land, [prize.x, prize.y]))
                continue
            self.send_troops(u, 'Besiege', [prize.x, prize.y], prize.id)

    # How near a settlement an enemy has to be before it is worth
    # keeping a division standing on it. Inside this, a place is
    # threatened; outside, it is behind the lines and holding it with
    # troops that could be somewhere else is a division wasted.
    THREATENED = 26.0
    # And the most of its army a realm will ever tie down to garrisons
    # at once, however many of its towns look exposed.
    GARRISON_CAP = .4

    def threatened(self, side, place):
        """Is anything of the enemy's within reach of this settlement?

        Troops on the same ground, or his shipping sighted off the
        coast. A place nobody is near does not need holding.
        """
        for u in self.infantry:
            if (u.alive and not u.embarked and self.at_war(side, u.side)
                    and math.dist([u.x, u.y],
                                  [place.x, place.y]) <= self.THREATENED):
                return True
        seen = self.visible.get(side, ())
        for s in self.ships:
            if (s.alive and not s.convoy and s.id in seen
                    and self.at_war(side, s.side)
                    and math.dist([s.x, s.y],
                                  [place.x, place.y]) <= self.THREATENED):
                return True
        return False

    def garrison_duty(self, side, land, ours):
        """A division standing on each place that is actually threatened.

        **Not on every place, and not half the army.** This used to
        keep one division on each settlement, up to half of everything
        the realm had, whether or not anybody was within a hundred
        miles of it — so the Malay Sultanate fought its wars with six
        divisions out of thirteen while the other seven dug in behind
        the lines against nothing at all. A division pinned to a quiet
        town is a division that cannot answer a landing, reinforce a
        siege, or board a transport, which is most of what an army is
        for.

        What holds a quiet settlement now is its own garrison and
        battery. Troops are for ground somebody is coming for.
        """
        places = sorted((i for i in self.islands
                         if i.side == side
                         and self.land_of([i.x, i.y]) == land
                         and self.threatened(side, i)),
                        key=lambda i: (not i.capital, -i.level))
        kept, spoken = [], set()
        for place in places:
            if len(kept) >= max(1, int(len(ours)*self.GARRISON_CAP)):
                break
            free = [u for u in ours if u.id not in spoken
                    and u.kind in ('Infantry', 'Marines')]
            if not free:
                break
            # Whoever is already there, or already on the way, keeps it.
            # Re-dealing the garrisons by distance every five minutes had
            # two divisions swapping towns for the rest of the war, each
            # marching past the other: twenty-seven thousand marching
            # orders in a twenty-day campaign, and nothing held.
            bound = [u for u in free if self.bound_to(u, place)]
            pick = (min(bound, key=lambda u: u.id) if bound else
                    min(free, key=lambda u: math.dist([u.x, u.y],
                                                      [place.x, place.y])))
            spoken.add(pick.id)
            kept.append(pick)
            if math.dist([pick.x, pick.y],
                         [place.x, place.y]) > self.GARRISON_REACH:
                self.send_troops(pick, 'March', [place.x, place.y])
            else:
                self.dig_or_hold(side, pick)
        return kept

    def bound_to(self, u, place):
        """Is this division holding that place, or on its way to it?"""
        if math.dist([u.x, u.y],
                     [place.x, place.y]) <= self.GARRISON_REACH:
            return True
        return bool(u.order == 'March' and u.destination
                    and math.dist(u.destination,
                                  [place.x, place.y]) <= self.GARRISON_REACH)

    def embarkation_port(self, side, land):
        """The harbour on this ground that troops wait at for shipping.

        Where the transports actually are, first. Men staged at the
        best harbour on the island and shipping assembling at a
        different one is two halves of a landing that never meet.
        """
        ports = [i for i in self.islands
                 if i.side == side and i.naval and i.supplies > 0
                 and self.land_of([i.x, i.y]) == land]
        if not ports:
            return None
        hulls = [s for s in self.ships
                 if s.side == side and s.alive and s.kind == 'AP']

        def worth(i):
            near = sum(1 for s in hulls
                       if math.dist([s.x, s.y], i.anchor) <= self.QUAY_REACH)
            return (near*4, i.level, i.capital)
        return max(ports, key=worth)

    def hold_the_ground(self, side, land, ours):
        """Nothing to fight here. Garrison it, and stage the rest.

        The surplus goes down to the water and waits there. An army that
        stands where it was raised is an army that is three days from
        every ship it owns, and the opponent spent thirteen days of a
        measured campaign with ten divisions holding ground nobody was
        attacking while its transports sailed empty.
        """
        kept = self.garrison_duty(side, land, ours)
        port = self.embarkation_port(side, land)
        berths = self.berths(side)
        staged = sum(len(u.regiments) for u in self.army_of(side)
                     if port is not None
                     and math.dist([u.x, u.y],
                                   [port.x, port.y]) <= self.EMBARK_REACH)
        for u in ours:
            if u in kept or u.order in ('Embark', 'Retreat'):
                continue
            if u.order == 'Besiege' and u.destination:
                continue
            if (port is not None and staged < berths
                    and u.kind in ('Infantry', 'Marines')
                    and math.dist([u.x, u.y],
                                  [port.x, port.y]) > self.GARRISON_REACH):
                if self.send_troops(u, 'March', [port.x, port.y]):
                    staged += len(u.regiments)
                continue
            self.dig_or_hold(side, u)

    # -- digging ----------------------------------------------------------

    # How far out from a settlement its line is dug.
    LINE_STAND = 3.2

    def dig_or_hold(self, side, u):
        """A division with nothing else to do digs, if there is a line.

        Marking the line is the staff's job and happens in `army_fortify`;
        this is the part that puts the men on it.
        """
        if u.kind not in ('Infantry', 'Marines'):
            if u.order != 'Hold':
                self.order_troops([u.id], 'Hold')
            return
        work = min((f for f in self.fortifications
                    if f.side == side and not f.finished
                    and self.land_of(f.path[0]) == self.land_of([u.x, u.y])),
                   key=lambda f: self.near_line([u.x, u.y], f)[0],
                   default=None)
        if work is None:
            if u.order != 'Hold':
                self.order_troops([u.id], 'Hold')
            return
        if u.order != 'Fortify' or u.target != work.id:
            self.order_troops([u.id], 'Fortify', work.path[0], work.id)

    def army_fortify(self, side):
        """Mark out a line in front of a place worth holding.

        One at a time, and only where there is a reason: a settlement on
        ground the enemy is also on, or the headquarters. An arc across
        the approach, far enough out that the guns of a ship lying off
        the harbour are shooting at the line rather than over it.
        """
        unfinished = [f for f in self.fortifications
                      if f.side == side and not f.finished]
        if len(unfinished) >= 2:
            return None
        foes = [u for u in self.infantry
                if self.at_war(side, u.side) and u.alive and not u.embarked]
        for place in sorted((i for i in self.islands if i.side == side),
                            key=lambda i: (not i.capital, -i.level)):
            land = self.land_of([place.x, place.y])
            if land is None:
                continue
            threat = [u for u in foes if self.land_of([u.x, u.y]) == land]
            hostile = [i for i in self.islands
                       if self.may_march_on(side, i)
                       and self.land_of([i.x, i.y]) == land]
            if not threat and not hostile and not place.capital:
                continue
            if any(self.near_line([place.x, place.y], f)[0]
                   < self.LINE_STAND*2.5
                   for f in self.fortifications if f.side == side):
                continue
            toward = ([sum(u.x for u in threat)/len(threat),
                       sum(u.y for u in threat)/len(threat)] if threat
                      else [hostile[0].x, hostile[0].y] if hostile
                      else self.invasion_axis(side, place))
            if toward is None:
                continue
            path = self.line_across(place, toward)
            if path is None:
                continue
            work, _msg = self.lay_fortification(side, path)
            if work is not None:
                return work
        return None

    def invasion_axis(self, side, place):
        """Which way trouble will come from, with none in sight yet.

        The headquarters digs before it is attacked or it does not dig
        at all — a line takes a week and an invasion gives a day's
        notice. With no enemy ashore anywhere the bearing to face is
        the one his fleet would come down: from his own harbours.
        """
        enemies = self.enemies_of(side)
        theirs = [i for i in self.islands if i.side in enemies]
        if not theirs:
            return None
        near = min(theirs, key=lambda i: math.dist([i.x, i.y],
                                                   [place.x, place.y]))
        return [near.x, near.y]

    def line_across(self, place, toward):
        """An arc of dry ground between a settlement and the trouble."""
        angle = math.atan2(toward[1]-place.y, toward[0]-place.x)
        points = []
        for step in (-1, 0, 1):
            swing = angle+step*.62
            spot = self.dry_ground([place.x+math.cos(swing)*self.LINE_STAND,
                                    place.y+math.sin(swing)*self.LINE_STAND])
            if spot is not None and (not points
                                     or math.dist(points[-1], spot) > .8):
                points.append(spot)
        if len(points) < 2:
            return None
        run = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        return points if run >= 1.0 else None

    # -- getting them to sea ----------------------------------------------

    def army_embark(self, side):
        """Fill the transports from the troops ashore.

        A landing campaign asks whether there is a transport with men in
        it before it will open at all, so a staff whose transports are
        always empty never lands anywhere. The marines walk down to the
        ship; the ship does not invent them.
        """
        ships = [s for s in self.ships
                 if s.side == side and s.alive and s.kind == 'AP'
                 and self.lift(s) > 0 and s.order in ('Hold', 'Move', 'Repair')]
        if not ships:
            return 0
        spare = [u for u in self.army_of(side)
                 if u.order in ('Hold', 'Fortify')
                 and u.kind in ('Marines', 'Infantry')]
        if not spare:
            return 0
        # Never strip a landmass of its last defender.
        counts = {}
        for u in self.army_of(side):
            counts[self.land_of([u.x, u.y])] = counts.get(
                self.land_of([u.x, u.y]), 0)+1
        sent = 0
        for ship in ships:
            room = self.lift(ship)
            # Where she is loading from. A transport lying at her
            # anchorage has no dry ground under her, so asking for the
            # land at her position gave nothing and no troops were ever
            # ordered aboard anything.
            quay = self.quay(ship)
            shore = ([quay.x, quay.y] if quay is not None
                     else self.nearest_shore([ship.x, ship.y]))
            if shore is None:
                continue
            land = self.land_of(shore)
            able = [u for u in spare
                    if self.land_of([u.x, u.y]) == land
                    and counts.get(land, 0) > 1]
            able.sort(key=lambda u: (u.kind != 'Marines',
                                     math.dist([u.x, u.y], [ship.x, ship.y])))
            # Berths are counted in regiments, so a full division wants
            # a whole transport and a lone regiment will fill the gap a
            # division left.
            for u in able:
                if len(u.regiments) > room:
                    continue
                self.send_troops(u, 'Embark', [ship.x, ship.y], ship.id)
                room -= len(u.regiments)
                spare.remove(u)
                counts[land] -= 1
                sent += 1
                if room <= 0 or counts.get(land, 0) <= 1:
                    break
        return sent

    # -- the conference ---------------------------------------------------

    def run_army(self, side, buying=False):
        """Everything the land staff does on one cycle."""
        if buying:
            self.army_purchase(side)
            self.army_fortify(side)
        self.army_embark(side)
        self.army_orders(side)
