"""Player character: movement and collision."""

from __future__ import annotations

import pygame
from pygame import Rect


class Player(pygame.sprite.Sprite):
    """Main character controlled with arrow keys."""

    WIDTH = 36
    HEIGHT = 36
    SPEED = 5

    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.image = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self.image.fill((70, 130, 220))
        pygame.draw.rect(self.image, (40, 80, 160), self.image.get_rect(), 2)
        self.rect = self.image.get_rect(center=(x, y))
        self.health = 3
        self.invulnerable_until = 0

    def update(self, keys: pygame.key.ScancodeWrapper, bounds: Rect) -> None:
        dx = dy = 0
        if keys[pygame.K_LEFT]:
            dx -= self.SPEED
        if keys[pygame.K_RIGHT]:
            dx += self.SPEED
        if keys[pygame.K_UP]:
            dy -= self.SPEED
        if keys[pygame.K_DOWN]:
            dy += self.SPEED

        self.rect.x += dx
        self.rect.y += dy
        self.rect.clamp_ip(bounds)

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.image, self.rect)

    def is_invulnerable(self, now_ms: int) -> bool:
        return now_ms < self.invulnerable_until

    def hurt(self, now_ms: int, duration_ms: int = 1200) -> bool:
        """Returns True if damage was applied."""
        if self.is_invulnerable(now_ms):
            return False
        self.health -= 1
        self.invulnerable_until = now_ms + duration_ms
        return True
