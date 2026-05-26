"""
«Сбор монет» — практическое задание PyGame.
Собирайте монеты, избегайте врагов, успейте до истечения времени.
"""

from __future__ import annotations

import random
import sys
from enum import Enum, auto
from typing import List, Optional, Tuple

import pygame

from database import Leaderboard
from player import Player

# --- Constants ---
WIDTH, HEIGHT = 800, 600
FPS = 60
TITLE = "Сбор монет — практическое задание"
COINS_TO_WIN = 12
TIME_LIMIT_SEC = 75
COIN_VALUE = 10
ENEMY_COUNT = 4
COIN_COUNT = 18

# Colors (Russian winter / simple palette)
BG = (25, 35, 55)
PANEL = (40, 55, 85)
TEXT = (240, 245, 255)
ACCENT = (255, 210, 80)
GOOD = (100, 220, 140)
BAD = (240, 90, 90)
COIN_COLOR = (255, 200, 50)
ENEMY_COLOR = (200, 60, 80)
EXIT_COLOR = (120, 255, 180)


class GameState(Enum):
    MENU = auto()
    NAME_INPUT = auto()
    PLAYING = auto()
    GAME_OVER = auto()


class Coin(pygame.sprite.Sprite):
    def __init__(self, pos: Tuple[int, int]) -> None:
        super().__init__()
        self.image = pygame.Surface((22, 22), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COIN_COLOR, (11, 11), 10)
        pygame.draw.circle(self.image, (255, 240, 150), (11, 11), 5)
        self.rect = self.image.get_rect(center=pos)


class Enemy(pygame.sprite.Sprite):
    SIZE = 32

    def __init__(self, pos: Tuple[int, int], axis: str) -> None:
        super().__init__()
        self.image = pygame.Surface((self.SIZE, self.SIZE), pygame.SRCALPHA)
        self.image.fill(ENEMY_COLOR)
        pygame.draw.rect(self.image, (120, 20, 40), self.image.get_rect(), 2)
        self.rect = self.image.get_rect(center=pos)
        self.axis = axis  # "x" or "y"
        self.direction = random.choice([-1, 1])
        self.speed = random.randint(2, 4)

    def update(self, play_area: pygame.Rect) -> None:
        if self.axis == "x":
            self.rect.x += self.direction * self.speed
            if self.rect.left <= play_area.left or self.rect.right >= play_area.right:
                self.direction *= -1
        else:
            self.rect.y += self.direction * self.speed
            if self.rect.top <= play_area.top or self.rect.bottom >= play_area.bottom:
                self.direction *= -1


class ExitZone(pygame.sprite.Sprite):
    def __init__(self, pos: Tuple[int, int]) -> None:
        super().__init__()
        self.image = pygame.Surface((48, 48), pygame.SRCALPHA)
        pygame.draw.rect(self.image, EXIT_COLOR, (4, 4, 40, 40), border_radius=6)
        pygame.draw.rect(self.image, (60, 180, 120), (4, 4, 40, 40), 2, border_radius=6)
        self.rect = self.image.get_rect(center=pos)
        self.active = False

    def activate(self) -> None:
        self.active = True


