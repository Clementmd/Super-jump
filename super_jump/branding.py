import pygame

from .config import GOLD, RED
from .entities import Player


def create_window_icon() -> pygame.Surface:
    icon = pygame.Surface((96, 96), pygame.SRCALPHA)
    pygame.draw.rect(icon, (12, 24, 48), (0, 0, 96, 96), border_radius=19)
    pygame.draw.rect(icon, (59, 130, 246), (4, 4, 88, 88), border_radius=16)
    pygame.draw.ellipse(icon, (34, 197, 94), (-12, 70, 120, 45))

    pygame.draw.rect(icon, (250, 204, 21), (9, 7, 78, 34), border_radius=9)
    pygame.draw.rect(icon, (12, 24, 48), (9, 7, 78, 34), 3, border_radius=9)
    font = pygame.font.SysFont("dejavusansmono", 12, bold=True)
    for label, y, color in (("SUPER", 10, RED), ("JUMP!", 24, GOLD)):
        text = font.render(label, True, color)
        position = text.get_rect(center=(48, y + 7))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            icon.blit(font.render(label, True, (12, 24, 48)),
                      position.move(dx, dy))
        icon.blit(text, position)

    Player(31, 48).draw(icon)
    return icon
