"""The thinking part of the opponent: campaigns, plans and doctrine.

Three clocks, because the questions are asked at three different speeds.

  Every four hours a staff reads the war — its own strength, what it has
  seen of the enemy's, where its trade is exposed and where his is — and
  decides what it is *trying to do*. Those intents are campaigns, and they
  last weeks. It runs few of them, gives each enough to succeed with, and
  does not reopen what it has given up.

  Every five minutes each campaign moves its forces on. This is where a
  landing is seen through, a raider is sent to a sea area, a convoy is
  covered.

  Every time a force has an enemy in sight it picks a battle plan — line
  of battle, torpedo strike, pincer, withdrawal — and holds it for long
  enough to carry it out.

What this replaces was a single if/elif ladder, re-decided from scratch
every five minutes, with no memory and no intent: it would turn for home
on one cycle and charge on the next, and it attacked three objectives with
three forces rather than one objective with three.
"""
import math

from operations import Campaign
from diplomacy import UNCLAIMED

WARSHIPS = ('BB', 'CA', 'CL', 'DD')
# A raider wants reach and a heavy gun. A cruiser loose in the sea lanes is
# the most expensive thing a navy can be asked to deal with.
#
# Capital ships are not raiders. A battleship detached to the trade routes
# is a battleship not in the line, and the staff was doing it on the first
# morning of the war — the whole battle line's worth of gun sitting off the
# enemy's headquarters while the fleet it belonged to was eight hundred
# miles away. Worth 0 means never chosen.
RAIDER_WORTH = {'BB': 0, 'CA': 3.0, 'CL': 2.0, 'DD': .7, 'AP': 0, 'AK': 0}


