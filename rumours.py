"""Whispers from the sector: fragmentary intelligence about the enemy.

A rumour is almost never invented out of nothing. It starts from something
that is really happening — a task force at sea, a garrison being built up, a
hull on the slip — and then gets the details wrong on the way to you. Where a
source is good you hear roughly the truth; where it is poor the position
drifts, the count is off, or the destination is the wrong harbour in the right
direction. Occasionally you hear about something that was true last week and
is not true now.

Nothing here reveals a contact or grants vision. A rumour is a hint, written
down, that you may act on or ignore.
"""
import math

# Who talks, how good they are, and what they tend to know.
#
#   fidelity: 0 to 1, how close to the truth their details land
#   reach:    how far from the informant the subject can be, in nautical miles
#   tells:    which claims this source is capable of making
# A lead ending in '|p' takes a plural verb.
SOURCES = [
 {'key':'coastwatcher','fidelity':(.64,.92),'reach':70,'needs':'island',
  'tells':('position','strength','heading'),
  'lead':['A coastwatcher on {place}','The watch post on {place}',
          'A spotter stationed above {place}','Our observer on {place}']},
 {'key':'informant','fidelity':(.40,.74),'reach':120,'needs':'island',
  'tells':('position','strength','destination','buildup'),
  'lead':['A local informant on {place}','Villagers on {place}|p',
          'A headman from {place}','A trader putting in at {place}']},
 {'key':'fishermen','fidelity':(.32,.64),'reach':85,'needs':'water',
  'tells':('position','strength'),
  'lead':['Fishing boats working {place}|p','A fishing crew out of {place}',
          'Native craft in {place}|p','Pearl divers near {place}|p']},
 {'key':'patrol','fidelity':(.74,.96),'reach':60,'needs':'ship',
  'tells':('position','strength','heading'),
  'lead':['{ship} on patrol','A picket from {ship}','{ship}, sweeping ahead',
          'The watch aboard {ship}']},
 {'key':'aircraft','fidelity':(.70,.94),'reach':150,'needs':'base',
  'tells':('position','strength','heading'),
  'lead':['A long-range patrol flight out of {place}','A reconnaissance aircraft from {place}',
          'A dawn patrol flying from {place}','A scouting flight staged through {place}']},
 {'key':'intercept','fidelity':(.34,.78),'reach':999,'needs':None,
  'tells':('destination','strength','buildup','intent'),
  'lead':['Signals intelligence','A partial radio intercept','Direction-finding stations|p',
          'Our cryptographers|p','A decrypted fragment']},
 {'key':'merchant','fidelity':(.36,.68),'reach':140,'needs':'water',
  'tells':('position','destination','buildup'),
  'lead':['A neutral merchant captain','The master of a tramp steamer',
          'A freighter crew paid off at {place}','A neutral skipper trading through {place}']},
 {'key':'prisoner','fidelity':(.44,.84),'reach':999,'needs':None,
  'tells':('destination','buildup','intent','strength'),
  'lead':['A prisoner under interrogation','A survivor pulled from the water',
          'A captured sailor','Papers taken from a sunken ship|p']},
 {'key':'harbour','fidelity':(.32,.62),'reach':999,'needs':None,
  'tells':('buildup','intent','destination'),
  'lead':['Harbour gossip at {place}','Dockside talk on {place}',
          'A chandler on {place}','Waterfront rumour out of {place}']},
]

CONFIDENCE = [(.70,'Reliable'),(.46,'Fair'),(.0,'Doubtful')]

HEDGE = {
 'Reliable':['The report is firsthand and consistent.','The source has been right before.',
             'Timings and bearings agree with our own plot.','We judge this sound.'],
 'Fair':['Some of the detail may be garbled.','Treat the particulars with care.',
         'The outline is probably right; the specifics less so.',
         'Worth plotting, not worth betting the fleet on.'],
 'Doubtful':['The account is secondhand at best.','Much of this may be invention.',
             'We pass it on without endorsing it.','Thin stuff, but it is what we have.'],
}

STRENGTH_WORDS = [(1,'a single ship'),(2,'a pair of ships'),(3,'three ships'),
                  (4,'four ships'),(5,'five ships'),(6,'six ships'),(8,'seven or eight ships'),
                  (99,'a sizeable force')]

HEADINGS = [(0,'east'),(45,'south-east'),(90,'south'),(135,'south-west'),
            (180,'west'),(225,'north-west'),(270,'north'),(315,'north-east')]


