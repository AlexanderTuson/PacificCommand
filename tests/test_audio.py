"""The guns you hear, and the pad under them.

Everything is synthesised at startup, so these tests check the synthesis
produces sound of the right length and shape, that distance makes it
quieter, and that both switches actually switch something off. They must
also pass on a machine with no audio device at all, which is the normal
case on a test runner — the whole thing degrades to silence rather than
refusing to start.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
import numpy as np
import pygame as pg
import audio
from main import App
from simulation import World, DAY


class SynthesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.a = type('Bench', (audio.Audio,), {'message': lambda self, m: None})()
        cls.a.init_audio()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def test_it_comes_up_or_stands_down_quietly(self):
        self.assertIn(self.a.audio_ok, (True, False))
        if not self.a.audio_ok:
            self.skipTest('no audio device on this machine')

    def test_every_sample_is_the_length_it_asked_for(self):
        if not self.a.audio_ok:
            self.skipTest('no audio device')
        # The mixer may already be open at its own rate when we arrive; if
        # we do not adopt the rate it actually gave us, every gun plays at
        # double speed and the thunder becomes a slammed door.
        for name, want in (('gun', 4.2), ('near', 2.4), ('shore', 4.2), ('hit', 2.0)):
            for sound in self.a._bank[name]:
                with self.subTest(name):
                    self.assertAlmostEqual(sound.get_length(), want, delta=.15)

    def shape(self, sound):
        """Spectral centroid, attack time and audible length."""
        data = pg.sndarray.array(sound).astype(np.float64)
        mono = data.mean(axis=1) if data.ndim > 1 else data
        power = np.abs(np.fft.rfft(mono))**2
        freqs = np.fft.rfftfreq(len(mono), 1.0/self.a.rate)
        centroid = float((freqs*power).sum()/max(1e-9, power.sum()))
        env = np.abs(mono)
        loud = np.where(env > env.max()*.1)[0]
        return (centroid, float(env.argmax())/self.a.rate,
                float(loud[-1]-loud[0])/self.a.rate)

    def test_a_distant_gun_is_thunder_and_not_a_bang(self):
        """Three things make the difference, and all three are checked.

        A bang is a fast attack, a short sound and a bright one. Thunder
        swells, rolls for seconds as the report comes back off the sea
        and the cloud base, and has had its top end eaten by the miles of
        air in between.
        """
        if not self.a.audio_ok:
            self.skipTest('no audio device')
        centroid, attack, roll = self.shape(self.a._bank['gun'][0])
        self.assertGreater(attack, .20, 'it hits instead of swelling')
        self.assertGreater(roll, 2.5, 'it stops instead of rolling')
        self.assertLess(centroid, 110, 'it is too bright to be far away')

    def test_but_it_is_not_pure_sub_bass_either(self):
        """Filtered to nothing but the bottom octave it stops being a gun.

        A twenty-hertz tone carries almost all the energy in a sample and
        almost no speaker can reproduce it, so overdoing the low end
        makes the report quieter rather than deeper. There has to be real
        rumble in the band a laptop can actually produce.
        """
        if not self.a.audio_ok:
            self.skipTest('no audio device')
        data = pg.sndarray.array(self.a._bank['gun'][0]).astype(np.float64)
        mono = data.mean(axis=1)
        power = np.abs(np.fft.rfft(mono))**2
        freqs = np.fft.rfftfreq(len(mono), 1.0/self.a.rate)
        rumble = power[(freqs >= 60) & (freqs < 300)].sum()/max(1e-9, power.sum())
        self.assertGreater(rumble, .25, 'nothing left in the audible rumble band')

    def test_the_near_report_is_sharper_than_the_far_one(self):
        if not self.a.audio_ok:
            self.skipTest('no audio device')
        far = self.shape(self.a._bank['gun'][0])
        near = self.shape(self.a._bank['near'][0])
        self.assertGreater(near[0], far[0], 'distance should dull it, not sharpen it')
        self.assertLess(near[1], far[1], 'the close gun should hit sooner')
        self.assertLess(near[2], far[2], 'the close gun should not roll longer')

    def test_the_samples_are_not_silence(self):
        if not self.a.audio_ok:
            self.skipTest('no audio device')
        for name, bank in self.a._bank.items():
            for sound in bank:
                peak = np.abs(pg.sndarray.array(sound)).max()
                with self.subTest(name):
                    self.assertGreater(peak, 3000, 'sample is inaudible')

    def test_the_pad_loops_without_a_click(self):
        if not self.a.audio_ok:
            self.skipTest('no audio device')
        data = pg.sndarray.array(self.a._build_music()).astype(np.float64)
        head = np.abs(data[:200]).max()
        tail = np.abs(data[-200:]).max()
        peak = np.abs(data).max()
        self.assertLess(head, peak*.05, 'the loop starts with a jump')
        self.assertLess(tail, peak*.05, 'the loop ends with a jump')


class InGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = App()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        a = self.app
        a.screen = pg.display.set_mode((1440, 900))
        a.world = World(77, 13, 15)
        a.init_panels(); a.init_command_ui(); a.init_fleet_screen(); a.init_audio()
        a.help = False; a.mode = 'Select'; a.selected = []
        a.reset_view(); a.layout()
        self.played = []
        a.play = lambda name, x, y, gain=1.0: self.played.append((name, x, y, gain))

    def test_both_switches_turn_something_off(self):
        a = self.app
        self.assertTrue(a.sound_on)
        a.toggle_sound()
        self.assertFalse(a.sound_on)
        a.toggle_sound()
        self.assertTrue(a.sound_on)
        a.toggle_music()
        self.assertFalse(a.music_on)
        self.assertFalse(a.music_playing)

    def test_gunfire_is_heard(self):
        a = self.app
        blue = next(s for s in a.world.ships if s.side == 'Blue' and not s.convoy)
        a.world.effects.append([blue.x, blue.y, blue.x+1, blue.y, a.world.time+1, 'gun'])
        a._heard_to = a.world.time
        a.world.time += 2
        a.hear_the_war()
        self.assertTrue(self.played, 'a gun fired within sight and made no sound')
        self.assertEqual(self.played[0][0] in ('gun', 'near'), True)

    def test_silence_when_the_switch_is_off(self):
        a = self.app
        a.sound_on = False
        blue = next(s for s in a.world.ships if s.side == 'Blue' and not s.convoy)
        a.world.effects.append([blue.x, blue.y, blue.x+1, blue.y, a.world.time+1, 'gun'])
        a._heard_to = a.world.time
        a.world.time += 2
        a.hear_the_war()
        self.assertFalse(self.played)

    def test_a_broadside_does_not_become_a_wall_of_noise(self):
        a = self.app
        blue = next(s for s in a.world.ships if s.side == 'Blue' and not s.convoy)
        for _ in range(20):
            a.world.effects.append([blue.x, blue.y, blue.x+1, blue.y,
                                    a.world.time+1, 'gun'])
        a._heard_to = a.world.time
        a.world.time += 2
        a.hear_the_war()
        self.assertLessEqual(len(self.played), a.MOST_AT_ONCE)

    def test_nothing_is_heard_from_beyond_the_horizon(self):
        """You hear what one of your own ships can see, and no further."""
        a = self.app
        far = [9000.0, 9000.0]
        a.world.effects.append([far[0], far[1], far[0], far[1], a.world.time+1, 'gun'])
        a._heard_to = a.world.time
        a.world.time += 2
        a.hear_the_war()
        self.assertFalse(self.played)

    def test_distance_makes_it_quieter(self):
        a = self.app
        centre = a.screen_to_world(a.map.center)
        near, _ = a.audible(centre[0], centre[1])
        mid, _ = a.audible(centre[0]+a.EARSHOT*.5, centre[1])
        gone, _ = a.audible(centre[0]+a.EARSHOT*2, centre[1])
        self.assertAlmostEqual(near, 1.0, places=2)
        self.assertLess(mid, near)
        self.assertEqual(gone, 0.0)

    def test_it_pans_to_the_side_it_happened_on(self):
        a = self.app
        centre = a.screen_to_world(a.map.center)
        _, left = a.audible(centre[0]-a.EARSHOT*.4, centre[1])
        _, right = a.audible(centre[0]+a.EARSHOT*.4, centre[1])
        self.assertLess(left, 0)
        self.assertGreater(right, 0)

    def test_the_switches_are_on_the_chart_bar(self):
        a = self.app
        a.render()
        self.assertTrue(a.buttons)
        # Both controls must sit inside the window at every supported size.
        for size in ((1920, 1032), (1440, 900), (1180, 800)):
            a.screen = pg.display.set_mode(size); a.layout(); a.render()
            for rect, _ in a.buttons:
                with self.subTest(size=size):
                    self.assertLessEqual(rect.right, a.w)

    def test_a_running_campaign_makes_sound_without_raising(self):
        a = self.app
        a.world.step(DAY)
        a.hear_the_war()
        a.update_music()
        a.render()


if __name__ == '__main__':
    unittest.main()
