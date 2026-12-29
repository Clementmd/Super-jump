import math
import random

import pygame

from .config import BLACK, GOLD, RED, WHITE


class Player:
    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x, y, 34, 42)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.facing = 1
        self.anim_time = 0.0

    def respawn(self, spawn: tuple[int, int]) -> None:
        self.rect.topleft = spawn
        self.vx = 0
        self.vy = 0

    def update(
        self, dt: float, platforms: list[pygame.Rect] | None = None
    ) -> None:
        keys = pygame.key.get_pressed()
        move = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        target_vx = move * 230
        accel = 1300 if move else 1700
        if self.vx < target_vx:
            self.vx = min(target_vx, self.vx + accel * dt)
        elif self.vx > target_vx:
            self.vx = max(target_vx, self.vx - accel * dt)

        if move:
            self.facing = move
        self.anim_time += dt

        jump = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        if jump and self.on_ground:
            self.vy = -560
            self.on_ground = False

        self.vy = min(850, self.vy + 1500 * dt)
        self.move_axis(platforms, 0, self.vx * dt)
        self.move_axis(platforms, 1, self.vy * dt)

    def move_axis(self, platforms: list[pygame.Rect], axis: int, amount: float) -> None:
        if axis == 0:
            self.rect.x += amount
        else:
            self.rect.y += amount
            self.on_ground = False

        for platform in platforms or []:
            if not self.rect.colliderect(platform):
                continue
            if axis == 0:
                if amount > 0:
                    self.rect.right = platform.left
                elif amount < 0:
                    self.rect.left = platform.right
                self.vx = 0
            else:
                if amount > 0:
                    self.rect.bottom = platform.top
                    self.vy = 0
                    self.on_ground = True
                elif amount < 0:
                    self.rect.top = platform.bottom
                    self.vy = 0

    def draw(self, surface: pygame.Surface, invincible: bool = False) -> None:
        x, y = self.rect.topleft
        if invincible and int(pygame.time.get_ticks() / 70) % 2:
            pygame.draw.ellipse(surface, GOLD, (x - 7, y - 8, 48, 56), 3)

        # A tiny, overconfident adventurer with a feather in his cap.
        pygame.draw.polygon(surface, (35, 155, 110),
                            [(x + 8, y + 26), (x - 5, y + 39),
                             (x + 9, y + 37), (x + 15, y + 43)])
        pygame.draw.ellipse(surface, (245, 190, 120), (x + 5, y + 8, 25, 23))

        # Oversized eyes and lopsided grin.
        pygame.draw.ellipse(surface, WHITE, (x + 8, y + 10, 12, 12))
        pygame.draw.ellipse(surface, WHITE, (x + 19, y + 11, 10, 11))
        pygame.draw.circle(surface, BLACK, (x + 15 + self.facing, y + 16), 3)
        pygame.draw.circle(surface, BLACK, (x + 24 + self.facing, y + 16), 3)
        pygame.draw.ellipse(surface, (105, 45, 37), (x + 12, y + 23, 16, 8))
        pygame.draw.rect(surface, WHITE, (x + 17, y + 23, 5, 5))

        # Crooked red cap and one dramatic feather.
        pygame.draw.ellipse(surface, RED, (x + 2, y + 2, 31, 12))
        pygame.draw.rect(surface, (165, 35, 48), (x + 5, y + 7, 27, 5))
        pygame.draw.polygon(surface, (255, 215, 65),
                            [(x + 22, y + 5), (x + 27, y - 8),
                             (x + 29, y + 5)])

        # Bright overalls, buttons, and mismatched boots.
        pygame.draw.rect(surface, (55, 105, 220), (x + 6, y + 30, 23, 12),
                         border_radius=4)
        pygame.draw.circle(surface, GOLD, (x + 12, y + 33), 2)
        pygame.draw.circle(surface, GOLD, (x + 23, y + 33), 2)
        step = int(abs(self.vx) > 30 and math.sin(self.anim_time * 14) > 0)
        pygame.draw.ellipse(surface, (105, 60, 33),
                            (x + (1 if step else 5), y + 38, 14, 8))
        pygame.draw.ellipse(surface, (255, 130, 45),
                            (x + (19 if not step else 16), y + 38, 15, 8))


