"""The officer corps: who commands each ship, and how careers run."""
from dataclasses import dataclass, field
from officer_names import NATION_TRADITION, given_names, surname_count, surname_tiers, tradition_key

RANKS = ['Lieutenant Commander', 'Commander', 'Captain',
         'Commodore', 'Rear Admiral', 'Vice Admiral', 'Admiral']
FLAG_RANKS = RANKS[3:]
ABBREVIATION = {'Lieutenant Commander': 'Lt Cdr', 'Commander': 'Cdr', 'Captain': 'Capt',
                'Commodore': 'Cdre', 'Rear Admiral': 'R Adm',
                'Vice Admiral': 'V Adm', 'Admiral': 'Adm'}

COMMAND_RANK = {'BB': 'Captain', 'CA': 'Captain', 'CL': 'Commander',
                'DD': 'Lieutenant Commander', 'AP': 'Commander', 'AK': 'Lieutenant Commander'}

COMMAND_WEIGHT = {'BB': 1.25, 'CA': 1.15, 'CL': 1.0, 'DD': 1.0, 'AP': .8, 'AK': .7}


def rank_index(rank):
    return RANKS.index(rank) if rank in RANKS else 0


def short(officer):
    """'Capt Hasanuddin' — the form used in lists and on the chart."""
    return f'{ABBREVIATION.get(officer.rank, officer.rank)} {officer.surname}'


@dataclass
class Officer:
    id: int
    given: str
    surname: str
    rank: str
    side: str
    male: bool = True
    ship: int | None = None          # the ship he is aboard, if any
    formation: int | None = None     # the task force he commands, if a flag officer
    status: str = 'Active'           # Active | Killed | Rescued | Relieved | Retired
    joined: float = 0.0              # when he entered the list
    seniority: float = 0.0           # sea time in command, weighted by the rate
    commands: list = field(default_factory=list)   # [{ship, name, from, to}]
    battles: list = field(default_factory=list)    # battle names fought in
    kills: int = 0                   # ships sunk by vessels under his command
    damage: float = 0.0
    commendations: list = field(default_factory=list)  # [{time, note, rank}]
    history: list = field(default_factory=list)    # [{time, text}] promotions, wounds, fate
    note: str = ''                   # how his fate is recorded
    traits: list = field(default_factory=list)
    styles: list = field(default_factory=list)

    @property
    def name(self):
        return f'{self.given} {self.surname}'

    @property
    def full(self):
        return f'{self.rank} {self.given} {self.surname}'

    @property
    def listing(self):
        return f'{ABBREVIATION.get(self.rank, self.rank)} {self.given} {self.surname}'

    @property
    def he(self):
        return 'he' if self.male else 'she'

    @property
    def He(self):
        return 'He' if self.male else 'She'

    @property
    def him(self):
        return 'him' if self.male else 'her'

    @property
    def his(self):
        return 'his' if self.male else 'her'

    @property
    def His(self):
        return 'His' if self.male else 'Her'

    @property
    def flag(self):
        return self.rank in FLAG_RANKS

    @property
    def available(self):
        return self.status in ('Active', 'Rescued')


