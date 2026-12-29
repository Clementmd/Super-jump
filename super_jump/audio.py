from array import array
import math

import pygame


def _make_tune(
    notes: tuple[int, ...],
    bass_notes: tuple[int, ...],
    beat_seconds: float,
    volume: float,
) -> pygame.mixer.Sound | None:
    mixer_settings = pygame.mixer.get_init()
    if not mixer_settings:
        return None

    sample_rate, _, channels = mixer_settings
    frames_per_beat = int(sample_rate * beat_seconds)
    samples = array("h")
    for step, note in enumerate(notes):
        frequency = 440 * 2 ** ((note - 69) / 12)
        bass_note = bass_notes[(step // 4) % len(bass_notes)]
        bass_frequency = 440 * 2 ** ((bass_note - 69) / 12)
        bar_start = (step // 4) * beat_seconds * 4
        for frame in range(frames_per_beat):
            time_in_note = frame / sample_rate
            time_in_bar = bar_start + time_in_note
            attack = min(1.0, time_in_note / 0.025)
            release = min(1.0, (beat_seconds - time_in_note) / 0.06)
            envelope = max(0.0, min(attack, release))
            melody = math.sin(math.tau * frequency * time_in_note)
            bass = math.sin(math.tau * bass_frequency * time_in_bar)
            value = int((melody * envelope * 0.18 + bass * 0.045) * 32767)
            samples.extend([value] * channels)

    sound = pygame.mixer.Sound(buffer=samples.tobytes())
    sound.set_volume(volume)
    return sound


def make_game_music() -> pygame.mixer.Sound | None:
    return _make_tune(
        notes=(
            67, 71, 74, 79, 74, 71, 69, 67,
            69, 72, 76, 79, 76, 72, 71, 74,
            67, 71, 74, 79, 81, 79, 76, 74,
        ),
        bass_notes=(43, 48, 45, 50, 43, 48),
        beat_seconds=0.28,
        volume=0.45,
    )


def make_victory_music() -> pygame.mixer.Sound | None:
    return _make_tune(
        notes=(72, 76, 79, 84, 79, 84, 88, 84, 86, 84, 79, 84),
        bass_notes=(48, 53, 55),
        beat_seconds=0.24,
        volume=0.55,
    )


def make_defeat_music() -> pygame.mixer.Sound | None:
    return _make_tune(
        notes=(69, 67, 64, 62, 57, 55, 52, 50),
        bass_notes=(45, 43),
        beat_seconds=0.34,
        volume=0.5,
    )


def make_enemy_defeat_sound() -> pygame.mixer.Sound | None:
    mixer_settings = pygame.mixer.get_init()
    if not mixer_settings:
        return None

    sample_rate, _, channels = mixer_settings
    duration = 0.2
    samples = array("h")
    phase = 0.0
    for frame in range(int(sample_rate * duration)):
        progress = frame / (sample_rate * duration)
        frequency = 980 - 480 * progress
        phase += math.tau * frequency / sample_rate
        envelope = min(1.0, progress * 18) * (1 - progress) ** 2
        value = int(
            (math.sin(phase) + 0.2 * math.sin(phase * 2))
            * envelope * 9000
        )
        samples.extend([value] * channels)

    sound = pygame.mixer.Sound(buffer=samples.tobytes())
    sound.set_volume(0.55)
    return sound


def make_damage_sound() -> pygame.mixer.Sound | None:
    mixer_settings = pygame.mixer.get_init()
    if not mixer_settings:
        return None

    sample_rate, _, channels = mixer_settings
    duration = 0.42
    samples = array("h")
    phase = 0.0
    harmonic_weights = tuple(
        math.exp(-0.5 * ((harmonic * 175 - center) / width) ** 2) * strength
        for harmonic in range(1, 17)
        for center, width, strength in ((750, 280, 1.0), (1250, 420, 0.65),
                                        (2450, 700, 0.3))
    )
    weights_by_harmonic = tuple(
        sum(harmonic_weights[index * 3:index * 3 + 3])
        for index in range(16)
    )
    normalization = sum(weights_by_harmonic)

    for frame in range(int(sample_rate * duration)):
        time = frame / sample_rate
        progress = time / duration
        frequency = 225 - 75 * progress + 4 * math.sin(math.tau * 5 * time)
        phase += math.tau * frequency / sample_rate
        envelope = min(1.0, time / 0.035) * min(1.0, (duration - time) / 0.12)
        voice = sum(
            math.sin(phase * harmonic) * weights_by_harmonic[harmonic - 1]
            for harmonic in range(1, 17)
        ) / normalization
        value = int(voice * envelope * 10500)
        samples.extend([value] * channels)

    sound = pygame.mixer.Sound(buffer=samples.tobytes())
    sound.set_volume(0.5)
    return sound


def make_coin_sound() -> pygame.mixer.Sound | None:
    if not pygame.mixer.get_init():
        return None
    rate = pygame.mixer.get_init()[0]
    length = int(rate * 0.09)
    samples = array("h")
    channels = pygame.mixer.get_init()[2]
    for i in range(length):
        t = i / rate
        fade = 1 - t / 0.09
        value = int(math.sin(math.tau * 880 * t) * 7000 * fade)
        samples.extend([value] * channels)
    return pygame.mixer.Sound(buffer=samples.tobytes())
