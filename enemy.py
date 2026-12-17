import pygame

import events
import settings


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, event_bus):
        super().__init__()
        self.event_bus = event_bus
        self.spawn_x = float(x)
        self.x = float(x)
        self.y = float(y)
        self.max_hp = settings.ENEMY_MAX_HP
        self.hp = self.max_hp
        self.flash_timer = 0.0
        self.defeated = False
        self.respawn_timer = 0.0
        self.knockdown_timer = 0.0
        self.image = pygame.Surface(settings.ENEMY_SIZE)
        self.rect = self.image.get_rect(midbottom=(self.x, self.y))

    def can_be_hit(self):
        return not self.defeated and self.knockdown_timer <= 0

    def is_dangerous(self):
        return self.can_be_hit()

    def take_hit(self, damage, from_direction, knockdown=False, combo=1):
        if not self.can_be_hit():
            return
        self.hp = max(0, self.hp - damage)
        self.flash_timer = settings.ENEMY_HIT_FLASH
        push = settings.ENEMY_KNOCKDOWN_PUSH if knockdown else settings.ENEMY_KNOCKBACK
        self.x += from_direction * push
        half_w = settings.ENEMY_SIZE[0] / 2
        self.x = max(half_w, min(settings.SCREEN_WIDTH - half_w, self.x))
        self.event_bus.emit(events.ENEMY_HIT, enemy=self, damage=damage, combo=combo)
        if self.hp == 0:
            self.defeated = True
            self.respawn_timer = settings.ENEMY_RESPAWN_TIME
            self.event_bus.emit(events.ENEMY_DEFEATED, enemy=self)
        elif knockdown:
            self.knockdown_timer = settings.ENEMY_KNOCKDOWN_TIME
            self.event_bus.emit(events.ENEMY_KNOCKED_DOWN, enemy=self)

    def update(self, dt):
        if self.flash_timer > 0:
            self.flash_timer -= dt
        if self.knockdown_timer > 0:
            self.knockdown_timer -= dt
        if self.defeated:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.defeated = False
                self.hp = self.max_hp
                self.x = self.spawn_x
        self.rect.midbottom = (round(self.x), round(self.y))

    def draw_lying(self, surface, color):
        body = pygame.Rect(0, 0, self.rect.height, self.rect.width // 2)
        body.midbottom = self.rect.midbottom
        pygame.draw.rect(surface, color, body, border_radius=6)

    def draw(self, surface):
        if self.defeated:
            self.draw_lying(surface, (110, 50, 50))
            return
        if self.knockdown_timer > 0:
            self.draw_lying(surface, settings.COLOR_ENEMY)
            return
        pygame.draw.ellipse(
            surface, settings.COLOR_SHADOW,
            (self.rect.left - 4, self.rect.bottom - 8, self.rect.width + 8, 16),
        )
        color = settings.COLOR_ENEMY_HIT if self.flash_timer > 0 else settings.COLOR_ENEMY
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