class OfficerCorps:
    """Mixin on World: raising, appointing and promoting the officer list."""

    def init_officers(self):
        self.officers = []
        self._roster = 0
        self._trait_cache = {}
        self.name_pool = {}
        self.promotion_at = 4320.0     # the first list is reviewed after three days

    def fresh_name_pool(self, key):
        """The tradition's surnames in the order they will be handed out."""
        core, tail = surname_tiers(key)
        taken = {o.surname for o in self.officers}
        core = [n for n in core if n not in taken]
        tail = [n for n in tail if n not in taken]
        self.rng.shuffle(core)
        self.rng.shuffle(tail)
        return core+tail

    def names_left(self, side):
        return len(self.name_pool.get(tradition_key(self.nations[side]), ()))

    def officer(self, oid):
        return next((o for o in self.officers if o.id == oid), None)

    def ship_officer(self, ship_id):
        """The captain of a ship — the man whose command she is, not a passenger."""
        return next((o for o in self.officers
                     if o.ship == ship_id and o.available and not o.flag), None)

    def formation_admiral(self, formation_id):
        return next((o for o in self.officers
                     if o.formation == formation_id and o.available), None)

    def officers_aboard(self, ship_id):
        return [o for o in self.officers if o.ship == ship_id and o.available]

    # -- what the officers are worth to the ships ------------------------

    def roster_changed(self):
        """Every appointment, relief, promotion and death comes through here."""
        self._roster = getattr(self, '_roster', 0)+1
        self._trait_cache = {}
        self._style_cache = {}

    def ship_traits(self, ship):
        """The multipliers in force aboard this ship, by statistic."""
        import traits as trait_book
        if getattr(self, '_trait_cache', None) is None:
            self.roster_changed()
        got = self._trait_cache.get(ship.id)
        if got is None:
            names = set()
            for officer in self.officers:
                if officer.side != ship.side or not officer.available:
                    continue
                if officer.ship == ship.id:
                    names.update(officer.traits)
                elif officer.formation is not None and officer.flag:
                    force = next((f for f in self.formations
                                  if f.id == officer.formation), None)
                    if force is not None and ship.id in force.members:
                        names.update(officer.traits)
            got = trait_book.resolve(names, ship.kind)
            self._trait_cache[ship.id] = got
        return got


    def command_style(self, formation):
        """The knobs the officer commanding this force runs it by."""
        import styles as style_book
        admiral = self.formation_admiral(formation.id) if formation else None
        if admiral is None or not admiral.styles:
            return style_book.NEUTRAL
        return style_book.profile(admiral.styles)

    def ship_style(self, ship):
        """The style governing a ship: her force's, or her captain's own."""
        import styles as style_book
        if getattr(self, '_style_cache', None) is None:
            self._style_cache = {}
        got = self._style_cache.get(ship.id)
        if got is not None:
            return got
        got = style_book.NEUTRAL
        force = self.formation_for(ship.id)
        if force is not None:
            admiral = self.formation_admiral(force.id)
            if admiral is not None and admiral.styles:
                got = style_book.profile(admiral.styles)
        if got is style_book.NEUTRAL:
            captain = next((o for o in self.officers_aboard(ship.id)), None)
            if captain is not None and captain.styles:
                got = style_book.profile(captain.styles)
        self._style_cache[ship.id] = got
        return got

    def raise_officer(self, side, rank='Lieutenant Commander'):
        """Take the next name off the nation's list. It is never issued again."""
        key = tradition_key(self.nations[side])
        pool = self.name_pool.get(key)
        if pool is None:
            pool = self.name_pool[key] = self.fresh_name_pool(key)
        if not pool:
            core, tail = surname_tiers(key)
            generation = 2
            while any(o.surname.endswith(f' {generation}') for o in self.officers):
                generation += 1
            refill = [f'{name} {generation}' for name in list(core)+list(tail)]
            self.rng.shuffle(refill)
            pool.extend(refill)
        worn = {o.surname for o in self.officers}
        surname = pool.pop(0)
        while surname in worn and pool:
            surname = pool.pop(0)
        male_pool, female_pool = given_names(key)
        male = self.rng.random() < .90
        given = self.rng.choice(male_pool if male else female_pool)
        o = Officer(self.ident(), given, surname, rank, side, male=male, joined=self.time)
        # Officers do not all arrive equally promising; some are already due.
        o.seniority = round(self.rng.uniform(0, 160), 1)
        self.qualify(o)
        self.officers.append(o)
        self.roster_changed()
        return o

    TRAIT_SPREAD = ((0, 26), (1, 40), (2, 25), (3, 9))
    STYLE_SPREAD = ((0, 24), (1, 44), (2, 32))

    def qualify(self, officer):
        """Decide what this officer is good at and how he goes about it."""
        import traits as trait_book
        import styles as style_book
        common = {}
        for other in self.officers:
            if other.side != officer.side:
                continue
            for name in other.traits:
                common[name] = common.get(name, 0)+1
        wanted = self.rng.choices([n for n, _ in self.TRAIT_SPREAD],
                                  weights=[w for _, w in self.TRAIT_SPREAD])[0]
        pool = [t.name for t in trait_book.TRAITS]
        for _ in range(wanted):
            spare = [n for n in pool if n not in officer.traits]
            if not spare:
                break
            weights = [1.0/(1+common.get(n, 0)*.8) for n in spare]
            pick = self.rng.choices(spare, weights=weights)[0]
            officer.traits.append(pick)
            common[pick] = common.get(pick, 0)+1
        wanted = self.rng.choices([n for n, _ in self.STYLE_SPREAD],
                                  weights=[w for _, w in self.STYLE_SPREAD])[0]
        names = list(style_book.STYLES)
        for _ in range(wanted):
            spare = [n for n in names if n not in officer.styles
                     and style_book.compatible(n, officer.styles)]
            if not spare:
                break
            officer.styles.append(self.rng.choice(spare))
        return officer

    def appoint(self, officer, ship, note='appointed'):
        """Put an officer in command of a ship, closing out his last billet."""
        self.relieve(officer, silent=True)
        officer.ship = ship.id if ship else None
        self.roster_changed()
        if ship is not None:
            officer.commands.append({'ship': ship.id, 'name': ship.name,
                                     'kind': ship.kind, 'from': self.time, 'to': None})
            officer.history.append({'time': self.time,
                                    'text': f'{note.capitalize()} to {ship.name} ({ship.spec[0]}).'})
        return officer

    def relieve(self, officer, silent=False):
        """Close the officer's current command without ending his career."""
        for entry in officer.commands:
            if entry['to'] is None:
                entry['to'] = self.time
        officer.ship = None
        self.roster_changed()
        if not silent:
            officer.history.append({'time': self.time, 'text': 'Relieved of command.'})

    def staff_ship(self, ship):
        """Give a newly commissioned ship a commanding officer of the right rate."""
        wanted = COMMAND_RANK.get(ship.kind, 'Commander')
        spare = [o for o in self.officers
                 if o.side == ship.side and o.available and not o.flag
                 and o.ship is None and o.formation is None]
        exact = [o for o in spare if o.rank == wanted]
        pick = max(exact or [o for o in spare if rank_index(o.rank) >= rank_index(wanted)-1],
                   key=lambda o: o.seniority, default=None)
        if pick is None:
            pick = self.raise_officer(ship.side, wanted)
        elif rank_index(pick.rank) < rank_index(wanted):
            self.promote(pick, reason=f'to take {ship.name}')
        return self.appoint(pick, ship, 'posted')

    def promote(self, officer, reason='', steps=1):
        index = min(len(RANKS)-1, rank_index(officer.rank)+steps)
        if index == rank_index(officer.rank):
            return False, f'{officer.listing} already holds the highest rank.'
        officer.rank = RANKS[index]
        officer.seniority = 0.0
        tail = f' {reason}' if reason else ''
        officer.history.append({'time': self.time, 'text': f'Promoted {officer.rank}{tail}.'})
        if self.mine(officer.side):
            self.note(f'{officer.listing} promoted to {officer.rank}.')
        # A newly made flag officer gives up his ship for a seagoing command.
        if officer.flag and officer.ship is not None and officer.formation is None:
            self.relieve(officer, silent=True)
        return True, f'{officer.listing} promoted to {officer.rank}.'

    def demote(self, officer, reason=''):
        index = max(0, rank_index(officer.rank)-1)
        if index == rank_index(officer.rank):
            return False, f'{officer.listing} cannot be reduced further.'
        officer.rank = RANKS[index]
        officer.seniority = 0.0
        tail = f' {reason}' if reason else ''
        officer.history.append({'time': self.time, 'text': f'Reduced to {officer.rank}{tail}.'})
        if not officer.flag and officer.formation is not None:
            officer.formation = None
        return True, f'{officer.listing} reduced to {officer.rank}.'

    def dismiss_officer(self, officer):
        """Put a man ashore for good. His record stays in the lists."""
        self.relieve(officer, silent=True)
        officer.formation = None
        officer.status = 'Retired'
        self.roster_changed()
        officer.note = 'Removed from the active list.'
        officer.history.append({'time': self.time, 'text': 'Removed from the active list.'})
        return True, f'{officer.listing} removed from the active list.'

    # -- flag officers and flagships ---------------------------------------

    def set_flagship(self, f, ship_id):
        """Nominate the ship the force's flag flies in; the admiral moves to her."""
        if ship_id not in f.members:
            return False, 'That ship is not in this task force.'
        ship = self.entity(ship_id)
        if ship is None or not ship.alive:
            return False, 'That ship is no longer afloat.'
        f.flagship = ship_id
        admiral = self.formation_admiral(f.id)
        if admiral:
            admiral.ship = ship_id
            for entry in admiral.commands:
                if entry['to'] is None and entry.get('force') == f.id:
                    entry['ship'] = ship_id
            admiral.history.append({'time': self.time,
                                    'text': f'Shifted {admiral.his} flag to {ship.name}.'})
        return True, f'{ship.name} is now the flagship of {f.name}.'

    def flagship_of(self, f):
        """The nominated flagship if she still swims, otherwise the heaviest ship."""
        from simulation import Ship
        members = [u for u in self.members(f) if isinstance(u, Ship)]
        if not members:
            return None
        chosen = next((u for u in members if u.id == getattr(f, 'flagship', None)), None)
        if chosen is None:
            chosen = max(members, key=lambda s: (self.WEIGHT.get(s.kind, 1), s.max_hp, -s.id))
            f.flagship = chosen.id
        return chosen

    def assign_admiral(self, f, officer):
        """Give a flag officer a task force. He lives aboard its flagship."""
        if not officer.flag:
            return False, f'{officer.listing} is not of flag rank.'
        if officer.side != f.side:
            return False, 'That officer serves the other side.'
        if officer.formation == f.id:
            return False, f'{officer.listing} already commands {f.name}.'
        for other in self.officers:
            if other.formation == f.id and other is not officer:
                other.formation = None
                other.ship = None
                for entry in other.commands:
                    if entry['to'] is None:
                        entry['to'] = self.time
                other.history.append({'time': self.time,
                                      'text': f'Hauled down {other.his} flag in {f.name}.'})
        self.relieve(officer, silent=True)
        officer.formation = f.id
        flag = self.flagship_of(f)
        officer.ship = flag.id if flag else None
        self.roster_changed()
        officer.commands.append({'ship': officer.ship, 'name': f.name,
                                 'kind': 'Flag', 'force': f.id,
                                 'from': self.time, 'to': None})
        where = f' in {flag.name}' if flag else ''
        officer.history.append({'time': self.time,
                                'text': f'Hoisted {officer.his} flag{where}, commanding {f.name}.'})
        if self.mine(f.side):
            self.note(f'{officer.listing} takes command of {f.name}{where}.')
        return True, f'{officer.listing} now commands {f.name}{where}.'

    def haul_down(self, f):
        admiral = self.formation_admiral(f.id)
        if not admiral:
            return False, 'No flag officer is attached to this force.'
        admiral.formation = None
        admiral.ship = None
        self.roster_changed()
        for entry in admiral.commands:
            if entry['to'] is None:
                entry['to'] = self.time
        admiral.history.append({'time': self.time,
                                'text': f'Hauled down {admiral.his} flag in {f.name}.'})
        return True, f'{admiral.listing} relieved of {f.name}.'

    # -- casualties ---------------------------------------------------------

    def officer_casualty(self, ship, amount, weapon):
        """A hit may kill the men on the bridge."""
        aboard = self.officers_aboard(ship.id)
        if not aboard:
            return
        severity = amount/max(30.0, ship.max_hp)
        chance = severity*(.085 if weapon == 'torpedo' else .055)
        for o in list(aboard):
            if self.rng.random() >= chance:
                continue
            if self.rng.random() < .34:
                o.status = 'Rescued'
                o.note = f'Wounded aboard {ship.name}.'
                o.history.append({'time': self.time,
                                  'text': f'Wounded by {weapon} aboard {ship.name}; landed for treatment.'})
                self.relieve(o, silent=True)
                o.formation = None
                o.status = 'Active'       # he returns to the list, ashore, fit for another billet
                if self.mine(o.side):
                    self.note(f'{o.listing} wounded aboard {ship.name} and put ashore.')
            else:
                self.kill_officer(o, f'killed by {weapon} aboard {ship.name}')

    def kill_officer(self, o, cause):
        o.status = 'Killed'
        o.note = cause.capitalize()
        o.ship = None
        o.formation = None
        self.roster_changed()
        for entry in o.commands:
            if entry['to'] is None:
                entry['to'] = self.time
        o.history.append({'time': self.time, 'text': cause.capitalize()+'.'})
        if self.mine(o.side):
            self.note(f'{o.listing} {cause}.')

    def officers_down_with_ship(self, ship):
        """When a ship goes, most of those on her bridge go with her."""
        for o in self.officers_aboard(ship.id):
            if self.rng.random() < .16:
                o.status = 'Active'
                o.ship = None
                o.formation = None
                self.roster_changed()
                o.note = f'Rescued from {ship.name}.'
                for entry in o.commands:
                    if entry['to'] is None:
                        entry['to'] = self.time
                o.history.append({'time': self.time,
                                  'text': f'Taken off {ship.name} as she sank; returned to the list.'})
                if self.mine(o.side):
                    self.note(f'{o.listing} rescued from {ship.name}.')
            else:
                self.kill_officer(o, f'lost with {ship.name}')

    def credit_kill(self, ship_id):
        o = self.ship_officer(ship_id)
        if o:
            o.kills += 1
        admiral = self.force_admiral(ship_id)
        if admiral is not None and admiral is not o:
            admiral.kills += 1

    def credit_damage(self, ship_id, amount):
        """Hits landed go on the record of whoever has her, as they land."""
        if amount <= 0:
            return
        o = self.ship_officer(ship_id)
        if o:
            o.damage += amount
        admiral = self.force_admiral(ship_id)
        if admiral is not None and admiral is not o:
            admiral.damage += amount

    def commend(self, officer, note=''):
        """Mark an officer for distinguished conduct. Yours to give."""
        officer.commendations.append({'time': self.time, 'rank': officer.rank,
                                      'note': note or 'for distinguished conduct'})
        officer.history.append({'time': self.time,
                                'text': f'Mentioned in despatches {note or "for distinguished conduct"}.'})
        if self.mine(officer.side):
            self.note(f'{officer.listing} mentioned in despatches.')
        return True, f'{officer.listing} mentioned in despatches.'

    def force_admiral(self, ship_id):
        """The flag officer this ship serves under, if any."""
        f = self.formation_for(ship_id)
        return self.formation_admiral(f.id) if f else None

    def credit_battle(self, ship_id, title):
        """Everyone who fought this action gets it on their record."""
        people = list(self.officers_aboard(ship_id))
        admiral = self.force_admiral(ship_id)
        if admiral is not None and admiral not in people:
            people.append(admiral)
        for o in people:
            if title not in o.battles:
                o.battles.append(title)

    # -- the list ------------------------------------------------------------

    def tick_officers(self, dt):
        """Accrue sea time, fill vacant commands, and review the list."""
        from simulation import Ship
        for o in self.officers:
            if o.status != 'Active' or o.ship is None:
                continue
            ship = self.entity(o.ship)
            if isinstance(ship, Ship) and ship.alive:
                o.seniority += dt*COMMAND_WEIGHT.get(ship.kind, 1.0)*.01
            else:
                o.ship = None
        if self.time < self.promotion_at:
            return
        self.promotion_at = self.time+2880      # the list is reviewed every other day
        for side in self.powers:
            self.fill_vacancies(side)
            self.review_list(side)

    def fill_vacancies(self, side):
        for s in self.ships:
            if s.side != side or not s.alive or s.convoy:
                continue
            if self.ship_officer(s.id) is None:
                self.staff_ship(s)
        # A task force whose flagship has gone shifts the flag to another ship.
        for f in self.formations:
            if f.side != side or f.kind != 'Task force':
                continue
            admiral = self.formation_admiral(f.id)
            flag = self.flagship_of(f)
            if admiral and flag and admiral.ship != flag.id:
                admiral.ship = flag.id

    def review_list(self, side):
        """Promote the deserving."""
        ours = self.mine(side)
        flag_floor = rank_index(FLAG_RANKS[0])
        for o in self.officers:
            if o.side != side or o.status != 'Active' or o.flag:
                continue
            merit = o.seniority+o.kills*55+len(o.battles)*18
            needed = 190+70*rank_index(o.rank)
            if merit < needed:
                continue
            ship = self.entity(o.ship) if o.ship is not None else None
            # The highest rank this step may leave him holding.
            ceiling = rank_index(COMMAND_RANK.get(ship.kind, 'Captain'))+1 if ship else len(RANKS)-1
            if ours:
                ceiling = min(ceiling, flag_floor-1)
            if rank_index(o.rank) >= ceiling:
                continue
            if side == 'Red' or self.rng.random() < .75:
                self.promote(o, 'for service in the sector')
        if ours:
            return
        flags = [o for o in self.officers if o.side == side and o.available and o.flag]
        if len(flags) < 3:
            pool = [o for o in self.officers
                    if o.side == side and o.status == 'Active' and not o.flag
                    and rank_index(o.rank) >= rank_index('Captain')]
            best = max(pool, key=lambda o: o.seniority+o.kills*60, default=None)
            if best is not None:
                self.promote(best, 'to flag rank')
            else:
                self.raise_officer(side, 'Rear Admiral')
