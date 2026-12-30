import unittest
from unittest.mock import Mock, patch

import pygame

from super_jump.config import LAVA_TOP
from super_jump.entities import Bonus, Coin, JumperEnemy, Mine, Player, create_enemy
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
        game.enemy_sound = Mock()
        enemy = create_enemy(("walker", 110, 110, 80, 200))

        game.resolve_enemy_collision(enemy, 142, 110, False)

        self.assertFalse(enemy.alive)
        self.assertEqual(game.score, 250)
        game.enemy_sound.play.assert_called_once_with()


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
        game.victory_music = object()
        game.scoreboard = []
        game.scoreboard_error = None

        with patch("super_jump.game.save_score", return_value=[]) as save_score:
            with patch.object(game, "play_music") as play_music:
                game.complete_level()
                play_music.assert_called_once_with(game.victory_music, loops=0)

        self.assertEqual(game.time_bonus, 1000)
        self.assertEqual(game.score, 1100)
        self.assertEqual(game.state, "won")
        entry = save_score.call_args.args[0]
        self.assertEqual(entry["result"], "win")
        self.assertEqual(entry["level"], len(LEVELS))
        self.assertEqual(entry["score"], 1100)

    def test_completing_a_nonfinal_level_keeps_game_music_playing(self) -> None:
        game = Game.__new__(Game)
        game.level_index = 0
        game.total_time = 0
        game.state = "playing"

        with patch.object(game, "play_music") as play_music:
            game.complete_level()

        self.assertEqual(game.state, "level_complete")
        play_music.assert_not_called()


class FinalLevelTests(unittest.TestCase):
    def test_final_level_uses_platform_mines_instead_of_jumpers(self) -> None:
        level = LEVELS[-1]

        self.assertFalse(any(enemy[0] == "jumper" for enemy in level.enemies))
        self.assertEqual(len(level.mines), 4)
        first_platform = level.platforms[0]
        self.assertFalse(any(
            platform_top == first_platform[1]
            and x >= first_platform[0]
            and x + 30 <= first_platform[0] + first_platform[2]
            for x, platform_top in level.mines
        ))
        for x, platform_top in level.mines:
            with self.subTest(mine=x):
                self.assertTrue(any(
                    y == platform_top and x >= platform_x
                    and x + 30 <= platform_x + width
                    for platform_x, y, width, _height in level.platforms
                ))

    def test_level_four_has_no_speed_bonus_near_the_finish(self) -> None:
        level = LEVELS[3]

        self.assertFalse(any(kind == "speed" for kind, _x, _y in level.bonuses))

    def test_coins_are_spaced_away_from_all_bonuses(self) -> None:
        for level in LEVELS:
            for kind, bonus_x, bonus_y in level.bonuses:
                bonus_rect = Bonus(kind, bonus_x, bonus_y).rect.inflate(16, 16)
                for coin_x, coin_y in level.coins:
                    with self.subTest(level=level.name, bonus=(kind, bonus_x, bonus_y),
                                      coin=(coin_x, coin_y)):
                        self.assertFalse(
                            Coin(coin_x, coin_y).rect.colliderect(bonus_rect)
                        )

    def test_final_level_has_no_bonuses(self) -> None:
        self.assertEqual(LEVELS[-1].bonuses, ())

    def test_final_level_finish_is_reachable_from_last_platform(self) -> None:
        level = LEVELS[-1]
        game = Game.__new__(Game)
        game.level_index = len(LEVELS) - 1
        game.player = Player(0, 0)
        game.particles = []
        game.load_level()

        last_platform_x, platform_y, _width, _height = level.platforms[-1]
        game.player.rect.topleft = (level.finish_x, platform_y - game.player.rect.height)

        self.assertGreaterEqual(level.finish_x, last_platform_x)
        self.assertTrue(game.player.rect.colliderect(game.finish_rect))

    def test_mine_contact_costs_a_life_even_with_the_star(self) -> None:
        game = Game.__new__(Game)
        game.player = Player(150, 405)
        game.level_index = len(LEVELS) - 1
        game.lives = 3
        game.score = 500
        game.damage_timer = 0.0
        game.invincible_timer = 8.0
        game.damage_sound = Mock()
        mine = Mine(155, 430)

        hit = game.resolve_mine_collision(mine)

        self.assertTrue(hit)
        self.assertEqual(game.lives, 2)
        game.damage_sound.play.assert_called_once_with()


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
        game.defeat_music = object()
        game.damage_sound = Mock()
        game.score = 500
        game.total_time = 72.5
        game.scoreboard = []
        game.scoreboard_error = None

        with patch("super_jump.game.save_score", return_value=[]) as save_score:
            with patch.object(game, "play_music") as play_music:
                self.assertTrue(game.check_lava_contact())
                play_music.assert_called_once_with(game.defeat_music, loops=0)
        self.assertEqual(game.state, "gameover")
        self.assertEqual(game.lives, 3)
        game.damage_sound.play.assert_called_once_with()
        entry = save_score.call_args.args[0]
        self.assertEqual(entry["result"], "loss")
        self.assertEqual(entry["level"], len(LEVELS))
        self.assertEqual(entry["time_seconds"], 72.5)

    def test_running_out_of_lives_records_the_level_of_death(self) -> None:
        game = Game.__new__(Game)
        game.lives = 1
        game.score = 300
        game.level_index = 2
        game.total_time = 95.0
        game.damage_sound = Mock()
        game.defeat_music = object()
        game.scoreboard = []
        game.scoreboard_error = None

        with patch("super_jump.game.save_score", return_value=[]) as save_score:
            with patch.object(game, "play_music") as play_music:
                game.lose_life()
                play_music.assert_called_once_with(game.defeat_music, loops=0)

        self.assertEqual(game.state, "gameover")
        entry = save_score.call_args.args[0]
        self.assertEqual(entry["result"], "loss")
        self.assertEqual(entry["level"], 3)


class MenuTests(unittest.TestCase):
    def test_return_to_menu_resumes_game_music(self) -> None:
        game = Game.__new__(Game)
        game.state = "playing"
        game.level_time = 12.0
        game.music = object()

        with patch.object(game, "play_music") as play_music:
            game.return_to_menu()
            play_music.assert_called_once_with(game.music)

        self.assertEqual(game.state, "title")
        self.assertEqual(game.level_time, 0.0)


if __name__ == "__main__":
    unittest.main()
