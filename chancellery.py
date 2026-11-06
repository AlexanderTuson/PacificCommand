"""The foreign office: what a country will agree to, and what it costs.

`diplomacy.py` is the register. It records what has been agreed and
answers questions about it, and its docstring says outright that it
decides nothing. This is the other half — the staff that works out
what to propose, what to accept, and what the whole business is worth.

**Everything goes through one evaluator.** Buying a harbour, suing for
peace, signing a trade pact and bribing somebody out of a war are the
same operation with different clauses in it, and `value_to` prices all
of them in the asking country's own terms: what it is short of, what
it has already lost, and how it feels about the government across the
table. A menu of fixed offers would have been a third of the code and
would have had thirteen staffs choosing from the same five sentences
for a whole campaign.

**What is not here, and why.** The plan named nine clause kinds. Three
of them are not in `CLAUSES`:

- `material`, because a cargo of iron is delivered by sea or it is not
  delivered at all. The game's standing position is that strategic
  materials cannot be bought (`simulation.MATERIALS`), and the
  reconciliation is that you negotiate a *shipment* from a country
  that holds the ground — which needs the cross-border convoy that
  Phase 5 adds. Teleporting the tonnage in the meantime would be the
  market the design says there is not.
- `passage` and `embargo`, because nothing in the simulation would
  read either one today. There is no rule against sailing through
  somebody's water and no trade between powers to forbid. A clause
  the game ignores is worse than a clause that does not exist: it
  signs, it reads convincingly in the chronicle, and it does nothing.

The other six are performed in full by `enact`.
"""
from dataclasses import dataclass, field, asdict

from diplomacy import PEACE, TRADE, ALLIANCE
from operations import PORT_TRADE

# Clauses that bind both signatories rather than one. A peace is not a
# thing one country hands the other; it is the state they are both in
# afterwards. The evaluator counts these as received by whoever it is
# pricing the deal for, whichever column they were written in.
MUTUAL = ('peace', 'non_aggression', 'alliance', 'trade_pact')
CLAUSES = ('credits', 'cede', 'material')+MUTUAL


@dataclass
class Clause:
    """One term of a deal.

    Deliberately one flat record rather than a class per kind. There
    are six kinds, they differ by two fields, and a hierarchy would
    have bought nothing but a longer import line and a save format
    that has to remember which subclass each row was.
    """
    kind: str
    amount: float = 0.0       # credits, days, tons, or a pact's split
    base: int = -1            # the settlement a `cede` clause moves
    item: str = ''            # the material a `material` clause ships

    def __str__(self):
        if self.kind == 'credits':
            return f'{self.amount:,.0f} credits'
        if self.kind == 'material':
            return f'{self.amount:,.0f} tons of {self.item.lower()}'
        if self.kind == 'cede':
            return 'a settlement'
        if self.kind == 'non_aggression':
            return f'no aggression for {self.amount/1440.0:.0f} days'
        if self.kind == 'trade_pact':
            return f'a trade pact at {self.amount:.0%}'
        return self.kind.replace('_', ' ')


@dataclass
class Deal:
    """Two columns of clauses and the two governments behind them.

    `give` is what the proposer undertakes to do and `take` is what he
    is asking for. Mutual clauses may be written in either and mean
    the same thing; by convention they go in `give`, because a peace
    is something you offer rather than something you demand.
    """
    proposer: str
    other: str
    give: list = field(default_factory=list)
    take: list = field(default_factory=list)
    opened: float = 0.0
    reason: str = ''
    # Set when the deal is put to the player rather than settled
    # between two staffs, so the interface can find it again.
    despatch: int = 0

    def partner(self, side):
        return self.other if side == self.proposer else self.proposer

    def clauses(self):
        return list(self.give)+list(self.take)


# -- what things are worth ------------------------------------------------

# A country's bargaining character. Four dials, set from its tier and
# then nudged by its own name so that two great powers do not haggle
# identically — deterministically, from the letters of the key, because
# Python randomises string hashing per process and a sector whose
# politics changed between two runs of the same seed could not be
# benchmarked.
#
#   aggression  how readily it would rather take a thing than buy it
#   greed       how much it wants ground for its own sake
#   loyalty     how long an agreement is worth to it
#   price       how dearly it holds what it already has
#
# `price` above 1 is loss aversion, and it is the dial that keeps the
# staffs from trading the same harbour back and forth forever: a thing
# in hand is worth more than the same thing offered, so a swap of
# equals is refused by both sides rather than accepted by both.
TEMPERS = {
    'Great':      {'aggression': .80, 'greed': .70, 'loyalty': .40, 'price': 1.10},
    'Middle':     {'aggression': .60, 'greed': .60, 'loyalty': .55, 'price': 1.15},
    'Small':      {'aggression': .40, 'greed': .50, 'loyalty': .70, 'price': 1.25},
    'City state': {'aggression': .25, 'greed': .40, 'loyalty': .85, 'price': 1.35},
}
TEMPER_SPREAD = .09


def temper_of(key, tier):
    """A realm's bargaining character, the same in every campaign."""
    base = dict(TEMPERS.get(tier, TEMPERS['Middle']))
    lean = ((sum(ord(c) for c in key) % 7)-3)/3.0      # -1 .. 1
    for dial in ('aggression', 'greed', 'loyalty'):
        base[dial] = round(min(1.0, max(.05, base[dial]+lean*TEMPER_SPREAD)), 3)
    return base