class HighCommand:
    """Campaign-level thinking, mixed into the World."""

    # Minutes between staff conferences. A staff that re-decides the war
    # every ninety minutes does not have a plan, it has a reflex: the old
    # interval was short enough that a campaign could be opened, starved of
    # forces and abandoned inside a single day, over and over.
    THINK_EVERY = 240.0
    # The first conference does not happen on the opening tick. A navy does
    # not have its war plan drafted, its forces told off and a squadron at
    # sea in the first five minutes, and when it did, every campaign opened
    # the same way.
    FIRST_CONFERENCE = 600.0
    PLAN_HOLD = 24.0          # minutes a battle plan is held before review

    # How much more than parity the staff wants before it commits.
    #
    # A player handles a force of his own size better than the staff does —
    # he concentrates his fire, he reads a withdrawal, he does not leave a
    # cripple behind. So the staff is told to assume it will lose an even
    # fight and to stop picking them. Everything that asks "is this enough?"
    # multiplies by this.
    FORCE_MARGIN = 1.5
    # At most this many campaigns running at once, so the fleet is doing a
    # few things properly rather than six things badly.
    MAX_CAMPAIGNS = 3
    # How long an abandoned objective is left alone before the staff may
    # propose it again. Without this the conference reopens what it just
    # gave up, every cycle, for ever.
    REGRET = 4320.0
    # How long a sweep for the enemy's main body runs before the staff
    # admits it has not found him and gives the ships back.
    HUNT_TERM = 7200.0

    # -- reading the war -------------------------------------------------

    def belongs_to_enemy(self,side,uid):
        """Is the hull on this contact flown by somebody we are fighting?

        The contact plot holds every foreign ship in sight, which is
        right — you can see a neutral's funnel smoke, and you can read
        her flag. What was wrong was the reading: everything that asked
        "how strong is the enemy" summed the *whole plot*, which in a
        sector of two powers was the same question and in a sector of
        thirteen is not.

        Measured on seed 1: Red, at war with two neighbours and with
        all twelve of its own hulls afloat and undamaged, read its
        force ratio as 0.15 — it believed it was facing the combined
        navies of the archipelago — and so declined to attempt a
        landing on any day of the campaign. Every realm in the sector
        was doing this, which is why so little ever happened.
        """
        ship=self.entity(uid)
        return ship is not None and self.at_war(side,getattr(ship,'side',''))

    def remembered_enemy_power(self,side):
        # Position contacts expire quickly. Observed hulls remain in the strategic
        # picture until their destruction is observed; do not invent new hulls.
        memory={uid:c for uid,c in
                getattr(self,'enemy_memory',{}).get(side,{}).items()
                if self.belongs_to_enemy(side,uid)}
        total=0.0
        for c in memory.values():
            age=max(0,self.time-c[2]);observed=c[4];maximum=c[5] if len(c)>5 else observed
            possible=min(maximum,observed+age*.005)
            confidence=max(.35,1-age/20000)
            total+=possible*confidence
        return total

    def war_picture(self, side):
        """What the staff believes, as of now.

        Built only from what this side can actually see — its own ships and
        its contact plot — so the AI is not reading the player's mind.
        """
        enemies = self.enemies_of(side)
        own = [s for s in self.ships if s.side == side and s.alive and not s.convoy]
        warships = [s for s in own if s.kind in WARSHIPS]
        # The whole plot, for anything that means "what is in sight";
        # the enemy's share of it for anything that means "what are we
        # up against". See `belongs_to_enemy` for what counting the
        # wrong one did to the sector.
        seen = [c for uid, c in self.contacts[side].items()
                if self.time-c[2] < 240]
        hostile = [c for uid, c in self.contacts[side].items()
                   if self.time-c[2] < 240 and self.belongs_to_enemy(side, uid)]
        enemy_power = sum(c[4] for c in hostile if c[3] in WARSHIPS)
        raiders = [c for c in hostile if c[3] in WARSHIPS]
        mine = [i for i in self.islands if i.side == side]
        theirs = [i for i in self.islands if i.side in enemies]
        # Ground held by somebody this side is not yet fighting. It used
        # to be ground held by nobody at all, and when every harbour in
        # the sector came to belong to a country that list went empty —
        # which left the staff with its own enemy's harbours as the only
        # objectives it could see, and it went straight for them on the
        # first morning of the war. Red took Blue's whole island in nine
        # days. Taking one of these still means a war; see `provoke`,
        # and see NEW_WAR for what the staff thinks that is worth.
        loose = [i for i in self.islands if i.naval
                 and i.side != side and i.side not in enemies]
        traders = [s for s in self.ships if s.side == side and s.alive and s.convoy]
        # Our shipping that an enemy warship has been seen within reach of.
        exposed = [t for t in traders
                   if any(math.dist([t.x, t.y], [c[0], c[1]]) < 70 for c in raiders)]
        return {
            'power': sum(s.hp for s in warships),
            'enemy': max(200.0, enemy_power, self.remembered_enemy_power(side)),
            'warships': warships,
            'transports': [s for s in own if s.kind == 'AP' and s.hold],
            'mine': mine, 'theirs': theirs, 'loose': loose,
            'enemies': enemies,
            'traders': traders, 'exposed': exposed,
            'contacts': seen, 'raiders': raiders,
            'enemy_trade': [c for c in self.contacts[side].values()
                            if self.time-c[2] < 240 and c[3] == 'AK'],
        }

    # -- campaigns -------------------------------------------------------

    def campaigns_of(self, side):
        return [c for c in self.campaigns if c.side == side and c.state
                not in ('Won', 'Abandoned', 'Completed')]

    def open_campaign(self, side, kind, target, priority, note=''):
        campaign = Campaign(id=self.ident(), side=side, kind=kind,
                            name=self.campaign_name(side, kind), target=target,
                            opened=self.time, review=self.time+self.THINK_EVERY*4,
                            priority=priority, note=note)
        self.campaigns.append(campaign)
        return campaign

    # What each weight of country attempts, and what it does not.
    #
    # The campaign brain was written for two expeditionary navies, and
    # when it was handed to thirteen countries it handed a sultanate's
    # repertoire to a city-state on one harbour: a fleet action against
    # a main body, a commerce war on another country's trade routes, a
    # landing on an island three days' sail away — with one destroyer.
    # What that produced was not a weak power playing badly; it was a
    # power that spent everything it had on an operation it abandoned,
    # and left its own harbour empty while it did.
    #
    # So the repertoire follows the weight. A great power does all of
    # it. A middle power does everything but seek a fleet action,
    # because bringing a main body to action is what a country with a
    # main body does. A small one keeps the sea around its own island
    # and nothing further: no raiding, which is a war with somebody
    # else's country as well as a use for a cruiser, and a landing only
    # on ground it can see from home.
    DOCTRINE = {
        'Great':      ('Rebuild', 'Raid', 'Escort', 'Seize', 'Hunt', 'Defend'),
        'Middle':     ('Rebuild', 'Raid', 'Escort', 'Seize', 'Defend'),
        'Small':      ('Rebuild', 'Escort', 'Seize', 'Defend'),
        'City state': ('Rebuild', 'Escort', 'Seize', 'Defend'),
    }
    # Tiers whose landings go no further than their own landmass.
    HOME_GROUND = ('Small', 'City state')

    def doctrine(self, side):
        """The campaigns this country's staff is willing to open."""
        held = self.powers.get(side)
        tier = held.tier if held is not None else 'Great'
        return self.DOCTRINE.get(tier, self.DOCTRINE['Great'])

    def may_open(self, side, kind):
        return kind in self.doctrine(side)

    def home_ground_only(self, side):
        """Whether this staff's landings stay on its own island."""
        held = self.powers.get(side)
        return held is not None and held.tier in self.HOME_GROUND

    def regretted(self, side, kind, target):
        """True if this exact objective was given up recently.

        A landing on Sandakan was opened and abandoned thirteen times in
        three days of one campaign — every conference, at the review
        interval exactly — because nothing about the decision to want it
        had changed and nothing about the inability to do it had either.
        """
        for c in self.campaigns:
            if (c.side == side and c.kind == kind and c.target == target
                    and c.state == 'Abandoned'
                    and self.time-c.opened < self.REGRET):
                return True
        return False

    def committed(self, side):
        """Campaigns that are actually consuming the fleet's attention."""
        return [c for c in self.campaigns_of(side) if c.kind != 'Rebuild']

    CAMPAIGN_WORDS = {
        'Seize': ('Landfall', 'Anvil', 'Keystone', 'Beachhead', 'Foothold', 'Harrow'),
        'Raid': ('Seawolf', 'Longshore', 'Driftnet', 'Cormorant', 'Reaper', 'Shearwater'),
        'Hunt': ('Deadlight', 'Bloodhound', 'Fetterlock', 'Thunderhead', 'Gauntlet'),
        'Escort': ('Watchman', 'Lanyard', 'Shepherd', 'Bulwark', 'Safe Passage'),
        'Rebuild': ('Husbandry', 'Reprieve', 'Forge'),
    }

    def campaign_name(self, side, kind):
        used = {c.name for c in self.campaigns
                if c.state not in ('Won', 'Abandoned', 'Completed')}
        for word in self.CAMPAIGN_WORDS.get(kind, ('Endeavour',)):
            if f'Operation {word}' not in used:
                return f'Operation {word}'
        n = 2
        while f'Operation {kind} {n}' in used:
            n += 1
        return f'Operation {kind} {n}'

    def think(self, side):
        """A staff conference: what are we trying to do?"""
        picture = self.war_picture(side)
        # Finished business is kept a while for the record and then let go,
        # so the list does not grow without bound over a long campaign.
        self.campaigns = [c for c in self.campaigns
                          if c.state not in ('Won', 'Abandoned', 'Completed')
                          or self.time-c.opened < 20000]
        live = self.campaigns_of(side)
        for campaign in live:
            self.review_campaign(campaign, picture)
        live = self.campaigns_of(side)
        kinds = {c.kind for c in live}
        ratio = picture['power']/picture['enemy']

        # Beaten badly enough and there is nothing to do but rebuild. A
        # fleet that keeps feeding squadrons into a stronger one loses them
        # for nothing, which is exactly what the old brain did.
        if ratio < .45 and len(picture['warships'])<4 and 'Rebuild' not in kinds:
            self.open_campaign(side, 'Rebuild', None, 3.0,
                               'Concentrate at the fleet base and refuse action.')
            kinds.add('Rebuild')
        elif ratio>.75 or (len(picture['warships'])>=4 and any(
                f.side==side and self.force_ready(f) for f in self.formations)):
            for campaign in live:
                if campaign.kind == 'Rebuild':
                    campaign.state = 'Won'

        # Commerce warfare, always worth a squadron and worth more when the
        # fleet cannot face his. This is where a lone heavy cruiser earns
        # her keep: she cannot beat his battle line but she can make the
        # whole sea unsafe for his shipping.
        raiding = [c for c in live if c.kind == 'Raid']
        want_raids = 1 if ratio > .9 else 2
        room = len(self.committed(side)) < self.MAX_CAMPAIGNS
        # A slot is kept for the landing. Raiding is considered first
        # and `MAX_CAMPAIGNS` is three, so two raiders and an escort
        # filled a staff's whole attention permanently and the one
        # campaign that takes ground never got a look in — measured on
        # seed 1, Red held three transports with nine regiments aboard
        # for eight days, at war with two neighbours, and opened
        # nothing but commerce raids. The cheapest thing a fleet does
        # must not crowd out the decisive one.
        landing_wanted = (not any(c.kind == 'Seize' for c in live)
                          and bool(picture['transports'])
                          and self.may_open(side, 'Seize')
                          and self.landing_party(side))
        raid_room = (len(self.committed(side))
                     < self.MAX_CAMPAIGNS-(1 if landing_wanted else 0))
        if (len(raiding) < want_raids and picture['warships']
                and 'Rebuild' not in kinds and raid_room
                and self.may_open(side, 'Raid')):
            lane = self.richest_lane(side)
            if lane is not None:
                campaign = self.open_campaign(
                    side, 'Raid', lane, 2.2 if ratio < .9 else 1.4,
                    'Work his trade routes and decline action with anything heavier.')
                raiding.append(campaign)
        # A raiding squadron is detached for the purpose rather than waited
        # for. Every task force has a transport in it somewhere, so a brain
        # that only looked for an existing force with none never raided at
        # all — and the whole point of a raider is that she is sent out on
        # her own.
        for campaign in raiding:
            if not campaign.forces and 'Rebuild' not in kinds:
                self.form_raider(side, campaign)

        # Our own shipping, if he is hunting it.
        if (picture['exposed'] and not any(c.kind == 'Escort' for c in live)
                and self.may_open(side, 'Escort')):
            self.open_campaign(side, 'Escort', None, 2.6,
                               'Cover the convoy routes and run his raiders down.')

        # Take ground. This is how a war is actually won, so it outranks
        # covering the trade — an escort campaign used to take the forces a
        # landing needed, at 2.6 against the landing's 2.4, and the ground
        # never got taken.
        #
        # One landing at a time, and only one that there is a force fit to
        # carry out this minute. Opening it on the strength of a transport
        # existing somewhere, then abandoning it a conference later for
        # want of anybody to do it with, is what produced thirteen
        # Operation Anvils against the same island.
        seizing = [c for c in live if c.kind == 'Seize']
        # Counted again: a raid or an escort opened above has taken a
        # slot since, and the stale count let a staff exceed its own
        # limit on the same conference it reserved against it.
        room = len(self.committed(side)) < self.MAX_CAMPAIGNS
        if (ratio > .6*self.FORCE_MARGIN and picture['transports']
                and not seizing and room and self.landing_party(side)
                and self.may_open(side, 'Seize')):
            prize = self.best_objective(side, picture, {c.target for c in seizing})
            if prize is not None and not self.regretted(side, 'Seize', prize.id):
                self.open_campaign(side, 'Seize', prize.id, 2.8,
                                   f'Take and hold {prize.name}.')

        # And destroy his fleet when ours is the stronger. The margin is not
        # applied to the threshold — it is applied to the force sent, in
        # FORCES_WANTED — because a staff that will only seek action at two
        # to one never seeks action at all.
        if (ratio > 1.25 and not any(c.kind == 'Hunt' for c in live)
                and room and self.may_open(side, 'Hunt')):
            quarry = self.fattest_contact(side, picture)
            if quarry is not None:
                self.open_campaign(side, 'Hunt', None, 2.0,
                                   'Bring his main body to action while we have '
                                   'the advantage.')
        self.allocate(side)

    def landing_party(self, side):
        """A force that could be told off to a landing right now.

        Asked before a Seize is opened rather than after. The old order —
        open the campaign, then discover there is nobody to give it — is
        the whole of the reopening loop.

        Troops in one force and a screen anywhere, not both in one
        force: the squadrons are organised by class and `requisition`
        puts the operation together out of several. Asking one force
        to be the whole landing is what froze a realm out of landings
        for good once its landing squadron lost its own destroyers.
        """
        mine = [f for f in self.formations
                if f.side == side and f.kind == 'Task force'
                and self.members(f) and (self.automatic(side) or f.auto)]
        carrying = [f for f in mine
                    if any(self.regiments_aboard(s) for s in self.members(f)
                           if s.kind == 'AP')]
        if not carrying:
            return False
        escorts = sum(1 for f in mine for s in self.members(f)
                      if s.kind in WARSHIPS)
        return escorts >= self.LANDING_SCREEN

    def form_raider(self, side, campaign):
        """Detach a raiding squadron and send it to sea.

        Not necessarily destroyers. A cruiser loose on the trade routes is
        the most expensive thing a navy can be asked to deal with — she
        outruns what can kill her and kills what can catch her — so the
        best raider available is taken, up to three hulls, from forces that
        can spare them. Capital ships are not available: a battleship
        belongs in the line, and RAIDER_WORTH says so.
        """
        spare = []
        for f in self.formations:
            if f.side != side or f.kind != 'Task force' or f.raid_returning:
                continue
            if not self.automatic(side) and not f.auto:
                continue
            units = self.members(f)
            guns = [u for u in units if u.kind in WARSHIPS and u.order!='Repair']
            # Never strip a force below a fighting minimum, and never take
            # the ship a landing force depends on for cover.
            keep = 3 if any(u.kind == 'AP' for u in units) else 2
            if f.campaign is None and f.mission in ('Assemble','Hold') and not any(u.kind=='AP' for u in units):
                keep=0
            if len(guns) <= keep:
                continue
            for u in sorted(guns, key=lambda u: -RAIDER_WORTH.get(u.kind, 0)):
                if len(guns)-sum(1 for x in spare if x in guns) <= keep:
                    break
                if u.hp/max(1, u.max_hp) < .75 or u.ammo < 45:
                    continue
                if RAIDER_WORTH.get(u.kind, 0) < 1:
                    continue
                spare.append(u)
        if not spare:
            return None
        spare.sort(key=lambda u: -RAIDER_WORTH.get(u.kind, 0)*u.hp)
        chosen = spare[:3 if len(spare) >= 3 else len(spare)]
        # One good heavy ship is a raider; so is a pair of cruisers. Three
        # destroyers are a screen and belong with the fleet.
        if sum(RAIDER_WORTH.get(u.kind, 0) for u in chosen) < 1.8:
            return None
        squadron = self.make_formation([u.id for u in chosen],
                                       self.fleet_name(side, 'Raiding Squadron'))
        if squadron is None:
            return None
        self.assign_admiral(squadron, self.spare_admiral(side))
        squadron.auto = True
        squadron.campaign = campaign.id
        squadron.mission = 'Raid trade'
        campaign.forces.append(squadron.id)
        campaign.state = 'Under way'
        if self.mine(side):
            self.note(f'{squadron.name} detached to work the trade routes.')
        return squadron

    def review_campaign(self, campaign, picture):
        """Is this still worth doing?"""
        previous=campaign.state
        self.track_operation_results(campaign,[f for f in self.formations if f.id in campaign.forces])
        if campaign.kind == 'Seize':
            island = self.entity(campaign.target)
            if island is None or island.side == campaign.side:
                campaign.state = 'Won'
            elif self.time > campaign.review and not campaign.forces:
                # Given a day and still nobody to do it with: let it go.
                campaign.state = 'Abandoned'
            elif self.time > campaign.opened+20000:
                campaign.state = 'Abandoned'   # a fortnight is long enough
        elif campaign.kind == 'Escort':
            if campaign.metrics.get('deliveries',0)>0 and not picture['exposed']:
                campaign.state = 'Won'
        elif campaign.kind=='Defend':
            base=self.entity(campaign.target)
            if base is None or base.side!=campaign.side:campaign.state='Abandoned'
            elif not any(math.dist(base.anchor,c[:2])<90 for c in picture['contacts']):
                campaign.state='Completed'
        elif campaign.kind == 'Hunt':
            if picture['power'] < picture['enemy']*.9:
                campaign.state = 'Abandoned'
            elif self.time-campaign.opened > self.HUNT_TERM:
                # A sweep that has not brought him to action in five
                # days is not going to. It held three task forces for
                # twenty days of a measured campaign while the landing
                # that outranked it sat at its moorings for want of
                # anybody to carry it out.
                campaign.state = 'Completed'
                campaign.note = 'Sweep concluded: his main body was not found.'
        elif campaign.kind == 'Raid':
            if self.time > campaign.opened+6000:
                campaign.state = 'Won' if campaign.metrics.get('merchant_kills',0)>0 else 'Completed'
                campaign.note='Raid concluded: '+('cargo denied.' if campaign.metrics.get('merchant_kills',0)>0 else 'no confirmed cargo denial.')
        campaign.forces = [f for f in campaign.forces
                           if any(x.id == f and self.members(x) for x in self.formations)]
        if previous!=campaign.state:
            self.chronicle.record(self.time,'campaign_outcome',campaign=campaign.id,side=campaign.side,
                                  state=campaign.state,metrics=dict(campaign.metrics),reason=campaign.note)

    # What opening a fresh war costs the staff, measured against a score
    # where distance is worth .7 a mile — so the first one is roughly
    # "sixty miles of extra steaming". It is charged *per war already
    # open*, because the second front is dearer than the first and the
    # fourth is ruinous, and a staff that cannot price that declares on
    # its whole neighbourhood: at a flat rate Red opened eight wars in
    # thirty days and conquered twenty-nine of the sector's forty-six
    # settlements, wiping four countries off the board.
    #
    # This is doctrine rather than balance, and it is meant to outlive
    # Phase 3. Tuning it against realms that cannot yet fight back would
    # produce a number that is wrong the moment they can.
    NEW_WAR = 42.0

    def best_objective(self, side, picture, taken):
        """The harbour most worth taking: near, weak, and worth having."""
        home = self.home_port(side)
        anchor = [home.x, home.y] if home else [480, 320]
        # What it could put ashore if it loaded everything it owns. An
        # objective that wants more than that is one the staff cannot
        # take however much it would like to, and choosing it anyway is
        # how an operation sails, fails and is abandoned three times.
        lift = self.berths(side)
        # A small country's landing goes across its own island, not
        # across the sector. It has one transport and no second one to
        # replace her with, and an expedition that misses leaves its
        # capital with the garrison that was aboard.
        held = self.powers.get(side)
        ground = (held.home_land if held is not None
                  and self.home_ground_only(side) else None)
        best, pick = None, None
        for island in picture['loose']+picture['theirs']:
            if island.id in taken or not island.naval:
                continue
            # An operation against a country that has just surrendered
            # to us is an operation that will be called off on the
            # beach. Better not to sail it.
            if self.truce(side, island.side):
                continue
            if ground is not None and (
                    island.geo_id != ground
                    # And only ground belonging to somebody already
                    # shooting at it. A small power does not start a war
                    # for a harbour; it finishes one it was handed.
                    or island.side not in picture.get('enemies', ())):
                continue
            if self.troops_wanted(side, island) > max(2, lift):
                continue
            defence = self.estimated_port_defence(side,island)+(300 if island.capital else 0)
            reach = min((math.dist([island.x, island.y], [i.x, i.y])
                         for i in picture['mine']), default=400)
            worth = 30+island.level*20+len(island.exports)*25
            bill=self.material_bill(side,'CL')
            for resource in {e['resource'] for e in island.exports}:
                need=bill.get(resource,0)*2
                if need and self.stock[side].get(resource,0)<need:
                    worth+=80*(1-self.stock[side].get(resource,0)/need)
            score = worth-defence*.35-reach*.7
            # A harbour belonging to somebody we are not fighting is a
            # second war as well as a prize, and a staff that cannot see
            # the difference declares on the whole sector in a fortnight.
            if island.side not in picture.get('enemies', ()):
                score -= self.NEW_WAR*(1+len(picture.get('enemies', ())))
            if best is None or score > best:
                best, pick = score, island
        return pick

    def richest_lane(self, side):
        """The sea area his shipping has most often been seen in.

        With nothing sighted yet there is nothing to know, and a raider
        sent out on the strength of it is not raiding, she is being told
        where the enemy lives. The staff used to fall straight back on the
        water off his headquarters — so the opening move of every campaign,
        decided before a single hull had been seen, was a squadron sent six
        hundred miles to sit on the player's home anchorage.

        With no sighting the staff has to guess, and the guess it makes is
        the one a staff would make: his cargoes sail from the harbours he
        holds, so the water off his most distant outport is where they are
        thinnest escorted. Not his headquarters — that was the old guess,
        and a squadron sent six hundred miles to sit on the enemy's home
        anchorage before a hull had been sighted is not raiding, it is
        being told where he lives. Not the middle of the sector either:
        that was the first attempt at a correction and it put the raiders
        in open water with no trade in it at all.
        """
        foe = self.principal_foe(side)
        sightings = [c for c in self.contacts[side].values() if c[3] == 'AK']
        if sightings:
            region = self.board.region_at(sightings[-1][0], sightings[-1][1])
            if region:
                return region['id']
        theirs = self.home_port(foe)
        if theirs is None:
            return None
        outports = [i for i in self.islands
                    if i.side == foe and i.naval and not i.capital and i.resource]
        if outports:
            far = max(outports, key=lambda i: math.dist(i.anchor, theirs.anchor))
            region = self.board.region_at(*far.anchor)
            if region:
                return region['id']
        region = self.board.region_at(*theirs.anchor)
        return region['id'] if region else None

    def fattest_contact(self, side, picture):
        groups = [c for c in picture['contacts'] if c[3] in ('BB', 'CA')]
        return max(groups, key=lambda c: c[4], default=None)

    # -- telling off forces ----------------------------------------------

    def force_fitness(self, f, kind):
        """How suited a task force is to a kind of campaign."""
        units = self.members(f)
        if not units:
            return -1
        guns = sum(u.hp for u in units if u.kind in WARSHIPS)
        # Regiments embarked, not an abstract quantity of marines. The old
        # scale ran 0-180 and the weights below are kept equivalent: a
        # full transport of two regiments is worth what 180 marines were.
        lift = sum(self.regiments_aboard(u) for u in units if u.kind == 'AP')
        marines = lift*90
        speed = min((u.speed for u in units), default=0)
        if kind == 'Seize':
            # Loaded troops and a screen to take them in. Whether the screen
            # is actually closed up on the transport is a question for the
            # moment the landing starts (landing_ready, in step_seize), not
            # for whether this force is the right one to send: asking it
            # here meant a force could only be told off to a landing it was
            # already in position to carry out.
            #
            # A landing wants three forces (`FORCES_WANTED`) and the
            # sector's squadrons are organised by class, so the troops
            # and the screen are in different ones. Demanding both of
            # every force meant a warship squadron scored -1 for a
            # landing and could never be requisitioned into one: a
            # realm whose landing squadron lost its own two destroyers
            # could never assemble another operation, however many
            # warships it had elsewhere. Measured on seed 1, that is
            # Red from the second day to the end — three transports,
            # six regiments aboard, four warships, and not one landing
            # in eight days.
            #
            # Lift is still what a landing is mostly made of, so a
            # loaded force is worth far more than a screen; a screen
            # is worth having rather than worthless.
            escorts = sum(1 for u in units if u.kind in WARSHIPS)
            if lift > 0:
                return guns*.5+marines*3
            return guns*.5 if escorts >= 2 else -1
        if kind == 'Raid':
            if not any(u.kind in WARSHIPS for u in units) or any(u.kind in ('AP','AK') for u in units):return -1
            # Reach, a heavy gun and no transports to slow her down.
            if lift > 0:
                return -1
            return sum(RAIDER_WORTH.get(u.kind, 0)*u.hp for u in units)*.01+speed*2
        if kind == 'Hunt':
            return guns-marines
        if kind == 'Escort':
            return sum(u.hp for u in units if u.kind in ('DD', 'CL'))+speed
        if kind=='Defend':return guns if lift<=0 else -1
        return guns

    # Task forces each kind of campaign wants before it will set out. The
    # fighting ones want weight: the staff is assumed to lose an even
    # action, so it is told not to go looking for one.
    FORCES_WANTED = {'Seize': 3, 'Hunt': 3, 'Escort': 2, 'Raid': 1, 'Rebuild': 1,'Defend':1}

    def requisition(self, side, campaign, assigned, pool, live):
        """Take a task force off a lesser campaign for this one."""
        for lesser in sorted(live, key=lambda c: c.priority):
            if lesser is campaign or lesser.priority >= campaign.priority:
                continue
            if lesser.departed is not None:
                continue
            held = [f for f in pool if f.campaign == lesser.id]
            for f in list(held):
                if len(held) <= 1:
                    break
                if self.force_fitness(f, campaign.kind) <= 0:
                    continue
                held.remove(f)
                if f.id in lesser.forces:
                    lesser.forces.remove(f.id)
                f.campaign = campaign.id
                campaign.forces.append(f.id)
                assigned.append(f)
                self.chronicle.record(self.time, 'campaign_requisition',
                                      campaign=campaign.id, formation=f.id,
                                      side=side, taken_from=lesser.id,
                                      reason='Higher-priority operation short of force')
                if self.operation_ready(campaign, assigned):
                    return True
        return False

    def allocate(self, side):
        """Hand the task forces out to the campaigns that need them most."""
        live = sorted(self.campaigns_of(side), key=lambda c: -c.priority)
        pool = [f for f in self.formations
                if f.side == side and f.kind == 'Task force' and self.members(f)
                and (self.automatic(side) or f.auto)
                and not f.raid_returning]
        for f in pool:
            if f.campaign is not None and not any(c.id == f.campaign for c in live):
                f.campaign = None
        emergency=next((c for c in live if c.kind=='Rebuild'),None)
        if emergency:
            # Every force, fit or not. A beaten fleet is precisely the fleet
            # that fails a fitness test, and the order it is being given is
            # to concentrate at the base and refuse action — which is the
            # one order a force in that state can always carry out.
            for f in pool:f.campaign=emergency.id
            for c in live:
                if c is not emergency:
                    c.forces=[];c.state='Abandoned'
            live=[emergency]
        # Everything else wants a force that can actually do the job.
        free = [f for f in pool if emergency or self.force_fit(f)]
        for campaign in live:
            campaign.forces = [f.id for f in pool if f.campaign == campaign.id]
            want = self.FORCES_WANTED.get(campaign.kind, 1)
            assigned=[f for f in pool if f.id in campaign.forces]
            if len(campaign.forces) >= want or (assigned and self.operation_ready(campaign,assigned)):
                continue
            spare = [f for f in free if f.campaign is None]
            spare = [f for f in spare if self.force_fitness(f, campaign.kind) > 0]
            spare.sort(key=lambda f: -self.force_fitness(f, campaign.kind))
            for f in spare[:want-len(campaign.forces)]:
                f.campaign = campaign.id
                campaign.forces.append(f.id)
                self.chronicle.record(self.time,'campaign_allocation',campaign=campaign.id,
                                      formation=f.id,side=side,reason='Assigned suitable force')
                assigned.append(f)
                if self.operation_ready(campaign,assigned):break
            # Still short, and every force is spoken for: take one off
            # something that matters less and has not sailed yet.
            #
            # Priority ordered the handing-out but not the holding-on,
            # so a sweep opened on Tuesday kept three task forces for
            # the rest of the war while the landing that outranked it
            # waited at its moorings for somebody to carry it out. A
            # campaign under way is left alone — breaking up an
            # operation in progress is how both of them fail — and a
            # donor is never stripped of its last force.
            if not self.operation_ready(campaign,assigned):
                self.requisition(side,campaign,assigned,pool,live)
            # An operation that cannot be given what it needs waits at its
            # moorings until it can. Going anyway with half the force is
            # how a navy loses squadrons one at a time, which is exactly
            # what it was doing: every force it had, out alone, somewhere
            # different, each of them beatable.
            if campaign.departed is not None:
                continue
            if self.operation_ready(campaign,assigned):
                campaign.state = 'Under way'
            else:
                campaign.state = 'Forming'
                for fid in campaign.forces:
                    force = next((x for x in self.formations if x.id == fid), None)
                    if force is not None and not self.force_ready(force):
                        self.assemble(force)
        # Reinforce incomplete packages; keep the remainder assembled in reserve.
        if live:
            for f in free:
                if f.campaign is None:
                    suitable=next((c for c in live if self.force_fitness(f,c.kind)>0
                                   and not self.operation_ready(c,[g for g in pool if g.id in c.forces])),None)
                    if suitable:
                        f.campaign=suitable.id;suitable.forces.append(f.id)
                    else:self.assemble(f)
