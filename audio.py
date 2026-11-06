"""What the war sounds like, generated rather than recorded.

Every sample here is synthesised with numpy at startup. Nothing is loaded
from disk and nothing is downloaded, which keeps the game a single folder
of source with no asset licensing attached to it.

The guns are the point, and the thing to get right about them is that you
are not standing next to them. Sound loses its high frequencies first over
distance — a few miles of air is a low-pass filter — so a heavy gun heard
from far off has no crack left in it at all. What arrives is a soft low
thud and then a long rolling tail as the sound comes back off the sea and
the weather, which is why distant gunfire sounds like thunder rather than
like a gunshot. That is what these are: filtered noise with a slow attack,
a long decay, and no top end.

The music is a slow four-note pad on a minor chord, pitched low and mixed
far enough down that it sits under the guns rather than beside them.
"""
import math

import numpy as np
import pygame as pg

RATE = 22050
CHANNELS = 2


def _envelope(n, attack, decay, power=2.0, rate=RATE):
    """Attack then exponential decay, as a multiplier over n samples."""
    out = np.ones(n, dtype=np.float32)
    rise = max(1, int(attack*rate))
    out[:rise] = np.linspace(0.0, 1.0, rise, dtype=np.float32)**.6
    fall = np.linspace(0.0, 1.0, max(1, n-rise), dtype=np.float32)
    out[rise:] = np.exp(-fall*decay)**power
    return out


def _lowpass(signal, cutoff, passes=1, rate=RATE):
    """Roll off everything above a cutoff. This is what distance does.

    Done on the spectrum rather than by walking a recursive filter down
    the samples: the shape wanted is a gentle slope with no resonance,
    `passes` sets how steep it is, and an FFT gets there in milliseconds
    where a per-sample Python loop over a minute of audio takes seconds.
    """
    spectrum = np.fft.rfft(signal)
    freqs = np.fft.rfftfreq(len(signal), 1.0/rate)
    with np.errstate(divide='ignore'):
        slope = 1.0/(1.0+(freqs/max(1.0, cutoff))**2)**(passes/2.0)
    return np.fft.irfft(spectrum*slope, n=len(signal)).astype(np.float32)


def _stereo(mono, pan=0.0):
    """Lay a mono signal across two channels. −1 is hard left."""
    left = mono*math.sqrt(max(0.0, min(1.0, (1.0-pan)/2)))*1.4
    right = mono*math.sqrt(max(0.0, min(1.0, (1.0+pan)/2)))*1.4
    peak = max(1e-6, float(np.max(np.abs(np.stack([left, right])))))
    both = np.stack([left, right], axis=1)/peak
    return np.ascontiguousarray((both*22000).astype(np.int16))