def strength_phrase(count):
    for limit, words in STRENGTH_WORDS:
        if count <= limit:
            return words
    return 'a sizeable force'


def heading_phrase(dx, dy):
    angle = math.degrees(math.atan2(dy, dx)) % 360
    best = min(HEADINGS, key=lambda h: abs((angle-h[0]+180) % 360-180))
    return best[1]


def subject_tag(subject):
    """A stable, JSON-safe label for what a report is about."""
    if subject['kind'] == 'force':
        return f"force:{subject['formation']}"
    return f"base:{subject['island'].id}"


def tidy_sentences(parts):
    """Join fragments into prose: one space, one full stop, no doubles."""
    out = []
    for part in parts:
        text = ' '.join(str(part).split())
        if not text:
            continue
        if not text.endswith(('.', '!', '?')):
            text += '.'
        out.append(text)
    return ' '.join(out)


def when_phrase(hours):
    if hours < 14:
        return 'within the day'
    if hours < 34:
        return 'inside a day or so'
    if hours < 80:
        return 'in two or three days'
    if hours < 160:
        return 'within the week'
    return 'at some point soon'


class Rumours:
    """Generates and holds the intelligence picture. Never touches the plot."""

    def init_rumours(self):
        self.rumours = []
        self.rumour_at = 900.0
        self.rumour_notice = None

    # ------------------------------------------------------------------ cycle

    def tick_rumours(self):
        if self.time < self.rumour_at:
            return
        # Deliberately sparse: a whisper every day or two, not a feed.
        self.rumour_at = self.time+self.rng.uniform(1150, 3100)
        report = self.compose_rumour()
        if report is None:
            return
        self.rumours.append(report)
        del self.rumours[:-60]
        self.rumour_notice = report['id']
        self.chronicle.rumour(self, report)

    # ------------------------------------------------------------- composition

    def rumour_subjects(self):
        """Things actually going on that somebody might have noticed."""
        from simulation import Ship
        subjects = []
        for f in self.formations:
            if f.side != 'Red':
                continue
            units = [u for u in self.members(f) if isinstance(u, Ship) and u.alive]
            if not units:
                continue
            x = sum(u.x for u in units)/len(units)
            y = sum(u.y for u in units)/len(units)
            subjects.append({'kind':'force','formation':f.id,'units':units,'x':x,'y':y,'force':f})
        for i in self.islands:
            if i.side != 'Red':
                continue
            queued = [q for q in self.build_queue if q['base'] == i.id]
            if queued or i.garrison > 60:
                subjects.append({'kind':'base','island':i,'x':i.x,'y':i.y,'queued':queued})
        return subjects

    def rumour_origin(self, source, subject):
        """Where the report comes from, and the place name to hang it on."""
        need = source['needs']
        if need == 'island':
            places = [l for l in self.board.land if l['r'] >= 8
                      and math.dist((l['x'], l['y']), (subject['x'], subject['y'])) < source['reach']]
            if not places:
                return None
            return self.rng.choice(places)['name'].replace(' Island', '').replace(' Islet', '')
        if need == 'base':
            ours = [i for i in self.islands if self.mine(i.side)
                    and math.dist((i.x, i.y), (subject['x'], subject['y'])) < source['reach']]
            if not ours:
                return None
            return self.rng.choice(ours).name
        if need == 'ship':
            ours = [s for s in self.ships if self.mine(s.side) and s.alive and not s.convoy
                    and math.dist((s.x, s.y), (subject['x'], subject['y'])) < source['reach']]
            if not ours:
                return None
            return self.rng.choice(ours).name
        if need == 'water':
            if math.dist((subject['x'], subject['y']), (0, 0)) < 0:
                return None
            return self.board.battle_place(subject['x'], subject['y']).split(' ', 1)[-1]
        ours = [i for i in self.islands if self.mine(i.side)]
        return self.rng.choice(ours).name if ours else 'the fleet anchorage'

    def compose_rumour(self):
        subjects = self.rumour_subjects()
        if not subjects:
            return None
        # Favour ships at sea over dockyard gossip, and avoid dwelling on
        # whatever we talked about last time.
        recent = [r.get('about') for r in self.rumours[-4:]]
        weights = []
        for s in subjects:
            tag = subject_tag(s)
            weight = 3.0 if s['kind'] == 'force' else 1.0
            weight /= 1+2.5*recent.count(tag)
            weights.append(weight)
        subject = self.rng.choices(subjects, weights=weights)[0]
        stale = None
        # Now and then the report is real but out of date: the force was there,
        # and is not any more. Outright invention is rarer still.
        if self.rng.random() < .10 and subject['kind'] == 'force':
            drift = self.rng.uniform(40, 110)
            angle = self.rng.uniform(0, math.tau)
            stale = [subject['x']-math.cos(angle)*drift, subject['y']-math.sin(angle)*drift]
        want = 'buildup' if subject['kind'] == 'base' else 'position'
        options = [s for s in SOURCES if want in s['tells']]
        if subject['kind'] == 'force':
            # Someone who only hears things can still pass on an intention.
            options += [s for s in SOURCES
                        if 'position' not in s['tells'] and {'destination','intent'} & set(s['tells'])]
        self.rng.shuffle(options)
        for source in options:
            place = self.rumour_origin(source, subject)
            if place is None:
                continue
            return self.write_rumour(source, place, subject, stale)
        return None

    def write_rumour(self, source, place, subject, stale):
        fidelity = self.rng.uniform(*source['fidelity'])
        grade = next(word for floor, word in CONFIDENCE if fidelity >= floor)
        template = self.rng.choice(source['lead'])
        plural = template.endswith('|p')
        lead = template.removesuffix('|p').format(place=place, ship=place)
        self._plural = plural
        self._home = place
        about=subject_tag(subject)
        report = {'id': self.ident(), 'time': round(self.time, 1), 'source': source['key'],
                  'confidence': grade, 'position': None, 'spread': 0.0,
                  'strength': None, 'destination': None, 'read': False,
                  'formation': subject.get('formation'), 'stale': bool(stale),
                  'about': about}
        if subject['kind'] == 'base':
            said = self.rumour_buildup(source, subject, fidelity, report)
        elif 'position' in source['tells']:
            said = self.rumour_force(source, subject, fidelity, report, stale)
        else:
            said = self.rumour_intent(source, subject, fidelity, report)
        if not said:
            return None
        report['headline'] = lead
        report['text'] = tidy_sentences([lead+' '+said[0]]+said[1:]+[self.rng.choice(HEDGE[grade])])
        report['truth'] = self.rumour_truth(subject)
        return report

    def verb(self, stem):
        """Agree with the source: 'Villagers report' but 'A trader reports'."""
        if getattr(self, '_plural', False):
            return stem
        return stem+('es' if stem.endswith(('s', 'sh', 'ch')) else 's')

    def rumour_intent(self, source, subject, fidelity, report):
        """A report about what the enemy means to do, with no position attached."""
        force = subject.get('force')
        units = subject['units']
        said = self.rumour_destination(force, fidelity, report, units) if force is not None else ''
        if not said:
            heavy = sum(1 for u in units if u.kind in ('BB','CA'))
            said = self.rng.choice([
                f'{self.verb("speak")} of a squadron being assembled',
                f'{self.verb("mention")} ships gathering for an operation',
                'refers to orders being issued to a task force'])
            if heavy and self.rng.random() < fidelity:
                said += ', heavy ships among them'
            return [said]
        opener = self.rng.choice([
            f'{"have" if self._plural else "has"} it that a force is at sea.',
            f'{self.verb("speak")} of a force now at sea.',
            f'{self.verb("report")} a squadron under way.'])
        return [opener, said]

    def rumour_force(self, source, subject, fidelity, report, stale):
        units = subject['units']
        where = stale or [subject['x'], subject['y']]
        # Position wanders in proportion to how poor the source is.
        error = (1-fidelity)*62
        angle = self.rng.uniform(0, math.tau)
        # Never dead accurate: even a good report puts them a little off.
        slip = error*(.35+.65*self.rng.random())
        spot = [max(4, min(956, where[0]+math.cos(angle)*slip)),
                max(4, min(636, where[1]+math.sin(angle)*slip))]
        report['position'] = [round(spot[0], 1), round(spot[1], 1)]
        report['spread'] = round(max(10.0, error), 1)
        place = self.board.battle_place(spot[0], spot[1])
        # Don't have the source report water it is already standing in.
        if self._home and self._home.lower() in place.lower():
            said = [f'{self.verb("report")} warships in these waters']
        else:
            said = [f'{self.verb("report")} warships {place}']
        if 'strength' in source['tells'] and self.rng.random() < .3+fidelity*.6:
            miscount = round(self.rng.gauss(0, .6+(1-fidelity)*3.4))
            claimed = max(1, len(units)+miscount)
            report['strength'] = claimed
            said.append(f'— {strength_phrase(claimed)}')
            heavy = sum(1 for u in units if u.kind in ('BB', 'CA'))
            if heavy and self.rng.random() < fidelity:
                said.append('including heavy units' if heavy > 1 else 'with a heavy ship among them')
            elif self.rng.random() < .25:
                said.append('all of them light, by the description')
        extra = [' '.join(said)]
        force = subject.get('force')
        if 'heading' in source['tells'] and self.rng.random() < fidelity*.9:
            leader = units[0]
            if leader.destination:
                dx = leader.destination[0]-leader.x; dy = leader.destination[1]-leader.y
                if abs(dx)+abs(dy) > 1:
                    way = heading_phrase(dx, dy)
                    if self.rng.random() > fidelity:
                        way = self.rng.choice([w for _, w in HEADINGS if w != way])
                    extra.append(f'They were steering {way}.')
        if 'destination' in source['tells'] and force is not None and self.rng.random() < fidelity*.8:
            extra.append(self.rumour_destination(force, fidelity, report, units))
        if stale:
            extra.append(self.rng.choice(
                ['The sighting is several days old.','The report took a long while to reach us.',
                 'It is not clear how fresh this is.']))
        return [e for e in extra if e]

    def rumour_destination(self, force, fidelity, report, units):
        target = self.entity(force.target) if force.target else None
        if target is None or not hasattr(target, 'name'):
            return ''
        truth = target
        if self.rng.random() > fidelity:
            # Wrong harbour, but a plausible one: somewhere near the real target.
            nearby = sorted((i for i in self.islands if i.id != target.id),
                            key=lambda i: math.dist((i.x, i.y), (target.x, target.y)))[:4]
            if nearby:
                truth = self.rng.choice(nearby)
        report['destination'] = truth.name
        speed = min((u.speed for u in units), default=18)
        hours = math.dist((units[0].x, units[0].y), (truth.x, truth.y))/max(6, speed)
        hours *= self.rng.uniform(.6, 1.7)
        return self.rng.choice([
            f'They are said to be making for {truth.name}, {when_phrase(hours)}.',
            f'The intention is apparently {truth.name}.',
            f'{truth.name} is named as the objective, {when_phrase(hours)}.',
            f'Talk is of a move against {truth.name}.'])

    def rumour_buildup(self, source, subject, fidelity, report):
        island = subject['island']
        report['position'] = [round(island.x, 1), round(island.y, 1)]
        report['spread'] = round(max(8.0, (1-fidelity)*30), 1)
        report['destination'] = island.name
        queued = subject['queued']
        lines = []
        if queued and self.rng.random() < .3+fidelity*.6:
            from simulation import SPECS, item_name
            item = self.rng.choice(queued)['item']
            if self.rng.random() > fidelity:
                item = self.rng.choice(list(SPECS))
            named = SPECS[item][0] if item in SPECS else item_name(item)
            lines.append(self.rng.choice([
                f'{self.verb("say")} a {named.lower()} is on the slip at {island.name}',
                f'{self.verb("report")} work on a {named.lower()} at {island.name}',
                f'{"have" if self._plural else "has"} it that '
                f'{island.name} is fitting out a {named.lower()}']))
        else:
            claimed = max(10, int(island.garrison*self.rng.uniform(.6, 1.5)))
            lines.append(self.rng.choice([
                f'{self.verb("describe")} the garrison at {island.name} as around {claimed//10*10} strong',
                f'{self.verb("report")} troops moving into {island.name}',
                f'{self.verb("say")} the defences at {island.name} are being worked on']))
        if self.rng.random() < fidelity*.5:
            lines.append(self.rng.choice([
                'Stores are said to be stacking up on the quay.',
                'Labour has been pressed from the villages.',
                'The harbour has been closed to local craft.']))
        return lines

    def rumour_truth(self, subject):
        """What was actually so, kept for the record rather than shown."""
        if subject['kind'] == 'base':
            island = subject['island']
            return {'kind':'base','name':island.name,'garrison':round(island.garrison),
                    'position':[round(island.x,1),round(island.y,1)],
                    'building':[q['item'] for q in subject['queued']]}
        force = subject['force']
        target = self.entity(force.target) if force.target else None
        return {'kind':'force','name':force.name,'ships':len(subject['units']),
                'position':[round(subject['x'],1),round(subject['y'],1)],
                'mission':force.mission,
                'destination':getattr(target,'name',None)}

    def rumour_age(self, report):
        return self.time-report['time']
