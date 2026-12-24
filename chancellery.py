"""The foreign office: what a country will agree to, and what it costs."""
from dataclasses import dataclass, field, asdict

from diplomacy import PEACE, TRADE, ALLIANCE
from operations import PORT_TRADE

MUTUAL = ('peace', 'non_aggression', 'alliance', 'trade_pact')
CLAUSES = ('credits', 'cede', 'material')+MUTUAL


@dataclass
class Clause:
    """One term of a deal."""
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
    """Two columns of clauses and the two governments behind them."""
    proposer: str
    other: str
    give: list = field(default_factory=list)
    take: list = field(default_factory=list)
    opened: float = 0.0
    reason: str = ''
    despatch: int = 0

    def partner(self, side):
        return self.other if side == self.proposer else self.proposer

    def clauses(self):
        return list(self.give)+list(self.take)


# -- what things are worth ------------------------------------------------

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
        """Fill in every power's bargaining character."""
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

    SEAT_BASE = 900.0
    SEAT_PER_LEVEL = 320.0
    HOME_GROUND_WORTH = 1.8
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
        return worth*(.6+.8*self.temper(side, 'greed'))

    # -- what a war is worth getting out of -------------------------------

    HULL_WEIGHT = 1.0
    DIVISION_WEIGHT = .6

    def martial_strength(self, side):
        """One number for what a country can presently bring to bear."""
        hulls = sum(self.HULL_WEIGHT for s in self.ships
                    if s.side == side and s.alive)
        men = sum(self.DIVISION_WEIGHT for u in self.infantry
                  if u.side == side and u.alive)
        return hulls+men

    PEACE_WORTH = 2600.0
    PEACE_KNEE = .55
    PLUNDER = 2200.0
    DOOMED = .7

    def plight_of(self, side, other):
        """How badly this would go for us, 0 to 1."""
        mine = self.martial_strength(side)
        theirs = self.martial_strength(other)
        if mine+theirs <= 0:
            return .5
        lost = sum(1 for i in self.islands
                   if i.side == side and i.capture > 0
                   and i.capture_side == other)
        return min(1.0, theirs/(mine+theirs)+.12*lost)

    def stopping_worth(self, plight):
        """What not fighting is worth at a given plight, signed."""
        if plight >= self.PEACE_KNEE:
            return (self.PEACE_WORTH*(plight-self.PEACE_KNEE)
                    / (1.0-self.PEACE_KNEE))
        return -self.PLUNDER*(self.PEACE_KNEE-plight)/self.PEACE_KNEE

    def peace_worth(self, side, other):
        """What ending this particular war is worth to this government."""
        if not self.at_war(side, other):
            return 0.0
        return self.stopping_worth(self.plight_of(side, other))

    # -- what a pact is worth ---------------------------------------------

    PACT_HORIZON = 14.0
    # Voyages a harbour turns round in a day, from the convoy clock.
    PACT_VOYAGES = .6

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
        """What a share of the other country's shipping comes to."""
        trade = sum(PORT_TRADE.get(i.level, 0) for i in self.islands
                    if i.side == other)
        return trade*self.PACT_VOYAGES*self.PACT_HORIZON*max(0.0, min(1.0, split))

    TRUCE_SHARE = .35
    ALLY_WORTH = 85.0

    MATERIAL_PRICE = 8.0
    SCARCE_AT = 200.0
    SHORT_PREMIUM = 2.0

    def material_worth(self, side, kind, tons):
        """What a shipment of one material is worth to one government."""
        held = self.stock.get(side, {}).get(kind, 0.0)
        short = max(0.0, 1.0-held/self.SCARCE_AT)
        return (tons*self.MATERIAL_PRICE
                * (1.0+self.SHORT_PREMIUM*short))

    def clause_worth(self, side, clause, other):
        """What one clause is worth to one government, in credits."""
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
            span = max(1.0, clause.amount/1440.0)
            worth = self.stopping_worth(self.plight_of(side, other))
            return worth*self.TRUCE_SHARE*min(2.0, span/7.0)
        if kind == 'alliance':
            return (self.ALLY_WORTH*self.martial_strength(other)
                    * self.temper(side, 'loyalty'))
        if kind == 'trade_pact':
            return self.pact_worth(side, other, clause.amount)
        return 0.0

    def clause_cost(self, side, clause, other):
        """What parting with a clause costs the government that performs it."""
        return self.clause_worth(side, clause, other)*self.temper(side, 'price')

    def value_to(self, side, deal):
        """What a deal is worth to one of its two governments, net."""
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

    COLD_PRICE = 18.0
    WORTH_SIGNING = 150.0

    def asking_price(self, side, other):
        """The margin a government wants before it will sign anything."""
        standing = self.regard(side, other)
        return max(0.0, -standing)*self.COLD_PRICE

    def acceptable(self, side, deal):
        """Whether a government signs, and what its foreign office says."""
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

    SIGNING_BONUS = 8.0
    # How long a pact runs before it has to be renewed.
    PACT_TERM = 30*1440.0

    def enact(self, deal):
        """Carry out a deal both governments have agreed to."""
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
            self.take_settlement(place, receiver, None, garrison=place.garrison,
                                 ceded=True)
            return place
        if kind == 'material':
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
                standing.pact = {'split': float(clause.amount),
                                 'for': performer,
                                 'until': self.time+self.PACT_TERM}
            return True
        return None

    # -- what a staff proposes --------------------------------------------

    TREATY_EVERY = 360.0
    WORTH_PROPOSING = 400.0
    PURSE_SHARE = .45
    ASK_AGAIN = 3*1440.0

    def run_chancellery(self):
        """Every foreign office in the sector, on its own slow clock."""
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
        """What this government would most like to settle today."""
        for motive in (self.draft_peace, self.draft_alliance,
                       self.draft_security, self.draft_purchase,
                       self.draft_pact):
            deal = motive(side)
            if deal is not None and self.may_ask(side, deal.other):
                return deal
        return None

    def draft_alliance(self, side):
        """Make common cause with somebody fighting the same enemy."""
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
        """Offer to buy out of the war that is going worst."""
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
        """Buy a promise from the neighbour most likely to come calling."""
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

    SHIPMENT = 80.0

    def draft_purchase(self, side):
        """Buy a cargo of what we are short of from somebody who has it."""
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
        """Open the shipping lanes with whoever is on the best terms."""
        if len(self.pacts_of(side)) >= self.pacts_wanted(side):
            return None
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
        deal = Deal(proposer=side, other=best, opened=self.time,
                    reason='A trade pact.',
                    give=[Clause('trade_pact', .5)])
        if self.value_to(side, deal) < self.WORTH_PROPOSING:
            return None
        return deal

    def offer_deal(self, deal):
        """Put a deal to the other government and settle it if it signs."""
        other = deal.other
        if self.mine(other):
            self.send_despatch(deal)
            return False
        verdict, _reason = self.acceptable(other, deal)
        if not verdict:
            return False
        self.enact(deal)
        return True

    # -- the player's desk -------------------------------------------------

    DESPATCH_STANDS = 2*1440.0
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