class Audio:
    """Mixin on App: synthesised gunfire and a quiet pad under it."""

    # How far a gun can be heard, in nautical miles. Beyond this the
    # report is simply not played; near this it is a whisper.
    EARSHOT = 150.0

    def init_audio(self):
        self.sound_on = True
        self.music_on = True
        self.audio_ok = False
        self.music_playing = False
        self._bank = {}
        self._music = None
        self._heard_to = 0.0
        self._last_report = -99.0
        self.rate = RATE
        try:
            # pygame.init() will already have opened the mixer at its own
            # default. Shut it and reopen at ours, then believe whatever
            # the device actually gave us — handing a 22 kHz sample to a
            # 44 kHz mixer plays every gun at double speed, which turns
            # distant thunder into a slammed door.
            if pg.mixer.get_init():
                pg.mixer.quit()
            pg.mixer.init(RATE, -16, CHANNELS, 512)
            opened = pg.mixer.get_init()
            if opened:
                self.rate = opened[0]
            pg.mixer.set_num_channels(16)
            # One channel kept for the pad so gunfire can never steal it.
            pg.mixer.set_reserved(1)
            self._music_channel = pg.mixer.Channel(0)
            self.audio_ok = True
        except pg.error:
            # No audio device — a headless test run, or a machine with the
            # sound turned off. Everything below becomes a no-op.
            return
        self._build_bank()

    # -- the samples -------------------------------------------------------

    def _build_bank(self):
        rng = np.random.default_rng(7)
        self._bank['gun'] = [self._distant_gun(rng, far=True) for _ in range(5)]
        self._bank['near'] = [self._distant_gun(rng, far=False) for _ in range(4)]
        self._bank['shore'] = [self._distant_gun(rng, far=True, shore=True)
                               for _ in range(3)]
        self._bank['hit'] = [self._burst(rng) for _ in range(3)]

    # The rolling return: how late each echo of the report arrives, how
    # loud it still is, and how much more of its top end the extra miles
    # of travel have taken off it. This is the whole difference between a
    # bang and thunder — a single filtered thump is still a thump, however
    # dull you make it, because what the ear reads as thunder is one sound
    # arriving many times over a couple of seconds as it comes back off
    # the sea and the cloud base.
    ROLL = ((.00, 1.00, 1.00), (.16, .72, .80), (.38, .58, .62),
            (.69, .44, .50), (1.08, .30, .40), (1.55, .19, .32),
            (2.10, .11, .26))

    def _distant_gun(self, rng, far=True, shore=False):
        """One heavy report, heard across several miles of open water.

        Built from noise rather than from a tone: a gun is not pitched.
        The character is in three things — a cutoff low enough that there
        is no crack left, an attack slow enough to swell rather than hit,
        and a train of echoes long enough to roll.
        """
        rate = self.rate
        length = 4.2 if far else 2.4
        n = int(length*rate)
        t = np.arange(n, dtype=np.float32)/rate
        # The body of the report. Everything above about eighty hertz has
        # been left behind on the way to us; what is left is weather.
        # Low, but not *only* low: filtered down to pure sub-bass a gun
        # stops sounding like thunder and starts sounding like a door
        # closing in another room, and on a laptop speaker it disappears
        # entirely. The rumble of real distant thunder lives around a
        # hundred to three hundred hertz, so that is what is kept.
        cut = 300.0 if far else 520.0
        noise = rng.standard_normal(n).astype(np.float32)
        seed = _lowpass(noise, cut, passes=3 if far else 2, rate=rate)
        # A long swell, not a strike. The attack is the single biggest
        # thing separating a boom from a bang.
        seed *= _envelope(n, .26 if far else .07, 2.4, 1.1, rate)
        mix = np.zeros(n, dtype=np.float32)
        for delay, level, dullness in self.ROLL:
            # Close to, there is barely a roll at all — the sound reaches
            # you once and is gone. Letting the full train through made
            # the near report swell more slowly than the far one, which
            # is backwards.
            if not far and delay > .4:
                break
            start = int(delay*rate)
            if start >= n:
                break
            echo = _lowpass(seed, max(70.0, cut*dullness), passes=2, rate=rate)
            mix[start:] += echo[:n-start]*(level if far else level*.45)
        # And a very low swell beneath the whole thing, which is the part
        # you feel rather than hear. It comes up with the body rather than
        # ahead of it, or the sound starts on a thump again — and it is
        # kept well down, because at any real level it swallows the whole
        # report: a twenty-hertz tone carries most of the energy in the
        # sample and most speakers cannot reproduce a note that low, so
        # the louder it is the *less* there is to hear.
        under = np.sin(2*math.pi*rng.uniform(30, 40)*t).astype(np.float32)
        under *= _envelope(n, .30, 2.8, 1.2, rate)*(.12 if far else .10)
        mix += under
        if shore:
            mix *= .8
        return pg.sndarray.make_sound(_stereo(mix, 0.0))

    def _burst(self, rng):
        """A torpedo or a magazine: shorter, deeper, with a thump in it."""
        rate = self.rate
        n = int(2.0*rate)
        noise = rng.standard_normal(n).astype(np.float32)
        body = _lowpass(noise, 110.0, passes=5, rate=rate)
        body *= _envelope(n, .02, 4.0, 1.4, rate)
        t = np.arange(n, dtype=np.float32)/rate
        # A falling tone gives the sense of something large letting go.
        thump = np.sin(2*math.pi*(42*np.exp(-t*1.6))*t).astype(np.float32)
        thump *= _envelope(n, .01, 5.0, 1.2, rate)
        return pg.sndarray.make_sound(_stereo(body+thump*.9, 0.0))

    def _build_music(self):
        """A slow pad: four voices on a minor chord, drifting.

        Deliberately dull. It is background, and background that asks to
        be listened to is background that gets switched off.
        """
        rate = self.rate
        length = 44.0
        n = int(length*rate)
        t = np.arange(n, dtype=np.float32)/rate
        # D minor, low, with the fifth and the octave above it.
        voices = [(73.42, .55), (87.31, .40), (110.0, .34), (146.83, .22)]
        pad = np.zeros(n, dtype=np.float32)
        for freq, level in voices:
            # Two detuned partials per voice so it breathes rather than
            # sitting still.
            for offset in (-.08, .08):
                phase = 2*math.pi*(freq+offset)*t
                swell = .6+.4*np.sin(2*math.pi*t/length*(1+voices.index((freq, level))))
                pad += np.sin(phase).astype(np.float32)*level*swell*.5
        pad = _lowpass(pad, 520.0, passes=2, rate=rate)
        # Fade the ends into each other so the loop does not click.
        edge = int(3.0*rate)
        pad[:edge] *= np.linspace(0, 1, edge, dtype=np.float32)
        pad[-edge:] *= np.linspace(1, 0, edge, dtype=np.float32)
        return pg.sndarray.make_sound(_stereo(pad, 0.0))

    # -- playing it --------------------------------------------------------

    def toggle_sound(self):
        self.sound_on = not self.sound_on
        self.message(f'Sound effects {"on" if self.sound_on else "off"}.')

    def toggle_music(self):
        self.music_on = not self.music_on
        self.message(f'Music {"on" if self.music_on else "off"}.')
        self.update_music()

    def update_music(self):
        if not self.audio_ok:
            return
        if not self.music_on:
            if self.music_playing:
                self._music_channel.fadeout(900)
                self.music_playing = False
            return
        if self.music_playing:
            return
        if self._music is None:
            self._music = self._build_music()
        self._music.set_volume(.18)
        self._music_channel.play(self._music, loops=-1, fade_ms=2500)
        self.music_playing = True

    def audible(self, x, y):
        """How loud something at this spot is, and which ear it is in.

        Loudness falls off with distance from the middle of the chart you
        are looking at, so zooming out over the whole sector turns a
        battle at the far end into a mutter on the horizon.
        """
        centre = self.screen_to_world(self.map.center)
        gap = math.dist([x, y], centre)
        if gap > self.EARSHOT:
            return 0.0, 0.0
        level = max(0.0, 1.0-(gap/self.EARSHOT))**1.9
        span = max(1.0, self.EARSHOT*.55)
        return level, max(-1.0, min(1.0, (x-centre[0])/span))

    def play(self, name, x, y, gain=1.0):
        if not (self.audio_ok and self.sound_on):
            return
        bank = self._bank.get(name)
        if not bank:
            return
        level, pan = self.audible(x, y)
        if level <= .02:
            return
        sound = bank[self._pick % len(bank)]
        self._pick += 1
        channel = pg.mixer.find_channel()
        if channel is None:
            return
        full = min(1.0, level*gain)
        # Panning is done on the channel rather than baked into the
        # sample, so one recording serves every bearing.
        channel.set_volume(full*math.sqrt(max(0.0, (1-pan)/2))*1.4,
                           full*math.sqrt(max(0.0, (1+pan)/2))*1.4)
        channel.play(sound)

    _pick = 0

    # How many reports may sound in one frame. A fleet action fires dozens
    # of salvos a minute and playing all of them is a wall of noise; a few
    # overlapping reports already read as a battle.
    MOST_AT_ONCE = 3
    # And how close together two reports may be, in seconds of real time.
    APART = .11

    def hear_the_war(self):
        """Turn this tick's gunflashes into sound.

        Driven off the same effects list the chart draws from, and
        filtered the same way: you hear what one of your own ships can
        see, which is the only thing you would hear.
        """
        if not (self.audio_ok and self.sound_on):
            self._heard_to = self.world.time
            return
        fresh = [e for e in self.world.effects if e[4] > self._heard_to]
        self._heard_to = self.world.time
        if not fresh:
            return
        now = pg.time.get_ticks()/1000.0
        if now-self._last_report < self.APART:
            return
        observers = [(s.x, s.y, 24) for s in self.world.ships
                     if self.world.mine(s.side) and s.alive]
        observers += [(p.x, p.y, 26) for p in self.world.planes
                      if self.world.mine(p.side) and p.airborne]
        if not observers:
            return
        played = 0
        for effect in fresh:
            if played >= self.MOST_AT_ONCE:
                break
            x1, y1, x2, y2, when, kind = effect[:6]
            if not any(math.hypot(ox-x2, oy-y2) < r for ox, oy, r in observers):
                continue
            if kind == 'gun':
                # Close enough to the middle of the chart to have some
                # crack left in it, or far enough to be pure rumble.
                level, _ = self.audible(x1, y1)
                self.play('near' if level > .72 else 'gun', x1, y1, .85)
            elif kind == 'shore':
                self.play('shore', x1, y1, .9)
            elif kind == 'hit':
                self.play('hit', x2, y2, 1.0)
            else:
                continue
            played += 1
        if played:
            self._last_report = now