class Enemy:
    def __init__(self, x: int, y: int, left: int, right: int) -> None:
        self.rect = pygame.Rect(x, y, 38, 28)
        self.alive = True
        self.left = left
        self.right = right
        self.vx = -70.0
        self.anim_time = random.random() * 5

    def update(self, dt: float) -> None:
        if not self.alive:
            return
        self.rect.x += self.vx * dt
        self.anim_time += dt
        if self.rect.left <= self.left:
            self.rect.left = self.left
            self.vx = abs(self.vx)
        if self.rect.right >= self.right:
            self.rect.right = self.right
            self.vx = -abs(self.vx)

    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        x, y = self.rect.topleft
        squash = abs(math.sin(self.anim_time * 5)) * 2
        pygame.draw.ellipse(surface, (35, 24, 48),
                            (x, y + squash, 38, 28 - squash))
        pygame.draw.polygon(surface, (35, 24, 48),
                            [(x + 5, y + 8), (x + 5, y - 2), (x + 13, y + 6)])
        pygame.draw.polygon(surface, (35, 24, 48),
                            [(x + 25, y + 6), (x + 33, y - 2), (x + 33, y + 10)])
        pygame.draw.ellipse(surface, (255, 45, 45), (x + 7, y + 7, 9, 8))
        pygame.draw.ellipse(surface, (255, 45, 45), (x + 23, y + 7, 9, 8))
        pygame.draw.circle(surface, BLACK, (x + 12, y + 11), 2)
        pygame.draw.circle(surface, BLACK, (x + 27, y + 11), 2)
        pygame.draw.arc(surface, (245, 220, 220), (x + 10, y + 14, 20, 11),
                        math.pi, math.tau, 2)
        for tooth_x in (15, 22):
            pygame.draw.polygon(surface, WHITE,
                                [(x + tooth_x, y + 17), (x + tooth_x + 3, y + 17),
                                 (x + tooth_x + 1, y + 22)])


class FlyingEnemy:
    def __init__(self, x: int, y: int, left: int, right: int) -> None:
        self.rect = pygame.Rect(x, y, 42, 30)
        self.alive = True
        self.left = left
        self.right = right
        self.base_y = y
        self.vx = -105.0
        self.anim_time = random.random() * math.tau

    def update(self, dt: float) -> None:
        if not self.alive:
            return
        self.anim_time += dt
        self.rect.x += self.vx * dt
        self.rect.y = self.base_y + math.sin(self.anim_time * 3.5) * 24
        if self.rect.left <= self.left:
            self.rect.left = self.left
            self.vx = abs(self.vx)
        if self.rect.right >= self.right:
            self.rect.right = self.right
            self.vx = -abs(self.vx)

    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        x, y = self.rect.topleft
        flap = int(abs(math.sin(self.anim_time * 12)) * 10)
        pygame.draw.polygon(surface, (27, 22, 43),
                            [(x + 12, y + 13), (x - 7, y - 2 + flap),
                             (x + 3, y + 23), (x + 17, y + 21)])
        pygame.draw.polygon(surface, (27, 22, 43),
                            [(x + 29, y + 13), (x + 49, y - 2 + flap),
                             (x + 39, y + 23), (x + 24, y + 21)])
        pygame.draw.ellipse(surface, (73, 42, 92), (x + 9, y + 5, 27, 23))
        pygame.draw.polygon(surface, (27, 22, 43),
                            [(x + 12, y + 9), (x + 10, y - 4), (x + 20, y + 7)])
        pygame.draw.polygon(surface, (27, 22, 43),
                            [(x + 30, y + 7), (x + 38, y - 4), (x + 34, y + 12)])
        pygame.draw.circle(surface, (255, 35, 45), (x + 22, y + 13), 4)
        pygame.draw.circle(surface, (255, 35, 45), (x + 31, y + 13), 4)
        pygame.draw.circle(surface, WHITE, (x + 23, y + 13), 1)
        pygame.draw.circle(surface, WHITE, (x + 30, y + 13), 1)
        pygame.draw.polygon(surface, WHITE,
                            [(x + 20, y + 20), (x + 25, y + 20), (x + 22, y + 26)])
        pygame.draw.polygon(surface, WHITE,
                            [(x + 28, y + 20), (x + 33, y + 20), (x + 31, y + 26)])


