"""Earned names for newly completed warships, without consuming names on preview."""
import re


class NavalHonours:
    # Warship losses only: sinking cargo or shelling a town is not a fleet victory.
    HONOUR_WEIGHT = {'Battleship': 7, 'Heavy cruiser': 4, 'Light cruiser': 2, 'Destroyer': 1}

    def commemorative_candidates(self, side, kind):
        used = {h['source'] for h in self.naval_honours}
        candidates = []
        if kind == 'DD':
            for o in self.officers:
                source = f'officer:{o.id}'
                combat_death = o.note.lower().startswith(('killed by ', 'lost with '))
                veteran = len(o.battles) >= 2 and (o.kills >= 2 or o.damage >= 180
                           or (o.commendations and o.damage >= 60))
                exceptional = bool(o.battles) and (o.kills >= 3 or o.damage >= 300)
                if (o.side != side or o.status != 'Killed' or not combat_death
                        or not (veteran or exceptional) or source in used):
                    continue
                candidates.append({'source': source, 'side': side, 'type': 'officer',
                                   'name': o.surname, 'full_name': o.name, 'officer': o.id,
                                   'earned': o.history[-1]['time'] if o.history else self.time,
                                   'reason': f'In memory of {o.full}, killed in battle; '
                                             f'{len(o.battles)} actions, {o.kills} credited sinkings.'})
        if kind in ('CA', 'BB'):
            for b in self.battles:
                # An archived action can reopen during the existing merge window.
                # Wait until its result is settled before immortalizing a victory.
                if b.ended is None or self.time-b.ended < self.SAME_BATTLE_WINDOW:
                    continue
                if not b.result.startswith(side+' '):
                    continue
                location = re.sub(r'^Battle\s+(?:off|in)\s+(?:the\s+)?', '', b.name)
                location = re.sub(r'\s*[—–�-]\s*engagement\s+\d+.*$', '', location).strip()
                if not location:
                    continue
                source = f'battle:{side}:{location.casefold()}'
                if source in used:
                    continue
                enemy = self.principal_foe(side) or ''
                losses = {s: [v for v in b.losses if v['side']==s
                             and v['type'] in self.HONOUR_WEIGHT] for s in (side,enemy)}
                weight = {s: sum(self.HONOUR_WEIGHT[v['type']] for v in losses[s])
                          for s in (side,enemy)}
                damage = {side: 0.0, enemy: 0.0}
                for uid, initial in b.forces.items():
                    if initial['side'] not in damage or initial['type'] not in self.HONOUR_WEIGHT:
                        continue
                    final = b.final_states.get(str(uid), {})
                    damage[initial['side']] += max(0, initial['health']-final.get('health',initial['health']))
                decisive = (len(losses[enemy]) >= 2 and weight[enemy] >= 5
                            and weight[enemy] >= max(1,weight[side])*2.5
                            and damage[enemy] >= max(1,damage[side])*1.5)
                if not decisive:
                    continue
                if kind == 'BB' and (weight[enemy] < 9 or weight[side] > weight[enemy]*.25):
                    continue
                candidates.append({'source': source, 'side': side, 'type': 'battle',
                                   'name': location, 'battle': b.id, 'earned': b.ended,
                                   'reason': f'Named for the victory in {b.name}: '
                                             f'{len(losses[enemy])} enemy warships sunk, '
                                             f'{len(losses[side])} friendly warships lost.'})
        return sorted(candidates,key=lambda h:(h['earned'],h['source']))

    def commission_built_ship(self, side, kind, base, point):
        """Consume an honor only when a hull actually leaves the building queue."""
        candidates = self.commemorative_candidates(side,kind)
        honour = dict(candidates[0]) if candidates else None
        name = self.next_ship_name(side,kind)
        if honour:
            occupied = {s.name.casefold() for s in self.ships if s.side==side}
            occupied.update(v['name'].casefold() for v in self.losses if v['side']==side)
            name = honour['name']
            if name.casefold() in occupied and honour['type']=='officer':
                name = honour['full_name']
            root = name
            suffix = 2
            while name.casefold() in occupied:
                name = f'{root} {suffix}'
                suffix += 1
        ship = self.add_ship(name,kind,side,'Independent',*point,airwing=False,base=base)
        if honour:
            honour.update(ship=ship.id,ship_name=name,commissioned=self.time)
            self.naval_honours.append(honour)
            self.chronicle.dossier(ship)['namesake'] = dict(honour)
            self.chronicle.record(self.time,'ship_named_in_honour',**honour)
            if honour['type']=='officer':
                officer=next(o for o in self.officers if o.id==honour['officer'])
                officer.history.append({'time':self.time,'text':f'Destroyer {name} commissioned in their honour.'})
            if self.mine(side):
                self.note(f'{ship.spec[0]} {name} commissioned. {honour["reason"]}')
        return ship
