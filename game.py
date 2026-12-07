import pygame

import settings
from commands import InputHandler
from enemy import Enemy
from hero import Hero
from ui import draw_health_bar, draw_text


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.DOUBLEBUF
        )
        pygame.display.set_caption(settings.TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 26)
        self.running = True
        self.show_hitboxes = settings.DEBUG_HITBOXES

        self.input = InputHandler()
        self.hero = Hero(220, 420)
        self.enemies = pygame.sprite.Group(Enemy(640, 410))
        self.hits_landed = 0

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
                self.show_hitboxes = not self.show_hitboxes
            for command in self.input.commands_for_event(event):
                command.execute(self.hero)

        pressed = pygame.key.get_pressed()
        for command in self.input.commands_for_held_keys(pressed):
            command.execute(self.hero)

    def update(self, dt):
        self.hero.update(dt)
        self.enemies.update(dt)
        self.check_hits()

    def check_hits(self):
        hitbox = self.hero.attack_hitbox()
        if hitbox is None:
            return
        for enemy in self.enemies:
            if enemy.defeated or enemy in self.hero.hit_targets:
                continue
            same_depth = abs(enemy.y - self.hero.y) <= settings.ATTACK_DEPTH_TOLERANCE
            if same_depth and hitbox.colliderect(enemy.rect):
                enemy.take_hit(settings.ATTACK_DAMAGE, self.hero.facing)
                self.hero.hit_targets.add(enemy)
                self.hits_landed += 1

    def draw_background(self):
        self.screen.fill(settings.COLOR_SKY)
        floor = pygame.Rect(0, settings.FLOOR_TOP - 40, settings.SCREEN_WIDTH,
                            settings.SCREEN_HEIGHT - settings.FLOOR_TOP + 40)
        pygame.draw.rect(self.screen, settings.COLOR_FLOOR, floor)
        for y in range(settings.FLOOR_TOP, settings.SCREEN_HEIGHT, 40):
            pygame.draw.line(self.screen, settings.COLOR_FLOOR_LINE, (0, y), (settings.SCREEN_WIDTH, y))

    def draw(self):
        self.draw_background()

        actors = [self.hero, *self.enemies]
        for actor in sorted(actors, key=lambda a: a.y):
            actor.draw(self.screen)

        for enemy in self.enemies:
            if not enemy.defeated:
                draw_health_bar(self.screen, enemy.rect.left, enemy.rect.top - 14,
                                enemy.rect.width, 6, enemy.hp, enemy.max_hp)

        draw_health_bar(self.screen, 20, 20, 220, 16, self.hero.hp, settings.HERO_MAX_HP)
        draw_text(self.screen, self.font, f"Hits: {self.hits_landed}", (20, 44))
        draw_text(self.screen, self.font, f"State: {self.hero.state.name}", (20, 68))
        draw_text(self.screen, self.font,
                  "WASD to Move ; Space/J to Hit - F1 shows the enemy hitbox ; Esc to exit",
                  (20, settings.SCREEN_HEIGHT - 30))

        if self.show_hitboxes:
            for enemy in self.enemies:
                pygame.draw.rect(self.screen, settings.COLOR_ENEMY_HIT, enemy.rect, 1)
            hitbox = self.hero.attack_hitbox()
            if hitbox:
                pygame.draw.rect(self.screen, settings.COLOR_HITBOX, hitbox, 2)

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
