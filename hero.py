import pygame

import events
import settings
from states import IdleState


class Hero(pygame.sprite.Sprite):
    def __init__(self, x, y, event_bus):
        super().__init__()
        self.event_bus = event_bus
        self.x = float(x)
        self.y = float(y)
        self.facing = 1
        self.hp = settings.HERO_MAX_HP

        self.move_x = 0
        self.move_y = 0
        self.attack_requested = False

        self.attack_active = False
        self.hit_targets = set()
        self.combo_step = 0
        self.current_move = settings.COMBO[0]
        self.hurt_timer = 0.0

        self.state = IdleState()
        self.state.enter(self)

        self.image = pygame.Surface(settings.HERO_SIZE)
        self.rect = self.image.get_rect(midbottom=(self.x, self.y))

    def add_move_input(self, dx, dy):
        self.move_x += dx
        self.move_y += dy

    def request_attack(self):
        self.attack_requested = True

    def take_damage(self, damage, push_direction):
        if self.hurt_timer > 0 or self.hp <= 0:
            return
        self.hp = max(0, self.hp - damage)
        self.hurt_timer = settings.HERO_HURT_TIME
        self.x += push_direction * settings.HERO_HURT_KNOCKBACK
        self.keep_on_floor()
        self.event_bus.emit(events.HERO_HURT, damage=damage, hp=self.hp)
        if self.hp == 0:
            self.event_bus.emit(events.HERO_DIED)

    def keep_on_floor(self):
        half_w = settings.HERO_SIZE[0] / 2
        self.x = max(half_w, min(settings.SCREEN_WIDTH - half_w, self.x))
        self.y = max(settings.FLOOR_TOP, min(settings.FLOOR_BOTTOM, self.y))

    def move(self, dt):
        dx = max(-1, min(1, self.move_x))
        dy = max(-1, min(1, self.move_y))
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        if dx:
            self.facing = 1 if dx > 0 else -1
        self.x += dx * settings.HERO_SPEED * dt
        self.y += dy * settings.HERO_SPEED * 0.6 * dt
        self.keep_on_floor()

    def update(self, dt):
        if self.hurt_timer > 0:
            self.hurt_timer -= dt
        new_state = self.state.update(self, dt)
        if new_state is not None:
            self.state = new_state
            self.state.enter(self)
        self.move_x = 0
        self.move_y = 0
        self.attack_requested = False
        self.rect.midbottom = (round(self.x), round(self.y))

    def attack_hitbox(self):
        if not self.attack_active:
            return None
        width = self.current_move["range"]
        height = settings.HERO_SIZE[1] // 2
        if self.facing == 1:
            left = self.rect.right
        else:
            left = self.rect.left - width
        top = self.rect.top + settings.HERO_SIZE[1] // 5
        return pygame.Rect(left, top, width, height)

    def draw(self, surface):
        pygame.draw.ellipse(
            surface, settings.COLOR_SHADOW,
            (self.rect.left - 4, self.rect.bottom - 8, self.rect.width + 8, 16),
        )
        if self.hurt_timer > 0 and int(self.hurt_timer * 12) % 2 == 0:
            return
        color = settings.COLOR_HERO_ATTACK if self.state.is_attack else settings.COLOR_HERO
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        eye_x = self.rect.centerx + self.facing * 12
        pygame.draw.circle(surface, (20, 20, 30), (eye_x, self.rect.top + 18), 5)
        hitbox = self.attack_hitbox()
        if hitbox:
            pygame.draw.rect(surface, settings.COLOR_HERO_ATTACK, hitbox.inflate(0, -30), border_radius=4)
