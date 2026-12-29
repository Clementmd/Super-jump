import math
import random

import pygame

from .audio import make_chiptune, make_coin_sound
from .branding import create_window_icon
from .config import FPS, GOLD, GRASS, GROUND, HEIGHT, LAVA_TOP, WHITE, WIDTH
from .entities import (
    Bonus,
    Coin,
    Enemy,
    FlyingEnemy,
    JumperEnemy,
    Mine,
    Player,
    create_enemy,
)
from .levels import LEVELS


def stomped_from_above(
    previous_player_bottom: int,
    previous_enemy_top: int,
    player_bottom: int,
    enemy_top: int,
    falling: bool,
) -> bool:
    return (
        falling
        and previous_player_bottom <= previous_enemy_top + 8
        and player_bottom >= enemy_top
    )


def time_bonus_for(seconds: float) -> int:
    if seconds < 25:
        return 1000
    if seconds < 50:
        return 500
    if seconds < 90:
        return 250
    return 0


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("SUPER JUMP - Echo Valley")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_icon(create_window_icon())
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 24, bold=True)
        self.big_font = pygame.font.SysFont("arial", 58, bold=True)
        self.state = "title"
        self.level_index = 0
        self.score = 0
        self.lives = 3
        self.level_time = 0.0
        self.total_time = 0.0
        self.time_bonus = 0
        self.speed_timer = 0.0
        self.invincible_timer = 0.0
        self.damage_timer = 0.0
        self.player = Player(70, 390)
        self.title_enemies: list[Enemy | FlyingEnemy] = [
            Enemy(245, 438, 210, 300),
            FlyingEnemy(750, 360, 700, 800),
        ]
        self.platforms: list[pygame.Rect] = []
        self.coins: list[Coin] = []
        self.enemies: list[Enemy | FlyingEnemy | JumperEnemy] = []
        self.mines: list[Mine] = []
        self.bonuses: list[Bonus] = []
        self.particles: list[dict[str, float | int]] = []
        self.finish_rect = pygame.Rect(910, 400, 44, 92)
        self.load_level()

        try:
            pygame.mixer.init()
            self.music = make_chiptune()
            self.coin_sound = make_coin_sound()
        except pygame.error:
            self.music = None
            self.coin_sound = None

    def load_level(self) -> None:
        level = LEVELS[self.level_index]
        self.player.respawn(level.spawn)
        self.platforms = [pygame.Rect(*platform) for platform in level.platforms]
        self.coins = [Coin(x, y) for x, y in level.coins]
        self.enemies = [create_enemy(spec) for spec in level.enemies]
        self.mines = [Mine(x, platform_top) for x, platform_top in level.mines]
        self.bonuses = [Bonus(kind, x, y) for kind, x, y in level.bonuses]
        self.finish_rect = pygame.Rect(level.finish_x, 400, 44, 92)
        self.level_time = 0.0
        self.speed_timer = 0.0
        self.invincible_timer = 0.0
        self.damage_timer = 0.0
        self.particles.clear()

    def reset_game(self) -> None:
        self.level_index = 0
        self.score = 0
        self.lives = 3
        self.total_time = 0.0
        self.time_bonus = 0
        self.load_level()
        self.state = "playing"
        if self.music:
            self.music.play(-1)

    def return_to_menu(self) -> None:
        self.state = "title"
        self.level_time = 0.0
        if self.music:
            self.music.stop()

    @staticmethod
    def format_time(seconds: float) -> str:
        minutes, remaining_seconds = divmod(int(seconds), 60)
        return f"{minutes:02d}:{remaining_seconds:02d}"

    def complete_level(self) -> None:
        if self.level_index == len(LEVELS) - 1:
            self.time_bonus = time_bonus_for(self.total_time)
            self.score += self.time_bonus
            self.state = "won"
        else:
            self.state = "level_complete"
        if pygame.mixer.get_init():
            pygame.mixer.stop()

    def resolve_enemy_collision(
        self,
        enemy: Enemy | FlyingEnemy | JumperEnemy,
        previous_player_bottom: int,
        previous_enemy_top: int,
        falling: bool,
    ) -> None:
        if not self.player.rect.colliderect(enemy.rect):
            return

        stomped = stomped_from_above(
            previous_player_bottom,
            previous_enemy_top,
            self.player.rect.bottom,
            enemy.rect.top,
            falling,
        )
        if stomped or self.invincible_timer > 0:
            enemy.alive = False
            if stomped:
                self.player.vy = -380
            self.score += 250
            self.spawn_burst(enemy.rect.centerx, enemy.rect.centery)
        elif self.damage_timer <= 0:
            enemy.alive = False
            self.lose_life()

    def resolve_mine_collision(self, mine: Mine) -> bool:
        if self.damage_timer > 0 or not self.player.rect.colliderect(mine.rect):
            return False
        self.lose_life()
        return True

    def check_lava_contact(self) -> bool:
        if (
            self.level_index != len(LEVELS) - 1
            or self.player.rect.bottom < LAVA_TOP
        ):
            return False
        self.state = "gameover"
        if pygame.mixer.get_init():
            pygame.mixer.stop()
        return True

    def spawn_burst(self, x: int, y: int, color: tuple[int, int, int] = GOLD) -> None:
        for _ in range(10):
            angle = random.random() * math.tau
            speed = random.randint(50, 180)
            self.particles.append({
                "x": x,
                "y": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": 0.55,
                "color": color,
            })

    def lose_life(self) -> None:
        self.lives -= 1
        self.score = max(0, self.score - 100)
        if self.lives <= 0:
            self.state = "gameover"
            if pygame.mixer.get_init():
                pygame.mixer.stop()
        else:
            self.player.respawn(LEVELS[self.level_index].spawn)
            self.damage_timer = 1.25

    def update(self, dt: float) -> None:
        keys = pygame.key.get_pressed()

        if self.state == "title":
            self.level_time += dt
            for enemy in self.title_enemies:
                enemy.update(dt)
            if keys[pygame.K_RETURN]:
                self.reset_game()
            elif keys[pygame.K_h]:
                self.state = "help"
            return
        if self.state == "help":
            return
        if self.state in ("level_complete", "won", "gameover"):
            if keys[pygame.K_RETURN]:
                if self.state == "level_complete":
                    self.level_index += 1
                    self.load_level()
                    self.state = "playing"
                else:
                    self.reset_game()
            return

        self.level_time += dt
        self.total_time += dt
        self.speed_timer = max(0.0, self.speed_timer - dt)
        self.invincible_timer = max(0.0, self.invincible_timer - dt)
        self.damage_timer = max(0.0, self.damage_timer - dt)
        previous_player_bottom = self.player.rect.bottom
        previous_player_velocity_y = self.player.vy
        self.player.update(dt, self.platforms)

        if self.speed_timer > 0:
            self.player.vx *= 1.01

        if self.player.rect.left < 0:
            self.player.rect.left = 0
            self.player.vx = 0
        if self.player.rect.right > WIDTH:
            self.player.rect.right = WIDTH
            self.player.vx = 0
        if self.check_lava_contact():
            return
        if self.player.rect.top > HEIGHT:
            self.lose_life()

        for coin in self.coins:
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                coin.collected = True
                self.score += 100
                self.spawn_burst(coin.rect.centerx, coin.rect.centery)
                if self.coin_sound:
                    self.coin_sound.play()

        for bonus in self.bonuses:
            if bonus.collected or not self.player.rect.colliderect(bonus.rect):
                continue
            bonus.collected = True
            self.score += 250
            if bonus.kind == "heart":
                self.lives = min(5, self.lives + 1)
            elif bonus.kind == "speed":
                self.speed_timer = 8.0
            else:
                self.invincible_timer = 8.0
            self.spawn_burst(bonus.rect.centerx, bonus.rect.centery)

        for enemy in self.enemies:
            if not enemy.alive:
                continue
            previous_enemy_top = enemy.rect.top
            if isinstance(enemy, JumperEnemy):
                enemy.update(dt, self.platforms)
            else:
                enemy.update(dt)
            self.resolve_enemy_collision(
                enemy,
                previous_player_bottom,
                previous_enemy_top,
                self.player.vy > 0 or previous_player_velocity_y > 0,
            )

        for mine in self.mines:
            if self.resolve_mine_collision(mine):
                break

        for particle in self.particles:
            particle["life"] = float(particle["life"]) - dt
            particle["x"] = float(particle["x"]) + float(particle["vx"]) * dt
            particle["y"] = float(particle["y"]) + float(particle["vy"]) * dt
            particle["vy"] = float(particle["vy"]) + 350 * dt
        self.particles = [p for p in self.particles if float(p["life"]) > 0]

        if self.player.rect.colliderect(self.finish_rect):
            self.complete_level()

    def draw_gradient(self) -> None:
        level = LEVELS[self.level_index]
        top, bottom = level.theme[:2]
        for y in range(HEIGHT):
            ratio = y / (HEIGHT - 1)
            color = tuple(int(top[i] * (1 - ratio) + bottom[i] * ratio) for i in range(3))
            pygame.draw.line(self.screen, color, (0, y), (WIDTH, y))

    def draw_world(self) -> None:
        self.draw_gradient()
        for cx, cy in ((130, 95), (420, 72), (790, 110)):
            pygame.draw.circle(self.screen, (235, 245, 255), (cx, cy), 28)
            pygame.draw.circle(self.screen, (235, 245, 255), (cx - 26, cy + 8), 20)
            pygame.draw.circle(self.screen, (235, 245, 255), (cx + 27, cy + 8), 22)

        for platform in self.platforms:
            pygame.draw.rect(self.screen, GROUND, platform)
            pygame.draw.rect(self.screen, GRASS,
                             (platform.x, platform.y, platform.width, 12),
                             border_radius=5)
        if self.level_index == len(LEVELS) - 1:
            self.draw_lava()

        for coin in self.coins:
            coin.draw(self.screen, self.level_time)
        for enemy in self.enemies:
            if enemy.alive:
                enemy.draw(self.screen)
        for bonus in self.bonuses:
            bonus.draw(self.screen)
        for mine in self.mines:
            mine.draw(self.screen, self.total_time)

        finish_x = LEVELS[self.level_index].finish_x
        pygame.draw.rect(self.screen, (70, 55, 45), (finish_x + 8, 310, 8, 182))
        pygame.draw.polygon(self.screen, GOLD,
                            [(finish_x + 16, 318), (finish_x + 16, 355),
                             (finish_x - 15, 355), (finish_x, 336)])

        for particle in self.particles:
            color = particle.get("color", GOLD)
            pygame.draw.circle(self.screen, color,
                               (int(particle["x"]), int(particle["y"])), 4)
        self.player.draw(self.screen, self.invincible_timer > 0)

        level_name = self.font.render(
            f"{self.level_index + 1}/{len(LEVELS)}  {LEVELS[self.level_index].name}",
            True, WHITE,
        )
        score = self.font.render(f"SCORE  {self.score}", True, WHITE)
        lives = self.font.render(f"VIES  {self.lives}", True, WHITE)
        elapsed = self.font.render(
            f"TEMPS  {self.format_time(self.total_time)}", True, WHITE
        )
        pygame.draw.rect(self.screen, (15, 25, 45), (380, 8, 170, 42),
                         border_radius=12)
        pygame.draw.rect(self.screen, (95, 205, 255), (380, 8, 170, 42), 2,
                         border_radius=12)
        pygame.draw.rect(self.screen, (15, 25, 45), (570, 8, 190, 42),
                         border_radius=12)
        pygame.draw.rect(self.screen, (250, 204, 21), (570, 8, 190, 42), 2,
                         border_radius=12)
        pygame.draw.rect(self.screen, (15, 25, 45), (780, 8, 150, 42),
                         border_radius=12)
        pygame.draw.rect(self.screen, (248, 74, 74), (780, 8, 150, 42), 2,
                         border_radius=12)
        self.screen.blit(level_name, (24, 18))
        self.screen.blit(elapsed, elapsed.get_rect(center=(465, 29)))
        self.screen.blit(score, score.get_rect(center=(665, 29)))
        self.screen.blit(lives, lives.get_rect(center=(855, 29)))

    def draw_lava(self) -> None:
        pygame.draw.rect(
            self.screen, (95, 24, 31),
            (0, LAVA_TOP, WIDTH, HEIGHT - LAVA_TOP),
        )
        for x in range(-30, WIDTH, 90):
            wave = int(math.sin(self.total_time * 4 + x * 0.04) * 3)
            pygame.draw.ellipse(
                self.screen, (235, 65, 26),
                (x, LAVA_TOP + wave, 76, 24),
            )
            pygame.draw.ellipse(
                self.screen, (255, 166, 35),
                (x + 20, LAVA_TOP + wave + 7, 34, 9),
            )

    def draw_title(self) -> None:
        top = (37, 99, 235)
        bottom = (186, 230, 253)
        for y in range(HEIGHT):
            ratio = y / (HEIGHT - 1)
            color = tuple(int(top[i] * (1 - ratio) + bottom[i] * ratio)
                          for i in range(3))
            pygame.draw.line(self.screen, color, (0, y), (WIDTH, y))

        # Puffy clouds and green hills recreate the bright arcade reference.
        for cx, cy, scale in ((100, 92, 1.0), (445, 68, 0.8), (825, 125, 1.15)):
            pygame.draw.ellipse(self.screen, WHITE,
                                (cx, cy, int(105 * scale), int(35 * scale)))
            pygame.draw.circle(self.screen, WHITE,
                               (int(cx + 28 * scale), int(cy + 3 * scale)),
                               int(22 * scale))
            pygame.draw.circle(self.screen, WHITE,
                               (int(cx + 63 * scale), int(cy - 2 * scale)),
                               int(28 * scale))
        pygame.draw.ellipse(self.screen, (16, 130, 75), (-160, 315, 600, 245))
        pygame.draw.ellipse(self.screen, (34, 197, 94), (330, 340, 620, 220))
        pygame.draw.ellipse(self.screen, (74, 222, 128), (605, 365, 470, 195))

        # Show monsters and the same finish flag used in the levels.
        for enemy in self.title_enemies:
            enemy.draw(self.screen)
        pygame.draw.rect(self.screen, (70, 55, 45), (868, 328, 8, 138))
        pygame.draw.polygon(self.screen, GOLD,
                            [(876, 336), (876, 373), (845, 373), (860, 354)])
        Player(142, 423 + int(abs(math.sin(self.level_time * 3)) * 3)).draw(
            self.screen
        )

        # Chunky title, dark outline, and arcade badge.
        arcade_font = pygame.font.SysFont("dejavusansmono", 46, bold=True)
        small_arcade = pygame.font.SysFont("dejavusansmono", 15, bold=True)
        float_y = int(math.sin(self.level_time * 2) * 4)
        badge = small_arcade.render("★  EDITION ARCADE  ★", True, (20, 20, 20))
        pygame.draw.rect(self.screen, (250, 204, 21), (374, 74, 212, 30),
                         border_radius=15)
        pygame.draw.rect(self.screen, (15, 20, 30), (374, 74, 212, 30), 3,
                         border_radius=15)
        self.screen.blit(badge, badge.get_rect(center=(WIDTH // 2, 89)))
        self.draw_outlined_title(arcade_font, "SUPER", (WIDTH // 2, 150 + float_y),
                                 (248, 74, 74), (185, 28, 38), 4)
        self.draw_outlined_title(arcade_font, "JUMP !", (WIDTH // 2, 201 + float_y),
                                 (250, 204, 21), (202, 138, 4), 4)
        subtitle = self.font.render(
            "5 mondes, des monstres et un héros pas très rassurant...",
            True, WHITE,
        )
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 284)))

        # Arcade-style buttons with hard shadows.
        self.draw_title_button((280, 322, 190, 62), (34, 197, 94),
                               "▶  JOUER")
        self.draw_title_button((490, 322, 190, 62), (250, 204, 21),
                               "?  TOUCHES")
        hint = self.font.render("ENTREE : jouer     H : commandes",
                                True, WHITE)
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 404)))

        # Grass and dirt ground.
        pygame.draw.rect(self.screen, (20, 20, 25), (0, 466, WIDTH, 74))
        pygame.draw.rect(self.screen, (34, 197, 94), (0, 466, WIDTH, 18))
        for x in range(0, WIDTH, 40):
            pygame.draw.rect(self.screen, (22, 163, 74), (x, 466, 20, 18))
        pygame.draw.rect(self.screen, (180, 83, 9), (0, 484, WIDTH, 56))
        for x in range(14, WIDTH, 54):
            pygame.draw.circle(self.screen, (146, 64, 14), (x, 503), 4)
            pygame.draw.circle(self.screen, (120, 53, 15), (x + 25, 526), 4)

    def draw_outlined_title(
        self, font: pygame.font.Font, label: str, center: tuple[int, int],
        color: tuple[int, int, int], shadow: tuple[int, int, int], outline: int,
    ) -> None:
        text = font.render(label, True, color)
        for offset_x in range(-outline, outline + 1):
            for offset_y in range(-outline, outline + 1):
                if offset_x * offset_x + offset_y * offset_y <= outline * outline:
                    self.screen.blit(
                        font.render(label, True, (12, 16, 26)),
                        text.get_rect(center=(center[0] + offset_x,
                                              center[1] + offset_y + 5)),
                    )
        self.screen.blit(font.render(label, True, shadow),
                         text.get_rect(center=(center[0], center[1] + 4)))
        self.screen.blit(text, text.get_rect(center=center))

    def draw_title_button(
        self, rect: tuple[int, int, int, int], color: tuple[int, int, int],
        label: str,
    ) -> None:
        button = pygame.Rect(rect)
        pygame.draw.rect(self.screen, (0, 0, 0),
                         (button.x, button.y + 7, button.width, button.height),
                         border_radius=17)
        label_font = pygame.font.SysFont("dejavusansmono", 18, bold=True)
        hovered = button.collidepoint(pygame.mouse.get_pos())
        display_color = (
            tuple(min(255, component + 18) for component in color)
            if hovered else color
        )
        pygame.draw.rect(self.screen, display_color, button, border_radius=17)
        pygame.draw.rect(self.screen, (0, 0, 0), button, 4, border_radius=17)
        text = label_font.render(
            label, True, WHITE if color[1] != 204 else (20, 20, 20)
        )
        self.screen.blit(text, text.get_rect(center=button.center))

    def draw_help(self) -> None:
        self.draw_title()
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 15, 35, 185))
        self.screen.blit(overlay, (0, 0))
        panel = pygame.Rect(195, 115, 570, 320)
        pygame.draw.rect(self.screen, (0, 0, 0),
                         (panel.x, panel.y + 8, panel.width, panel.height),
                         border_radius=22)
        pygame.draw.rect(self.screen, (240, 249, 255), panel, border_radius=22)
        pygame.draw.rect(self.screen, (15, 20, 30), panel, 4, border_radius=22)
        header = pygame.Rect(panel.x, panel.y, panel.width, 62)
        pygame.draw.rect(self.screen, (239, 68, 68), header,
                         border_top_left_radius=18, border_top_right_radius=18)
        title = self.font.render("COMMENT SURVIVRE ?", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 147)))
        lines = (
            ("← → / A D", "Courir dans les deux sens"),
            ("ESPACE / ↑ / W", "Sauter sur les monstres"),
            ("BONUS", "Cœur : +1 vie  ·  éclair : accélération"),
        )
        for index, (keys, description) in enumerate(lines):
            y = 218 + index * 55
            key_text = self.font.render(keys, True, (29, 78, 216))
            desc_text = pygame.font.SysFont("arial", 18, bold=True).render(
                description, True, (35, 45, 60)
            )
            self.screen.blit(key_text, (panel.x + 30, y))
            self.screen.blit(desc_text, (panel.x + 225, y + 3))
            if keys == "BONUS":
                extra = pygame.font.SysFont("arial", 18, bold=True).render(
                    "Étoile : invincibilité temporaire", True, (35, 45, 60)
                )
                self.screen.blit(extra, (panel.x + 225, y + 25))
        prompt = self.font.render("ÉCHAP : retour au menu", True, (110, 60, 20))
        self.screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, 395)))

    def draw_overlay(self, title: str, subtitle: str) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((20, 24, 36, 190))
        self.screen.blit(overlay, (0, 0))
        text = self.big_font.render(title, True, GOLD)
        detail = self.font.render(subtitle, True, WHITE)
        prompt = self.font.render("Appuyez sur ENTREE pour continuer", True, WHITE)
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 220)))
        self.screen.blit(detail, detail.get_rect(center=(WIDTH // 2, 300)))
        self.screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, 390)))

    def draw(self) -> None:
        if self.state == "title":
            self.draw_title()
        elif self.state == "help":
            self.draw_help()
        else:
            self.draw_world()
            if self.state == "level_complete":
                self.draw_overlay("NIVEAU TERMINE", f"Score : {self.score}")
            elif self.state == "won":
                self.draw_overlay(
                    "AVENTURE TERMINEE",
                    f"Temps : {self.format_time(self.total_time)}  |  "
                    f"Bonus : +{self.time_bonus}  |  Score : {self.score}",
                )
            elif self.state == "gameover":
                self.draw_overlay("GAME OVER", f"Score : {self.score}")
        pygame.display.flip()

    def run(self) -> None:
        while True:
            dt = min(1 / 30, self.clock.tick(FPS) / 1000)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if self.state == "help":
                        self.state = "title"
                    elif self.state in ("playing", "level_complete", "won", "gameover"):
                        self.return_to_menu()
                    else:
                        pygame.quit()
                        return
                if event.type == pygame.MOUSEBUTTONDOWN and self.state == "title":
                    if pygame.Rect(280, 322, 190, 62).collidepoint(event.pos):
                        self.reset_game()
                    elif pygame.Rect(490, 322, 190, 62).collidepoint(event.pos):
                        self.state = "help"
            self.update(dt)
            self.draw()
