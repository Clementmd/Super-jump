import math

import pygame


def make_chiptune() -> pygame.mixer.Sound | None:
    if not pygame.mixer.get_init():
        return None

    sample_rate = pygame.mixer.get_init()[0]
    melody = (
        523, 659, 784, 659, 587, 659, 784, 880,
        784, 659, 587, 523, 440, 523, 587, 659,
    )
    duration = 0.12
    frames = int(sample_rate * duration)
    samples = bytearray()

    for frequency in melody:
        for i in range(frames):
            t = i / sample_rate
            envelope = min(1.0, t * 12) * max(0.0, 1 - t / duration)
            square = 1.0 if math.sin(2 * math.pi * frequency * t) >= 0 else -1.0
            value = int(square * envelope * 9000)
            samples.extend((value & 0xFF, (value >> 8) & 0xFF))

    return pygame.mixer.Sound(buffer=samples)


def make_coin_sound() -> pygame.mixer.Sound | None:
    if not pygame.mixer.get_init():
        return None
    rate = pygame.mixer.get_init()[0]
    length = int(rate * 0.09)
    samples = bytearray()
    for i in range(length):
        t = i / rate
        fade = 1 - t / 0.09
        value = int(math.sin(2 * math.pi * 880 * t) * 7000 * fade)
        samples.extend((value & 0xFF, (value >> 8) & 0xFF))
    return pygame.mixer.Sound(buffer=samples)
