import copy
import json
import tempfile
import unittest
from pathlib import Path

from simulation import World
from officers import Officer
from operations import Battle


class NavalHonoursTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template=World(77,11,6)

    def setUp(self):
        self.w=copy.deepcopy(self.template)
        self.w.battles=[]
        self.w.time=3000
        self.w.ai_purchase_at=1e9

    def veteran(self,side='Blue',surname='Test Veteran'):
        o=Officer(90001,'Alex',surname,'Captain',side,status='Killed',kills=3,
                  damage=240,battles=['First battle','Second battle'],
                  note='Lost with Old Cruiser',history=[{'time':2000,'text':'Lost in battle.'}])
        self.w.officers.append(o)
        return o

    def victory(self,side='Blue',types=('Heavy cruiser','Heavy cruiser','Destroyer')):
        enemy='Red' if side=='Blue' else 'Blue'
        b=Battle(90002,'Battle in the Test Strait',500,300,1000,1100,ended=1150,
                 result=side+' tactical advantage')
        for n,kind in enumerate(types):
            key=str(91000+n)
            b.forces[key]={'name':key,'type':kind,'side':enemy,'health':100}
            b.final_states[key]={'health':0,'side':enemy,'status':'Lost'}
            b.losses.append({'id':int(key),'name':key,'type':kind,'side':enemy})
        b.forces['92000']={'name':'Victor','type':'Heavy cruiser','side':side,'health':115}
        b.final_states['92000']={'health':100,'side':side,'status':'Survived'}
        self.w.battles.append(b)
        return b

    def build(self,kind,side='Blue'):
        base=self.w.home_port(side)
        return self.w.commission_built_ship(side,kind,base,base.anchor)

    def test_next_completed_destroyer_honours_dead_veteran_once(self):
        o=self.veteran()
        self.assertEqual(self.build('DD').name,o.surname)
        self.assertNotEqual(self.build('DD').name,o.surname)
        self.assertEqual(len(self.w.naval_honours),1)
        self.assertIn('commissioned in their honour',o.history[-1]['text'])

    def test_living_retired_and_unproven_officers_are_ineligible(self):
        o=self.veteran()
        for status in ('Active','Retired','Rescued'):
            o.status=status
            self.assertEqual(self.w.commemorative_candidates('Blue','DD'),[])
        o.status='Killed';o.kills=0;o.damage=0;o.battles=['One battle']
        self.assertEqual(self.w.commemorative_candidates('Blue','DD'),[])

    def test_commendation_can_support_a_veterans_record(self):
        o=self.veteran();o.kills=0;o.damage=70;o.commendations=[{'note':'Saved the squadron'}]
        self.assertTrue(self.w.commemorative_candidates('Blue','DD'))

    def test_exceptional_single_action_can_earn_memorial(self):
        o=self.veteran();o.battles=['Last stand']
        self.assertTrue(self.w.commemorative_candidates('Blue','DD'))

    def test_other_classes_and_other_side_do_not_consume_memorial(self):
        o=self.veteran()
        self.assertNotEqual(self.build('CL').name,o.surname)
        self.assertNotEqual(self.build('DD','Red').name,o.surname)
        self.assertEqual(self.build('DD').name,o.surname)

    def test_name_preview_does_not_consume_honour(self):
        self.veteran()
        self.w.next_ship_name('Blue','DD')
        self.w.commemorative_candidates('Blue','DD')
        self.assertFalse(self.w.naval_honours)

    def test_existing_name_uses_officers_full_name(self):
        o=self.veteran();self.w.ships[0].name=o.surname;self.w.ships[0].side='Blue'
        self.assertEqual(self.build('DD').name,o.name)

    def test_decisive_victory_names_heavy_cruiser_and_records_citation(self):
        self.victory();ship=self.build('CA')
        self.assertEqual(ship.name,'Test Strait')
        self.assertIn('victory',self.w.chronicle.dossier(ship)['namesake']['reason'])
        self.assertNotEqual(self.build('BB').name,'Test Strait')

    def test_battleship_requires_greater_victory(self):
        self.victory(types=('Heavy cruiser','Light cruiser'))
        self.assertFalse(self.w.commemorative_candidates('Blue','BB'))
        self.assertTrue(self.w.commemorative_candidates('Blue','CA'))
        self.w.battles=[];self.victory()
        self.assertEqual(self.build('BB').name,'Test Strait')

    def test_raids_draws_and_costly_exchanges_do_not_earn_battle_names(self):
        b=self.victory(types=('Cargo transport','Cargo transport','Cargo transport'))
        self.assertFalse(self.w.commemorative_candidates('Blue','CA'))
        self.w.battles=[];b=self.victory();b.result='Indecisive engagement'
        self.assertFalse(self.w.commemorative_candidates('Blue','CA'))
        b.result='Blue tactical advantage'
        b.losses.append({'id':92000,'name':'Victor','side':'Blue','type':'Battleship'})
        self.assertFalse(self.w.commemorative_candidates('Blue','CA'))

    def test_reopened_and_unsettled_battles_wait(self):
        b=self.victory();b.ended=self.w.time-10
        self.assertFalse(self.w.commemorative_candidates('Blue','CA'))
        b.ended=None
        self.assertFalse(self.w.commemorative_candidates('Blue','CA'))

    def test_repeat_engagement_at_same_location_cannot_duplicate_honour(self):
        self.victory();self.build('CA')
        b=self.victory();b.id+=1;b.name+=' — engagement 2'
        self.assertFalse(self.w.commemorative_candidates('Blue','CA'))

    def test_enemy_nation_can_earn_same_honours(self):
        self.veteran('Red');self.victory('Red')
        self.assertEqual(self.build('DD','Red').name,'Test Veteran')
        self.assertEqual(self.build('CA','Red').name,'Test Strait')

    def test_paid_build_completion_consumes_memorial(self):
        o=self.veteran();base=self.w.home_port('Blue')
        self.w.money['Blue']=100000
        self.w.stock['Blue']={k:100000 for k in self.w.stock['Blue']}
        ok,_=self.w.purchase('Blue',base.id,'DD');self.assertTrue(ok)
        self.assertFalse(self.w.naval_honours)
        self.w.build_queue[-1]['finish']=self.w.time
        self.w.economy(0)
        self.assertEqual(self.w.naval_honours[0]['ship_name'],o.surname)

    def test_honours_survive_save_and_legacy_records_remain_eligible(self):
        self.veteran();ship=self.build('DD')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'save.json';self.w.save(p);loaded=World.load(p)
            self.assertEqual(loaded.naval_honours,self.w.naval_honours)
            self.assertEqual(loaded.chronicle.dossiers[ship.id]['namesake']['ship_name'],ship.name)
            self.assertFalse(loaded.commemorative_candidates('Blue','DD'))
            self.w=copy.deepcopy(self.template);self.veteran()
            self.w.save(p)
            data=json.loads(p.read_text());data.pop('naval_honours')
            p.write_text(json.dumps(data));loaded=World.load(p)
            self.assertEqual(loaded.naval_honours,[])
            self.assertTrue(loaded.commemorative_candidates('Blue','DD'))


if __name__=='__main__':unittest.main()