class JumperEnemy:
    def __init__(self, x: int, y: int, left: int, right: int) -> None:
        self.rect = pygame.Rect(x, y, 36, 34)
        self.alive = True
        self.left = left
        self.right = right
        self.base_x = x
        self.vx = -85.0
        self.vy = -random.randint(320, 430)
        self.anim_time = random.random() * 5

    def update(
        self, dt: float, platforms: list[pygame.Rect] | None = None
    ) -> None:
        if not self.alive:
            return
        self.anim_time += dt
        previous_bottom = self.rect.bottom
        self.vy += 1100 * dt
        self.rect.x += self.vx * dt
        self.rect.y += self.vy * dt
        if self.rect.left <= self.left:
            self.rect.left = self.left
            self.vx = abs(self.vx)
        if self.rect.right >= self.right:
            self.rect.right = self.right
            self.vx = -abs(self.vx)
        if self.vy <= 0:
            return
        for platform in platforms or []:
            overlaps_platform = (
                self.rect.right > platform.left
                and self.rect.left < platform.right
            )
            crossed_platform_top = (
                previous_bottom <= platform.top
                and self.rect.bottom >= platform.top
            )
            if overlaps_platform and crossed_platform_top:
                self.rect.bottom = platform.top
                self.vy = -random.randint(380, 500)
                break

    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        x, y = self.rect.topleft
        pygame.draw.ellipse(surface, (92, 24, 42), (x, y + 5, 36, 29))
        pygame.draw.polygon(surface, (170, 45, 56),
                            [(x + 5, y + 12), (x + 4, y - 6), (x + 16, y + 8)])
        pygame.draw.polygon(surface, (170, 45, 56),
                            [(x + 28, y + 12), (x + 33, y - 6), (x + 21, y + 8)])
        pygame.draw.ellipse(surface, (180, 34, 48), (x + 5, y + 2, 27, 17))
        pygame.draw.ellipse(surface, (255, 65, 40), (x + 9, y + 5, 7, 8))
        pygame.draw.ellipse(surface, (255, 65, 40), (x + 21, y + 5, 7, 8))
        pygame.draw.circle(surface, BLACK, (x + 13, y + 9), 2)
        pygame.draw.circle(surface, BLACK, (x + 24, y + 9), 2)
        for tooth_x in (11, 19, 27):
            pygame.draw.polygon(surface, WHITE,
                                [(x + tooth_x - 2, y + 19), (x + tooth_x + 2, y + 19),
                                 (x + tooth_x, y + 25)])


def create_enemy(spec: tuple[object, ...]) -> Enemy | FlyingEnemy | JumperEnemy:
    kind = spec[0]
    x, y, left, right = spec[1:]
    if kind == "flyer":
        return FlyingEnemy(int(x), int(y), int(left), int(right))
    if kind == "jumper":
        return JumperEnemy(int(x), int(y), int(left), int(right))
    return Enemy(int(x), int(y), int(left), int(right))


class Coin:
    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x, y, 24, 32)
        self.collected = False
        self.phase = random.random() * math.tau

    def draw(self, surface: pygame.Surface, time: float) -> None:
        if self.collected:
            return
        width = max(5, int(12 * abs(math.sin(time * 4 + self.phase))))
        pygame.draw.ellipse(surface, GOLD,
                            (self.rect.centerx - width, self.rect.y,
                             width * 2, self.rect.height))


class Mine:
    def __init__(self, x: int, platform_top: int) -> None:
        self.rect = pygame.Rect(x, platform_top - 18, 30, 18)
        self.phase = random.random() * math.tau

    def draw(self, surface: pygame.Surface, time: float) -> None:
        x, y = self.rect.topleft
        glow = int(100 + 100 * abs(math.sin(time * 5 + self.phase)))
        pygame.draw.ellipse(surface, (28, 27, 38), (x, y + 6, 30, 12))
        pygame.draw.ellipse(surface, (75, 79, 91), (x + 2, y + 5, 26, 11))
        pygame.draw.line(surface, (34, 36, 45), (x + 7, y + 8), (x + 11, y + 2), 3)
        pygame.draw.line(surface, (34, 36, 45), (x + 22, y + 8), (x + 18, y + 2), 3)
        pygame.draw.circle(surface, (glow, 28, 35), (x + 15, y + 5), 4)


class Bonus:
    def __init__(self, kind: str, x: int, y: int) -> None:
        self.kind = kind
        self.rect = pygame.Rect(x, y, 30, 30)
        self.collected = False

    def draw(self, surface: pygame.Surface) -> None:
        if self.collected:
            return
        if self.kind == "heart":
            color = (255, 90, 110)
            points = [(15, 27), (3, 16), (3, 8), (10, 3),
                      (15, 9), (20, 3), (27, 8), (27, 16)]
        elif self.kind == "speed":
            color = (70, 230, 170)
            points = [(18, 2), (5, 16), (14, 16), (10, 28), (26, 12), (17, 12)]
        else:
            color = GOLD
            points = [(15, 2), (19, 11), (29, 12), (21, 19),
                      (24, 29), (15, 23), (6, 29), (9, 19), (1, 12), (11, 11)]
        pygame.draw.polygon(surface, color,
                            [(self.rect.x + px, self.rect.y + py) for px, py in points])