class Chancellery:
    """Mixed into World. Values deals, signs them, and proposes them."""

    # -- the character of each government ---------------------------------

    def enrol_tempers(self):
        """Fill in every power's bargaining character.

        Called at the founding and again on load, because `temper` is
        derived from the key and the tier and so never needs saving —
        and a save written before there was a foreign office has none.
        """
        for key, power in self.powers.items():
            if not power.temper:
                power.temper = temper_of(key, power.tier)
        return self.powers

    def temper(self, side, dial, fallback=.5):
        power = self.powers.get(side)
        if power is None:
            return fallback
        if not power.temper:
            power.temper = temper_of(side, power.tier)
        return power.temper.get(dial, fallback)

    # -- what a settlement is worth ---------------------------------------

    # A village with a jetty, before anything is added for the harbour.
    # Set against the treasury rather than against a hull: a middle
    # power draws a few hundred credits a day, so a bare settlement at
    # nine hundred is several days' income and a developed harbour is a
    # fortnight's. Ground should be expensive enough that buying it is
    # a real alternative to taking it and not a cheaper one.
    SEAT_BASE = 900.0
    SEAT_PER_LEVEL = 320.0
    # Ground on your own island, which is worth more to you than to
    # anybody else and is the whole reason a border is interesting.
    # Not `HOME_GROUND`: `HighCommand` already carries that name for
    # the tiers that fight at home, and it resolves first in the MRO,
    # so the multiplication here silently got a tuple of tier names.
    HOME_GROUND_WORTH = 1.8
    # The seat of government. Not infinite, because a country that is
    # losing badly enough might really hand it over — but high enough
    # that nothing short of that buys it.
    SEAT_OF_GOVERNMENT = 7.0

    def seat_worth(self, side, island):
        """What a settlement is worth to one particular government."""
        if island is None:
            return 0.0
        worth = self.SEAT_BASE+self.SEAT_PER_LEVEL*max(0, island.level)
        power = self.powers.get(side)
        if power is not None and island.geo_id == power.home_land:
            worth *= self.HOME_GROUND_WORTH
        if island.capital and island.side == side:
            worth *= self.SEAT_OF_GOVERNMENT
        # A country that wants ground for its own sake pays over the
        # odds for it, and one that does not is hard to sell a harbour.
        return worth*(.6+.8*self.temper(side, 'greed'))

    # -- what a war is worth getting out of -------------------------------

    # Hulls and divisions in the same currency, so that one number says
    # how a war is going. A division is worth less than a warship here
    # because it is the fleet that decides whether the next settlement
    # changes hands.
    HULL_WEIGHT = 1.0
    DIVISION_WEIGHT = .6

    def martial_strength(self, side):
        """One number for what a country can presently bring to bear."""
        hulls = sum(self.HULL_WEIGHT for s in self.ships
                    if s.side == side and s.alive)
        men = sum(self.DIVISION_WEIGHT for u in self.infantry
                  if u.side == side and u.alive)
        return hulls+men

    # What getting out of a war is worth to the side that is losing it,
    # at its very worst. A country being dismantled will pay more than
    # a settlement is worth to be left alone, which is what makes a
    # punitive peace possible at all.
    PEACE_WORTH = 2600.0
    # How badly a war has to be going before getting out of it is worth
    # anything at all, as a share of the two sides' combined strength.
    #
    # Measured: the knee was at .35, which made an even war worth six
    # hundred credits to end. The consequence was that *every* war in
    # the sector drew a peace offer within hours of starting — Red
    # offered Blue peace on the morning of the first day, for
    # thirty-one credits, before either fleet had sighted the other.
    # A country wants out of a war it is losing, not out of a war. At
    # .55 an even fight is worth nothing to stop and the offers come
    # only once somebody is plainly behind.
    PEACE_KNEE = .55
    # What a government that is *winning* gives up by stopping: the
    # ground it was about to take. A cost, so it reads as a negative
    # worth, and the whole reason it exists is that without it the
    # winner valued peace at exactly nothing.
    #
    # Measured, and it was the bug that stopped the sector fighting at
    # all. Peace cost a winner zero, so any bribe at all cleared the
    # bar: Marudu bought its way out of the Malay war within hours of
    # it starting for six hundred and thirty-one credits, every other
    # war in the sector went the same way, and over ten days **not one
    # settlement anywhere changed hands**. Four landings sailed and
    # none of them ever put a man ashore, because the war each was
    # mounted for had been settled before the transports arrived.
    #
    # At 2200 a clearly-winning power wants something near a thousand
    # credits over the asking price before it will stop, which is more
    # than a losing country has in its exchequer — so it has to offer
    # ground instead, or go on fighting.
    PLUNDER = 2200.0
    # How much of a settlement's worth a government writes off when it
    # is losing the war the settlement would be ceded in. At .7 a
    # country being dismantled prices its towns at a third of what it
    # would hold out for in peacetime, which is what makes a
    # negotiated surrender possible at all rather than a thing both
    # sides want and neither can reach.
    DOOMED = .7

    def plight_of(self, side, other):
        """How badly this would go for us, 0 to 1.

        0 when we are the only ones left standing and 1 when they are.
        Counted off what the two can still put in the field, and then
        made worse by any of our ground they are already holding: a war
        going badly on the map is worse than one going badly on paper.
        """
        mine = self.martial_strength(side)
        theirs = self.martial_strength(other)
        if mine+theirs <= 0:
            return .5
        # Ground of ours they have their hands on *now*: our own
        # settlements with their capture meter running.
        #
        # This read "any settlement they hold on our home island",
        # which is a different thing entirely and was wrong for the
        # four realms that matter most. Natuna carries the Malay
        # Sultanate and Greater Marudu and Siargao carries Tayabas and
        # Benguet — so each of those pairs counted its neighbour's
        # ordinary territory, held since the founding and never
        # theirs, as ground overrun. Measured the instant war was
        # declared between Malay and Marudu: plight .97 and 1.00, both
        # sides certain they were being destroyed, peace worth 2,407
        # and 2,600, and an immediate unconditional settlement. That
        # is why **no settlement in the sector changed hands in ten
        # days** — every war was bought out before a transport sailed.
        lost = sum(1 for i in self.islands
                   if i.side == side and i.capture > 0
                   and i.capture_side == other)
        return min(1.0, theirs/(mine+theirs)+.12*lost)

    def stopping_worth(self, plight):
        """What not fighting is worth at a given plight, signed.

        Positive for the side that would lose and negative for the
        side that would win, because what a winner is asked to give up
        is the ground it was about to take. Zero only in the middle.
        """
        if plight >= self.PEACE_KNEE:
            return (self.PEACE_WORTH*(plight-self.PEACE_KNEE)
                    / (1.0-self.PEACE_KNEE))
        return -self.PLUNDER*(self.PEACE_KNEE-plight)/self.PEACE_KNEE

    def peace_worth(self, side, other):
        """What ending this particular war is worth to this government.

        Entirely a question of how it is going, and it runs **both
        ways**: a country being taken apart will pay almost anything,
        and a country that is winning has to be paid. Zero is only
        correct for a war that is going evenly.
        """
        if not self.at_war(side, other):
            return 0.0
        return self.stopping_worth(self.plight_of(side, other))

    # -- what a pact is worth ---------------------------------------------

    # How many days' trade a pact is priced over. A fortnight: long
    # enough to be worth signing, short enough that nobody mortgages a
    # campaign on income that may be sunk on its first voyage.
    PACT_HORIZON = 14.0
    # Voyages a harbour turns round in a day, from the convoy clock.
    PACT_VOYAGES = .6

    # How many trade partners a country's merchant marine can serve,
    # per unit of `scale`. One and a half, so a one-harbour realm
    # keeps a single pact, the two belligerents two apiece and the
    # Malay Sultanate three.
    #
    # Measured: unlimited, Red signed four pacts in its first day and
    # the sector was on its way to every country trading with every
    # other by the end of the week — which is not a foreign policy but
    # the absence of one. A pact has to cost something, and what it
    # costs is one of the few you can keep.
    PACTS_PER_SCALE = 1.5

    def pacts_of(self, side):
        """The countries this one has opened its lanes to."""
        return tuple(sorted(
            other for other in self.powers
            if other != side and self.stance(side, other) in (TRADE, ALLIANCE)))

    def pacts_wanted(self, side):
        """How many trade partners this country's shipping can serve."""
        power = self.powers.get(side)
        scale = power.scale if power is not None else 1.0
        return max(1, round(scale*self.PACTS_PER_SCALE))

    def pact_worth(self, side, other, split):
        """What a share of the other country's shipping comes to.

        Priced off the partner's harbours, because that is whose
        produce is being opened up. The split is the proposer's share;
        this is being asked for `side`, so a side that is not the
        proposer is worth the remainder.
        """
        trade = sum(PORT_TRADE.get(i.level, 0) for i in self.islands
                    if i.side == other)
        return trade*self.PACT_VOYAGES*self.PACT_HORIZON*max(0.0, min(1.0, split))

    # What a promise not to fight is worth, as a share of what a peace
    # would be worth with the same country. Less than a peace, because
    # there is no war on; more than nothing, because a small country
    # next to a large one buys its survival with these.
    TRUCE_SHARE = .35
    # And what an alliance is worth, over and above the non-aggression
    # inside it: a share of what the ally can put in the field, times
    # how much the signatory believes in agreements at all.
    #
    # Sighted against the strengths `NAVAL_DOCTRINE` and
    # `ARMY_DOCTRINE` actually produce, so that the threshold falls
    # between an ally worth having and one that is not: a Middle power
    # musters about 13 and comes to roughly 450, clearing
    # `WORTH_PROPOSING`; a city-state musters under 4 and comes to
    # 120, which does not. The point of an ally is the second front,
    # so a country that cannot open one is not worth the undertaking.
    #
    # It has moved twice, both times because the forces under it did.
    # At 25 nobody in the sector cleared the bar and the clause was
    # unreachable; at 60 it was sighted on fleets half again the size
    # of the ones the doctrine tables now deal.
    ALLY_WORTH = 85.0

    # What a ton of a strategic material is worth across a table.
    #
    # Derived from what producing one costs instead: a sailing out of a
    # level-3 harbour lands about 29 tons, and the mercantile cargo it
    # displaces pays 92 credits, so a ton of your own is worth something
    # over three credits. Buying is dearer than producing — eight —
    # because the alternative is not producing it faster, it is going
    # and taking the ground it comes out of.
    MATERIAL_PRICE = 8.0
    # Below this many tons in hand a government is short, and pays over
    # the odds in proportion. With an empty stockpile it pays triple.
    #
    # Measured at double, which was not enough to move anything: a
    # buyer with no iron valued eighty tons at 1,280, the seller
    # wanted 854 for it, and loss aversion on the credits took the
    # buyer's net to 297 — under `WORTH_PROPOSING`, so the deal was
    # never put. Scarcity has to bite harder than the haggling does or
    # the clause cannot clear its own threshold.
    SCARCE_AT = 200.0
    SHORT_PREMIUM = 2.0

    def material_worth(self, side, kind, tons):
        """What a shipment of one material is worth to one government."""
        held = self.stock.get(side, {}).get(kind, 0.0)
        short = max(0.0, 1.0-held/self.SCARCE_AT)
        return (tons*self.MATERIAL_PRICE
                * (1.0+self.SHORT_PREMIUM*short))

    def clause_worth(self, side, clause, other):
        """What one clause is worth to one government, in credits.

        Always priced as though `side` were on the receiving end of
        it. `clause_cost` is the same figure with loss aversion on
        top, and `value_to` decides which of the two applies.
        """
        kind = clause.kind
        if kind == 'credits':
            return float(clause.amount)
        if kind == 'cede':
            return self.seat_worth(side, self.entity(int(clause.base)))
        if kind == 'material':
            return self.material_worth(side, clause.item, clause.amount)
        if kind == 'peace':
            return self.peace_worth(side, other)
        if kind == 'non_aggression':
            # Priced against the war we are not having. A country that
            # would lose that war pays for the promise; one that would
            # win it is being asked to give something up.
            span = max(1.0, clause.amount/1440.0)
            # The same signed curve as a peace, because it is the same
            # bargain over a shorter term: the weaker country buys its
            # survival and the stronger one gives up the chance to take
            # what it could have taken. Reading it unsigned let a great
            # power be talked out of a war it had not started yet for
            # nothing at all.
            worth = self.stopping_worth(self.plight_of(side, other))
            return worth*self.TRUCE_SHARE*min(2.0, span/7.0)
        if kind == 'alliance':
            return (self.ALLY_WORTH*self.martial_strength(other)
                    * self.temper(side, 'loyalty'))
        if kind == 'trade_pact':
            # The proposer's share. `value_to` hands the other end of
            # the pact its own remainder rather than calling this.
            return self.pact_worth(side, other, clause.amount)
        return 0.0

    def clause_cost(self, side, clause, other):
        """What parting with a clause costs the government that performs it."""
        return self.clause_worth(side, clause, other)*self.temper(side, 'price')

    def value_to(self, side, deal):
        """What a deal is worth to one of its two governments, net.

        Positive means it is better off signing. The sign convention
        is the whole of it: a clause you perform is a cost, a clause
        the other side performs is a gain, and a mutual clause is a
        gain to both — which is why two countries can both want a
        peace that neither would pay for separately.
        """
        other = deal.partner(side)
        worth = 0.0
        for column, performer in ((deal.give, deal.proposer),
                                  (deal.take, deal.other)):
            for clause in column:
                if clause.kind in MUTUAL:
                    if clause.kind == 'trade_pact' and side != deal.proposer:
                        worth += self.pact_worth(side, other, 1.0-clause.amount)
                    else:
                        worth += self.clause_worth(side, clause, other)
                elif performer == side:
                    worth -= self.clause_cost(side, clause, other)
                else:
                    worth += self.clause_worth(side, clause, other)
        return worth

    # How many credits of extra value a government demands for each
    # point of ill-will it bears the other. Eighteen, so that a pair
    # at -20 want a settlement's worth of sweetener and a pair at
    # `COLD` want more than anybody has: the threshold does the work
    # of a refusal long before the hard floor is reached.
    COLD_PRICE = 18.0
    # And the margin a government wants before it signs at all, even
    # with somebody it has nothing against. A treaty worth four
    # credits is not worth the paper, and without a floor here every
    # staff accepted every pact it was offered on the first morning.
    WORTH_SIGNING = 150.0

    def asking_price(self, side, other):
        """The margin a government wants before it will sign anything."""
        standing = self.regard(side, other)
        return max(0.0, -standing)*self.COLD_PRICE

    def acceptable(self, side, deal):
        """Whether a government signs, and what its foreign office says.

        Returns `(verdict, reason)`. The reason is shown to the player
        as he alters the terms, so it has to say which of the three
        things is wrong: that they will not meet you at all, that the
        terms are short, or that there is nothing in it for them.
        """
        other = deal.partner(side)
        if not self.is_power(side) or not self.is_power(other):
            return False, 'There is no government to treat with.'
        if self.powers[side].extinct or self.powers[other].extinct:
            return False, 'There is no government to treat with.'
        standing = self.regard(side, other)
        if standing <= self.COLD:
            return False, 'They will not sit down with you.'
        worth = self.value_to(side, deal)
        want = max(self.WORTH_SIGNING, self.asking_price(side, other))
        if worth <= 0:
            return False, 'There is nothing in it for them.'
        if worth < want:
            if self.asking_price(side, other) > self.WORTH_SIGNING:
                return False, 'The terms do not make up for bad blood.'
            return False, 'The terms are too slight to be worth signing.'
        return True, 'Agreed.'

    # -- signing -----------------------------------------------------------

    # What signing anything is worth to a standing. Modest: an
    # agreement is evidence that two governments can deal with each
    # other, which is worth something and is not worth a war's weight.
    SIGNING_BONUS = 8.0
    # How long a pact runs before it has to be renewed.
    PACT_TERM = 30*1440.0

    def enact(self, deal):
        """Carry out a deal both governments have agreed to.

        Every clause is performed here or nowhere. Nothing is left as
        an intention to be honoured later by some other routine: a
        treaty that depends on a second system remembering it is a
        treaty that gets broken by a refactor.
        """
        a, b = deal.proposer, deal.other
        for column, performer in ((deal.give, a), (deal.take, b)):
            receiver = b if performer == a else a
            for clause in column:
                self.perform(clause, performer, receiver)
        self.adjust_opinion(a, b, self.SIGNING_BONUS, 'agreement')
        self.chronicle.record(self.time, 'agreement', a=a, b=b,
                              reason=deal.reason,
                              gave=[str(c) for c in deal.give],
                              took=[str(c) for c in deal.take])
        self.note(f'{self.power_name(a)} and {self.power_name(b)} '
                  f'come to terms.')
        if self.mine(a) or self.mine(b):
            self.alert = 'Agreement signed'
        return deal

    def perform(self, clause, performer, receiver):
        """One clause, carried out."""
        kind = clause.kind
        if kind == 'credits':
            paid = min(float(clause.amount), max(0.0, self.money.get(performer, 0.0)))
            self.money[performer] = self.money.get(performer, 0.0)-paid
            self.money[receiver] = self.money.get(receiver, 0.0)+paid
            return paid
        if kind == 'cede':
            place = self.entity(int(clause.base))
            if place is None or place.side != performer:
                return None
            # Handed over, not stormed. `take_settlement` is still the
            # only writer of `island.side`, because a second one would
            # be a second set of bookkeeping to keep in step — but the
            # standing must not fall as though a landing had been made.
            self.take_settlement(place, receiver, None, garrison=place.garrison,
                                 ceded=True)
            return place
        if kind == 'material':
            # **Delivered, not teleported.** The game's standing
            # position is that strategic materials cannot be bought at
            # any price, and this does not overturn it: there is still
            # no market. You negotiate a *shipment* out of ground
            # somebody else holds, it costs you a relationship as well
            # as whatever you paid for it, and it has to cross water a
            # raider can sit on. Bought iron can be sunk.
            tons = float(clause.amount)
            held = self.stock.get(performer, {}).get(clause.item, 0.0)
            tons = min(tons, held)
            if tons <= 0:
                return None
            quay = self.home_port(performer)
            home = self.home_port(receiver)
            if quay is None or home is None:
                return None
            hull = self.sail_convoy(receiver, quay, home, cargo=0,
                                    material=clause.item, amount=tons)
            if hull is None:
                return None
            self.stock[performer][clause.item] = held-tons
            return hull
        if kind == 'peace':
            if self.at_war(performer, receiver):
                self.set_stance(performer, receiver, PEACE, 'Terms agreed.')
            self.set_truce(performer, receiver)
            return True
        if kind == 'non_aggression':
            self.set_truce(performer, receiver, clause.amount or self.TRUCE)
            return True
        if kind == 'alliance':
            self.set_stance(performer, receiver, ALLIANCE, 'An alliance.')
            return True
        if kind == 'trade_pact':
            if self.stance(performer, receiver) not in (ALLIANCE,):
                self.set_stance(performer, receiver, TRADE, 'A trade pact.')
            standing = self.relation(performer, receiver)
            if standing is not None:
                # Whose share it is, by name. A `Relation` stores its
                # pair sorted, so a bare split would be unreadable from
                # either end: 40% to whom?
                standing.pact = {'split': float(clause.amount),
                                 'for': performer,
                                 'until': self.time+self.PACT_TERM}
            return True
        return None

    # -- what a staff proposes --------------------------------------------

    # Minutes between one government's conferences on foreign affairs.
    # Six hours, a quarter of the pace of the fleet's staff: a war plan
    # is redrawn in an afternoon and a treaty is not.
    TREATY_EVERY = 360.0
    # How much better than break-even a staff wants a deal of its own
    # making to be before it bothers proposing it. Without a margin
    # here the sector fills with deals worth four credits.
    WORTH_PROPOSING = 400.0
    # What a government will spend of its treasury in one deal. A staff
    # that empties the exchequer for a harbour has nothing left to
    # garrison it with.
    PURSE_SHARE = .45
    # How long a government waits before putting the same question to
    # the same neighbour again.
    #
    # Measured: without this Red put the identical peace offer to the
    # player eight times in three days — once every conference — and
    # the despatch list became a thing to be cleared rather than read.
    # The conditions a deal is drafted from change over hours, not
    # minutes, so re-asking at the staff's own pace asks nothing new.
    # Three days: a day longer than an offer stands, so that a lapsed
    # despatch is not replaced by an identical one in the same hour.
    ASK_AGAIN = 3*1440.0

    def run_chancellery(self):
        """Every foreign office in the sector, on its own slow clock.

        One pass over the register per power that is due. A staff
        proposes at most one deal a sitting, because a government that
        puts four treaties to its neighbours in the same afternoon is
        not conducting foreign policy.
        """
        if self.time < self._chancellery_at:
            return 0
        span = max(0.0, self.time-self._chancellery_cooled)
        self._chancellery_cooled = self.time
        self._chancellery_at = self.time+self.TREATY_EVERY
        self.cool_opinions(span/1440.0)
        self.lapse_despatches()
        struck = 0
        for side in self.staff_order():
            if not self.automatic(side):
                continue
            deal = self.draft_deal(side)
            if deal is None:
                continue
            self._asked[self.pair(side, deal.other)] = self.time
            if self.offer_deal(deal):
                struck += 1
        return struck

    def may_ask(self, side, other):
        """Whether this government may put something to that one today."""
        last = self._asked.get(self.pair(side, other))
        return last is None or self.time-last >= self.ASK_AGAIN

    def draft_deal(self, side):
        """What this government would most like to settle today.

        Four motives in order of urgency — get out of the war, find
        somebody to fight it with, buy off the next one, open the
        lanes — and the first of them that produces a deal with a
        government this one may still approach. The approach test
        belongs here rather than after the drafting, or a country at
        war would re-draft the same refused peace every sitting and
        never get as far as the trade pact it could have had.
        """
        for motive in (self.draft_peace, self.draft_alliance,
                       self.draft_security, self.draft_purchase,
                       self.draft_pact):
            deal = motive(side)
            if deal is not None and self.may_ask(side, deal.other):
                return deal
        return None

    def draft_alliance(self, side):
        """Make common cause with somebody fighting the same enemy.

        The one agreement that is worth more the worse the war is
        going, and the only reason a small country is ever worth
        allying with: what is being bought is not the fleet but the
        second front.
        """
        enemies = set(self.enemy_order(side))
        if not enemies:
            return None
        best = None
        for other, power in self.powers.items():
            if (other == side or power.extinct
                    or self.stance(side, other) not in (PEACE, TRADE)
                    or self.regard(side, other) < 0
                    or not enemies & set(self.enemy_order(other))):
                continue
            if best is None or (self.martial_strength(other)
                                > self.martial_strength(best)):
                best = other
        if best is None:
            return None
        deal = Deal(proposer=side, other=best, opened=self.time,
                    reason='Common cause against a common enemy.',
                    give=[Clause('alliance')])
        if self.value_to(side, deal) < self.WORTH_PROPOSING:
            return None
        return deal

    def draft_peace(self, side):
        """Offer to buy out of the war that is going worst.

        Money first, because a government that can buy its way out of
        a war should. Ground only when the exchequer will not stretch
        — and then the least of what it holds, never the seat of
        government, and only while the peace is worth more than the
        place.

        Measured: without the cession, no war in the sector ever
        ended at a table. A country losing badly is also a country
        that is broke, so the only offer it could make was one it
        could not afford, and the only peace left in the game was the
        one that follows a capital falling.
        """
        worst = max((other for other in self.enemy_order(side)),
                    key=lambda o: self.peace_worth(side, o), default=None)
        if worst is None:
            return None
        gain = self.peace_worth(side, worst)
        if gain < self.WORTH_PROPOSING:
            return None
        purse = max(0.0, self.money.get(side, 0.0))*self.PURSE_SHARE
        deal = Deal(proposer=side, other=worst, opened=self.time,
                    reason='An end to the war.',
                    give=[Clause('peace')])
        # Enough to clear what they want, if we can find it.
        short = -self.value_to(worst, deal)+self.asking_price(worst, side)
        if short <= 0:
            return deal
        if short <= purse:
            deal.give.append(Clause('credits', round(short+1)))
            return deal
        # Ground, then, and as much of it as it takes — the cheapest
        # first, never the seat of government, and never the last
        # place besides it. A country does not negotiate itself out of
        # existence; what stops it short of that is the running bill
        # against what peace is worth, not an arbitrary share.
        #
        # Measured with the cap at half of what was left: a beaten
        # Blue offered two towns, which took the Malay Sultanate from
        # -2,200 to +259 against an asking price of 630, and the third
        # town that would have closed it was never reached.
        #
        # **Ground you cannot hold is worth less than ground you can.**
        # A government suing for peace is not weighing a town against
        # its treasury; it is weighing it against losing the town
        # *and* the war, so what it gives up is discounted by how
        # badly the war is going. Without that the window for a
        # negotiated peace is empty by construction: a loser only
        # values peace highly when it is losing badly, and it is
        # losing badly exactly when the winner's `PLUNDER` is at its
        # highest — and loss aversion puts the loser's price for a
        # town 15% above what the winner will credit it. The two
        # thresholds crossed nowhere, and no war could end at a table
        # however much either side wanted it to.
        doomed = 1.0-self.DOOMED*self.plight_of(side, worst)
        spare = sorted((i for i in self.islands
                        if i.side == side and not i.capital),
                       key=lambda i: self.seat_worth(side, i))
        bill = 0.0
        for place in spare[:max(1, len(spare)-1)]:
            offer = Clause('cede', base=place.id)
            bill += self.clause_cost(side, offer, worst)*doomed
            if bill >= gain:
                return None
            deal.give.append(offer)
            if self.value_to(worst, deal) >= max(self.WORTH_SIGNING,
                                                 self.asking_price(worst, side)):
                return deal
        return None

    def draft_security(self, side):
        """Buy a promise from the neighbour most likely to come calling.

        Only a country that would lose the war bothers: the test is
        the same `plight` a peace is priced on, which is why a great
        power never proposes one of these and a city-state proposes
        little else.
        """
        if self.at_war_at_all(side):
            return None
        mine = self.martial_strength(side)
        danger = None
        for other, _share in self.neighbours_of(side):
            if (other == side or self.powers[other].extinct
                    or self.truce(side, other)
                    or self.stance(side, other) != PEACE
                    or self.regard(side, other) <= self.COLD):
                continue
            theirs = self.martial_strength(other)
            if theirs <= mine*1.4:
                continue
            if danger is None or theirs > self.martial_strength(danger):
                danger = other
        if danger is None:
            return None
        deal = Deal(proposer=side, other=danger, opened=self.time,
                    reason='An understanding between neighbours.',
                    give=[Clause('non_aggression', self.TRUCE)])
        if self.value_to(side, deal) < self.WORTH_PROPOSING:
            return None
        purse = max(0.0, self.money.get(side, 0.0))*self.PURSE_SHARE
        short = -self.value_to(danger, deal)+self.asking_price(danger, side)
        if short > 0:
            if short > purse:
                return None
            deal.give.append(Clause('credits', round(short+1)))
        return deal

    # One hull's worth of cargo, so the clause is a voyage rather than
    # an abstraction — and small enough that a middle power's purse
    # can reach it, which an unaffordable clause would not be.
    SHIPMENT = 80.0

    def draft_purchase(self, side):
        """Buy a cargo of what we are short of from somebody who has it.

        The motive that makes the `material` clause reachable. Without
        it the clause would be a thing only the negotiating table could
        produce, which is the same as a thing that never happens.
        """
        mine = self.stock.get(side, {})
        if not mine:
            return None
        want = min(mine, key=lambda k: mine.get(k, 0.0))
        if mine.get(want, 0.0) >= self.SCARCE_AT:
            return None
        best = None
        for other, power in self.powers.items():
            if (other == side or power.extinct or self.at_war(side, other)
                    or self.regard(side, other) <= self.COLD):
                continue
            theirs = self.stock.get(other, {}).get(want, 0.0)
            # Nobody sells down into his own shortage, and nobody sells
            # what he has no more of than you do. Measured against a
            # flat `SCARCE_AT+SHIPMENT`: the scarcest material in the
            # sector is copper, every realm opens with 55 tons of it
            # and nobody ever reaches 280, so the seller's test was
            # never met and the clause could not happen at all.
            if theirs-self.SHIPMENT < max(self.SHIPMENT, mine.get(want, 0.0)):
                continue
            if best is None or theirs > self.stock[best].get(want, 0.0):
                best = other
        if best is None:
            return None
        deal = Deal(proposer=side, other=best, opened=self.time,
                    reason=f'A cargo of {want.lower()}.',
                    take=[Clause('material', self.SHIPMENT, item=want)])
        purse = max(0.0, self.money.get(side, 0.0))*self.PURSE_SHARE
        short = -self.value_to(best, deal)+max(self.WORTH_SIGNING,
                                               self.asking_price(best, side))
        if short > purse:
            return None
        if short > 0:
            deal.give.append(Clause('credits', round(short+1)))
        if self.value_to(side, deal) < self.WORTH_PROPOSING:
            return None
        return deal

    def draft_pact(self, side):
        """Open the shipping lanes with whoever is on the best terms.

        The bar is the absence of a quarrel rather than any warmth.
        Measured: with it set at `WARM`, not one pact was signed in
        three days of a thirteen-power sector, because nothing in the
        game generates goodwill — opinion starts at zero and the only
        things that move it upward are making peace and signing
        something, neither of which can happen first. Trade follows
        the absence of a grievance, which is also the truer rule: two
        governments with nothing against each other open the lanes
        without having to be fond of one another.
        """
        if len(self.pacts_of(side)) >= self.pacts_wanted(side):
            return None
        # Ranked by what the lane is worth and only then by the
        # standing. Measured: ranking on the standing alone had every
        # power in the sector propose to the same country on the first
        # morning, because opinion opens at zero for everybody and the
        # tie was broken by the order of the register — which puts the
        # player first. Eleven identical offers reached his desk before
        # breakfast.
        best, mark = None, None
        for other, power in self.powers.items():
            if (other == side or power.extinct or self.at_war(side, other)
                    or self.regard(side, other) < 0
                    or self.stance(side, other) in (TRADE, ALLIANCE)
                    or len(self.pacts_of(other)) >= self.pacts_wanted(other)):
                continue
            here = (round(self.pact_worth(side, other, .5)),
                    round(self.regard(side, other)), other)
            if mark is None or here > mark:
                best, mark = other, here
        if best is None:
            return None
        # Half each, because a pact proposed on any other terms is a
        # demand. The negotiating table is where it gets altered.
        deal = Deal(proposer=side, other=best, opened=self.time,
                    reason='A trade pact.',
                    give=[Clause('trade_pact', .5)])
        if self.value_to(side, deal) < self.WORTH_PROPOSING:
            return None
        return deal

    def offer_deal(self, deal):
        """Put a deal to the other government and settle it if it signs.

        A deal addressed to the player is not settled: it goes to his
        desk as a despatch and waits there. That is the whole of the
        difference between being a power in the sector and being the
        staff that runs one.
        """
        other = deal.other
        if self.mine(other):
            # Nothing is struck: it waits for an answer, and the
            # return value says what was settled this sitting.
            self.send_despatch(deal)
            return False
        verdict, _reason = self.acceptable(other, deal)
        if not verdict:
            return False
        self.enact(deal)
        return True

    # -- the player's desk -------------------------------------------------

    # How long an offer stands before it is withdrawn. Two days: long
    # enough that the player can finish what he is doing and come back
    # to it, short enough that a war is not fought around an offer he
    # never answered.
    DESPATCH_STANDS = 2*1440.0
    # How many offers may stand on it at once.
    #
    # Measured: without a limit, seven countries put a trade pact to
    # the player on the first morning and went on re-proposing it for
    # the rest of the campaign, because a pact the player never
    # answers never gets signed and never stops being worth proposing.
    # Three, so the desk is a short list he reads rather than a queue
    # he clears. A government that finds the desk full waits its turn.
    DESK_LIMIT = 3

    def send_despatch(self, deal):
        """Put an offer on the player's desk."""
        if len(self.despatches) >= self.DESK_LIMIT:
            return None
        self._despatch_serial += 1
        deal.despatch = self._despatch_serial
        self.despatches.append(deal)
        self.note(f'{self.power_name(deal.proposer)} proposes terms.')
        self.alert = 'Despatch'
        self.chronicle.record(self.time, 'despatch', a=deal.proposer,
                              b=deal.other, reason=deal.reason,
                              gave=[str(c) for c in deal.give],
                              took=[str(c) for c in deal.take])
        return deal

    def find_despatch(self, serial):
        return next((d for d in self.despatches if d.despatch == serial), None)

    def answer_despatch(self, serial, accept):
        """The player's reply. Signing is the same `enact` as anybody's."""
        deal = self.find_despatch(serial)
        if deal is None:
            return None
        self.despatches.remove(deal)
        if not accept:
            self.chronicle.record(self.time, 'despatch_refused',
                                  a=deal.proposer, b=deal.other)
            return False
        self.enact(deal)
        return True

    def lapse_despatches(self):
        """Withdraw the offers nobody answered."""
        standing = [d for d in self.despatches
                    if self.time-d.opened < self.DESPATCH_STANDS
                    and not self.powers[d.proposer].extinct]
        for gone in [d for d in self.despatches if d not in standing]:
            # And the clock on asking again starts from the lapse, not
            # from the asking, so a government whose offer went
            # unanswered waits the full term before putting it again
            # rather than re-proposing in the same hour it expired.
            self._asked[self.pair(gone.proposer, gone.other)] = self.time
            self.chronicle.record(self.time, 'despatch_lapsed',
                                  a=gone.proposer, b=gone.other)
        self.despatches = standing
        return self.despatches

    # -- persistence -------------------------------------------------------

    def init_chancellery(self):
        self.despatches = []
        self._despatch_serial = 0
        self._chancellery_at = self.TREATY_EVERY
        self._chancellery_cooled = 0.0
        # When each pair was last asked anything, so that a staff does
        # not put the same question every conference.
        self._asked = {}

    def chancellery_data(self):
        return {'despatches': [asdict(d) for d in self.despatches],
                'despatch_serial': self._despatch_serial,
                'chancellery_at': self._chancellery_at,
                'chancellery_cooled': self._chancellery_cooled,
                'asked': [[a, b, when]
                          for (a, b), when in self._asked.items()]}

    def load_chancellery(self, data):
        self.init_chancellery()
        data = data or {}
        self._despatch_serial = data.get('despatch_serial', 0)
        self._chancellery_at = data.get('chancellery_at', self.TREATY_EVERY)
        self._chancellery_cooled = data.get('chancellery_cooled', 0.0)
        self._asked = {self.pair(a, b): when
                       for a, b, when in data.get('asked') or []}
        for row in data.get('despatches') or []:
            self.despatches.append(Deal(
                proposer=row.get('proposer', ''), other=row.get('other', ''),
                give=[Clause(**c) for c in row.get('give') or []],
                take=[Clause(**c) for c in row.get('take') or []],
                opened=row.get('opened', 0.0), reason=row.get('reason', ''),
                despatch=row.get('despatch', 0)))
        self.enrol_tempers()
        return self.despatches
