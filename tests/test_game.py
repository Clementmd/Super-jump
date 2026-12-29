import unittest

import pygame

from super_jump.config import LAVA_TOP
from super_jump.entities import JumperEnemy, Mine, Player, create_enemy
from super_jump.game import Game, stomped_from_above, time_bonus_for
from super_jump.levels import LEVELS


class EnemyStompTests(unittest.TestCase):
    def test_descending_player_crossing_enemy_top_is_a_stomp(self) -> None:
        self.assertTrue(stomped_from_above(120, 124, 137, 126, True))

    def test_side_contact_is_not_a_stomp(self) -> None:
        self.assertFalse(stomped_from_above(145, 124, 145, 126, True))

    def test_rising_player_does_not_stomp(self) -> None:
        self.assertFalse(stomped_from_above(120, 124, 137, 126, False))

    def test_dead_enemies_stay_dead_after_update(self) -> None:
        enemy_specs = (
            ("walker", 100, 100, 50, 200),
            ("flyer", 100, 100, 50, 200),
            ("jumper", 100, 100, 50, 200),
        )
        for spec in enemy_specs:
            with self.subTest(enemy=spec[0]):
                enemy = create_enemy(spec)
                enemy.alive = False
                position = enemy.rect.copy()

                enemy.update(0.1)

                self.assertEqual(enemy.rect, position)

    def test_jumper_lands_on_a_platform(self) -> None:
        enemy = JumperEnemy(100, 100, 50, 180)
        enemy.vy = 300
        platform = pygame.Rect(50, 150, 150, 24)

        enemy.update(0.1, [platform])

        self.assertEqual(enemy.rect.bottom, platform.top)
        self.assertLess(enemy.vy, 0)

    def test_star_kills_enemy_on_touch(self) -> None:
        game = Game.__new__(Game)
        game.player = Player(100, 100)
        game.score = 0
        game.invincible_timer = 5.0
        game.damage_timer = 0.0
        game.particles = []
        enemy = create_enemy(("walker", 110, 110, 80, 200))

        game.resolve_enemy_collision(enemy, 142, 110, False)

        self.assertFalse(enemy.alive)
        self.assertEqual(game.score, 250)


class TimeBonusTests(unittest.TestCase):
    def test_time_bonus_uses_the_fastest_earned_tier(self) -> None:
        cases = (
            (24, 1000), (25, 500), (49, 500),
            (50, 250), (89, 250), (90, 0),
        )
        for seconds, expected in cases:
            with self.subTest(seconds=seconds):
                self.assertEqual(time_bonus_for(seconds), expected)

    def test_completing_the_last_level_awards_the_time_bonus(self) -> None:
        game = Game.__new__(Game)
        game.level_index = len(LEVELS) - 1
        game.total_time = 20
        game.time_bonus = 0
        game.score = 100
        game.state = "playing"

        game.complete_level()

        self.assertEqual(game.time_bonus, 1000)
        self.assertEqual(game.score, 1100)
        self.assertEqual(game.state, "won")


class FinalLevelTests(unittest.TestCase):
    def test_final_level_uses_platform_mines_instead_of_jumpers(self) -> None:
        level = LEVELS[-1]

        self.assertFalse(any(enemy[0] == "jumper" for enemy in level.enemies))
        self.assertEqual(len(level.mines), 4)
        for x, platform_top in level.mines:
            with self.subTest(mine=x):
                self.assertTrue(any(
                    y == platform_top and x >= platform_x
                    and x + 30 <= platform_x + width
                    for platform_x, y, width, _height in level.platforms
                ))

    def test_mine_contact_costs_a_life_even_with_the_star(self) -> None:
        game = Game.__new__(Game)
        game.player = Player(150, 405)
        game.level_index = len(LEVELS) - 1
        game.lives = 3
        game.score = 500
        game.damage_timer = 0.0
        game.invincible_timer = 8.0
        mine = Mine(155, 430)

        hit = game.resolve_mine_collision(mine)

        self.assertTrue(hit)
        self.assertEqual(game.lives, 2)


    def test_final_level_has_no_safe_floor_platform(self) -> None:
        self.assertTrue(all(
            platform_y < LAVA_TOP
            for _x, platform_y, _width, _height in LEVELS[-1].platforms
        ))

    def test_touching_lava_causes_game_over_without_losing_a_life(self) -> None:
        game = Game.__new__(Game)
        game.level_index = len(LEVELS) - 1
        game.player = Player(300, LAVA_TOP - 42)
        game.state = "playing"
        game.lives = 3

        self.assertTrue(game.check_lava_contact())
        self.assertEqual(game.state, "gameover")
        self.assertEqual(game.lives, 3)


class MenuTests(unittest.TestCase):
    def test_return_to_menu_stops_game_and_music(self) -> None:
        class MusicStub:
            stopped = False

            def stop(self) -> None:
                self.stopped = True

        game = Game.__new__(Game)
        game.state = "playing"
        game.level_time = 12.0
        game.music = MusicStub()

        game.return_to_menu()

        self.assertEqual(game.state, "title")
        self.assertEqual(game.level_time, 0.0)
        self.assertTrue(game.music.stopped)


if __name__ == "__main__":
    unittest.main()