class Game:
    """Main game loop and state machine."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("segoeui", 22)
        self.font_lg = pygame.font.SysFont("segoeui", 32, bold=True)
        self.font_sm = pygame.font.SysFont("segoeui", 18)

        self.leaderboard = Leaderboard()
        self.state = GameState.MENU
        self.nickname = ""
        self.input_buffer = ""

        self.score = 0
        self.coins_collected = 0
        self.time_left_ms = TIME_LIMIT_SEC * 1000
        self.win = False
        self.lose_reason = ""

        self.play_area = pygame.Rect(20, 70, WIDTH - 40, HEIGHT - 90)
        self._reset_play_session()

    def _reset_play_session(self) -> None:
        self.player = Player(self.play_area.centerx, self.play_area.centery)
        self.coins = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.exit = ExitZone((self.play_area.right - 60, self.play_area.bottom - 60))

        for _ in range(COIN_COUNT):
            self.coins.add(Coin(self._random_free_pos()))

        axes = ["x", "y"] * (ENEMY_COUNT // 2 + 1)
        for i in range(ENEMY_COUNT):
            self.enemies.add(Enemy(self._random_free_pos(), axes[i % len(axes)]))

        self.score = 0
        self.coins_collected = 0
        self.time_left_ms = TIME_LIMIT_SEC * 1000
        self.win = False
        self.lose_reason = ""
        self.exit.active = False

    def _random_free_pos(self) -> Tuple[int, int]:
        for _ in range(50):
            x = random.randint(self.play_area.left + 30, self.play_area.right - 30)
            y = random.randint(self.play_area.top + 30, self.play_area.bottom - 30)
            r = pygame.Rect(x - 16, y - 16, 32, 32)
            if not r.colliderect(self.player.rect):
                return (x, y)
        return (self.play_area.centerx, self.play_area.centery)

    def run(self) -> None:
        while True:
            dt = self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit(0)
                self._handle_event(event)

            self._update(dt)
            self._draw()
            pygame.display.flip()

    def _handle_event(self, event: pygame.event.Event) -> None:
        if self.state == GameState.MENU:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.state = GameState.NAME_INPUT
                self.input_buffer = ""

        elif self.state == GameState.NAME_INPUT:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and self.input_buffer.strip():
                    self.nickname = self.input_buffer.strip()[:32]
                    self.state = GameState.PLAYING
                    self._reset_play_session()
                elif event.key == pygame.K_BACKSPACE:
                    self.input_buffer = self.input_buffer[:-1]
                elif event.key == pygame.K_ESCAPE:
                    self.state = GameState.MENU
                elif event.unicode and event.unicode.isprintable() and len(self.input_buffer) < 24:
                    self.input_buffer += event.unicode

        elif self.state == GameState.GAME_OVER:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.state = GameState.NAME_INPUT
                    self.input_buffer = self.nickname
                elif event.key == pygame.K_m:
                    self.state = GameState.MENU
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)

    def _update(self, dt: int) -> None:
        if self.state != GameState.PLAYING:
            return

        keys = pygame.key.get_pressed()
        self.player.update(keys, self.play_area)

        for enemy in self.enemies:
            enemy.update(self.play_area)

        hit_coins = pygame.sprite.spritecollide(self.player, self.coins, dokill=True)
        for _ in hit_coins:
            self.coins_collected += 1
            self.score += COIN_VALUE

        if self.coins_collected >= COINS_TO_WIN:
            self.exit.activate()

        now = pygame.time.get_ticks()
        for enemy in self.enemies:
            if self.player.rect.colliderect(enemy.rect):
                if self.player.hurt(now):
                    if self.player.health <= 0:
                        self._end_game(False, "Здоровье закончилось")

        self.time_left_ms -= dt
        if self.time_left_ms <= 0:
            self._end_game(False, "Время вышло")
            return

        if self.exit.active and self.player.rect.colliderect(self.exit.rect):
            self._end_game(True, "Вы дошли до выхода!")
            return

    def _end_game(self, won: bool, reason: str) -> None:
        if self.state != GameState.PLAYING:
            return
        self.win = won
        self.lose_reason = reason
        self.leaderboard.save_score(self.nickname, self.score)
        self.state = GameState.GAME_OVER

    def _draw(self) -> None:
        self.screen.fill(BG)
        hint = self._hint_for_state()
        self._draw_hint_bar(hint)

        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.NAME_INPUT:
            self._draw_name_input()
        elif self.state == GameState.PLAYING:
            self._draw_playing()
        elif self.state == GameState.GAME_OVER:
            self._draw_game_over()

    def _hint_for_state(self) -> str:
        if self.state == GameState.MENU:
            return "Enter / Пробел — начать | Стрелки — движение | Цель: монеты и выход"
        if self.state == GameState.NAME_INPUT:
            return "Введите ник и нажмите Enter | Esc — назад в меню"
        if self.state == GameState.PLAYING:
            extra = " | Выход открыт!" if self.exit.active else ""
            return (
                f"Монеты: {self.coins_collected}/{COINS_TO_WIN} | "
                f"Очки: {self.score} | HP: {self.player.health}{extra}"
            )
        return "R — сыграть снова | M — меню | Esc — выход"

    def _draw_hint_bar(self, text: str) -> None:
        pygame.draw.rect(self.screen, PANEL, (0, 0, WIDTH, 58))
        surf = self.font_sm.render(text, True, TEXT)
        self.screen.blit(surf, (16, 18))

    def _draw_menu(self) -> None:
        title = self.font_lg.render("Сбор монет", True, ACCENT)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 140)))

        lines = [
            "Добро пожаловать в зимнюю аркаду!",
            "",
            "Управление: стрелки ← ↑ → ↓",
            f"Соберите {COINS_TO_WIN} монет — откроется выход (зелёный квадрат).",
            "Дойдите до выхода, чтобы победить.",
            f"У вас {TIME_LIMIT_SEC} сек и 3 жизни.",
            "Красные враги отнимают здоровье.",
            "Проигрыш: 0 HP или время = 0.",
            "",
            "Нажмите Enter или Пробел, чтобы ввести ник",
        ]
        y = 200
        for line in lines:
            surf = self.font.render(line, True, TEXT)
            self.screen.blit(surf, surf.get_rect(center=(WIDTH // 2, y)))
            y += 34

    def _draw_name_input(self) -> None:
        t = self.font_lg.render("Ваш никнейм", True, ACCENT)
        self.screen.blit(t, t.get_rect(center=(WIDTH // 2, 220)))
        box = pygame.Rect(WIDTH // 2 - 200, 280, 400, 48)
        pygame.draw.rect(self.screen, PANEL, box, border_radius=8)
        pygame.draw.rect(self.screen, ACCENT, box, 2, border_radius=8)
        txt = self.font.render(self.input_buffer + "_", True, TEXT)
        self.screen.blit(txt, (box.x + 12, box.y + 10))
        sub = self.font_sm.render("Enter — начать игру", True, TEXT)
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 360)))

    def _draw_playing(self) -> None:
        pygame.draw.rect(self.screen, (35, 50, 75), self.play_area, border_radius=8)
        pygame.draw.rect(self.screen, (60, 80, 110), self.play_area, 2, border_radius=8)

        for coin in self.coins:
            self.screen.blit(coin.image, coin.rect)
        for enemy in self.enemies:
            self.screen.blit(enemy.image, enemy.rect)

        if self.exit.active:
            tint = self.exit.image.copy()
            self.screen.blit(tint, self.exit.rect)
        else:
            locked = self.font_sm.render("Выход", True, (80, 90, 110))
            self.screen.blit(locked, locked.get_rect(center=self.exit.rect.center))

        self.player.draw(self.screen)

        secs = max(0, self.time_left_ms // 1000)
        timer = self.font.render(f"Время: {secs} с", True, TEXT)
        self.screen.blit(timer, (WIDTH - 150, 62))

        if self.player.is_invulnerable(pygame.time.get_ticks()):
            flash = self.font_sm.render("Неуязвимость!", True, ACCENT)
            self.screen.blit(flash, (WIDTH // 2 - 60, 62))

    def _draw_game_over(self) -> None:
        color = GOOD if self.win else BAD
        headline = "Победа!" if self.win else "Поражение"
        title = self.font_lg.render(headline, True, color)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))

        info_lines = [
            f"Игрок: {self.nickname}",
            f"Счёт: {self.score}",
        ]
        if not self.win and self.lose_reason:
            info_lines.append(self.lose_reason)

        y = 160
        for line in info_lines:
            s = self.font.render(line, True, TEXT)
            self.screen.blit(s, s.get_rect(center=(WIDTH // 2, y)))
            y += 36

        y += 10
        top_title = self.font.render("Топ-5 игроков (SQLite)", True, ACCENT)
        self.screen.blit(top_title, top_title.get_rect(center=(WIDTH // 2, y)))
        y += 40

        top5 = self.leaderboard.get_top5()
        if not top5:
            empty = self.font_sm.render("Пока нет записей", True, TEXT)
            self.screen.blit(empty, empty.get_rect(center=(WIDTH // 2, y)))
            y += 30
        else:
            for i, (name, score, played_at) in enumerate(top5, 1):
                row = f"{i}. {name} — {score} очк. ({played_at[:16]})"
                s = self.font_sm.render(row, True, TEXT)
                self.screen.blit(s, s.get_rect(center=(WIDTH // 2, y)))
                y += 28

        footer = self.font_sm.render("R — повтор | M — меню | Esc — выход", True, TEXT)
        self.screen.blit(footer, footer.get_rect(center=(WIDTH // 2, HEIGHT - 40)))


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
