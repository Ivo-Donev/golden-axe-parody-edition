import pygame

import events
import settings
from commands import InputHandler
from enemy import Enemy
from hero import Hero
from score import HudMessages, Score
from ui import draw_centered_text, draw_health_bar, draw_text, dim_screen


class Scene:
    def handle_event(self, game, event):
        pass

    def update(self, game, dt):
        pass

    def draw(self, game, surface):
        pass


class MenuScene(Scene):
    def handle_event(self, game, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_RETURN:
            game.change_scene(PlayScene())
        elif event.key == pygame.K_ESCAPE:
            game.running = False

    def draw(self, game, surface):
        surface.fill(settings.COLOR_SKY)
        center = settings.SCREEN_WIDTH // 2
        draw_centered_text(surface, game.big_font, settings.TITLE, (center, 170), settings.COLOR_HERO_ATTACK)
        draw_centered_text(surface, game.font, "Enter - start", (center, 290))
        draw_centered_text(surface, game.font, "Esc - exit", (center, 320))
        draw_centered_text(surface, game.font,
                           "WASD / arrows to move, Space / J to hit, hit 3 times in a row for a combo",
                           (center, 420))


class PlayScene(Scene):
    def __init__(self):
        self.event_bus = events.EventBus()
        self.input = InputHandler()
        self.hero = Hero(220, 420, self.event_bus)
        self.enemies = pygame.sprite.Group(Enemy(640, 410, self.event_bus))
        self.score = Score(self.event_bus)
        self.messages = HudMessages(self.event_bus)
        self.time_alive = 0.0
        self.hero_died = False
        self.event_bus.subscribe(events.HERO_DIED, self.on_hero_died)

    def on_hero_died(self):
        self.hero_died = True

    def handle_event(self, game, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            game.change_scene(PauseScene(self))
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            game.show_hitboxes = not game.show_hitboxes
        for command in self.input.commands_for_event(event):
            command.execute(self.hero)

    def update(self, game, dt):
        pressed = pygame.key.get_pressed()
        for command in self.input.commands_for_held_keys(pressed):
            command.execute(self.hero)

        self.time_alive += dt
        self.hero.update(dt)
        self.enemies.update(dt)
        self.check_hits()
        self.check_enemy_contact()
        self.messages.update(dt)

        if self.hero_died:
            game.change_scene(GameOverScene(self))

    def check_hits(self):
        hitbox = self.hero.attack_hitbox()
        if hitbox is None:
            return
        move = self.hero.current_move
        for enemy in self.enemies:
            if not enemy.can_be_hit() or enemy in self.hero.hit_targets:
                continue
            same_depth = abs(enemy.y - self.hero.y) <= settings.ATTACK_DEPTH_TOLERANCE
            if same_depth and hitbox.colliderect(enemy.rect):
                enemy.take_hit(move["damage"], self.hero.facing, move["knockdown"],
                               self.hero.combo_step + 1)
                self.hero.hit_targets.add(enemy)

    def check_enemy_contact(self):
        for enemy in self.enemies:
            if not enemy.is_dangerous():
                continue
            same_depth = abs(enemy.y - self.hero.y) <= settings.ATTACK_DEPTH_TOLERANCE
            if same_depth and self.hero.rect.colliderect(enemy.rect):
                push = 1 if self.hero.x >= enemy.x else -1
                self.hero.take_damage(settings.ENEMY_TOUCH_DAMAGE, push)

    def draw_background(self, surface):
        surface.fill(settings.COLOR_SKY)
        floor = pygame.Rect(0, settings.FLOOR_TOP - 40, settings.SCREEN_WIDTH,
                            settings.SCREEN_HEIGHT - settings.FLOOR_TOP + 40)
        pygame.draw.rect(surface, settings.COLOR_FLOOR, floor)
        for y in range(settings.FLOOR_TOP, settings.SCREEN_HEIGHT, 40):
            pygame.draw.line(surface, settings.COLOR_FLOOR_LINE, (0, y), (settings.SCREEN_WIDTH, y))

    def draw(self, game, surface):
        self.draw_background(surface)

        actors = [self.hero, *self.enemies]
        for actor in sorted(actors, key=lambda a: a.y):
            actor.draw(surface)

        for enemy in self.enemies:
            if not enemy.defeated:
                draw_health_bar(surface, enemy.rect.left, enemy.rect.top - 14,
                                enemy.rect.width, 6, enemy.hp, enemy.max_hp)

        draw_health_bar(surface, 20, 20, 220, 16, self.hero.hp, settings.HERO_MAX_HP)
        draw_text(surface, game.font, f"Score: {self.score.points}", (20, 44))
        draw_text(surface, game.font, f"Hits: {self.score.hits}", (20, 68))
        draw_text(surface, game.font, f"State: {self.hero.state.name}", (20, 92))
        self.messages.draw(surface, game.big_font)
        draw_text(surface, game.font,
                  "WASD to Move ; Space/J to Hit - F1 shows the enemy hitbox ; Esc / P to pause",
                  (20, settings.SCREEN_HEIGHT - 30))

        if game.show_hitboxes:
            for enemy in self.enemies:
                pygame.draw.rect(surface, settings.COLOR_ENEMY_HIT, enemy.rect, 1)
            hitbox = self.hero.attack_hitbox()
            if hitbox:
                pygame.draw.rect(surface, settings.COLOR_HITBOX, hitbox, 2)


class PauseScene(Scene):
    def __init__(self, play_scene):
        self.play_scene = play_scene

    def handle_event(self, game, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_p):
            game.change_scene(self.play_scene)
        elif event.key == pygame.K_q:
            game.change_scene(MenuScene())

    def draw(self, game, surface):
        self.play_scene.draw(game, surface)
        dim_screen(surface)
        center = settings.SCREEN_WIDTH // 2
        draw_centered_text(surface, game.big_font, "PAUSED", (center, 200))
        draw_centered_text(surface, game.font, "Esc / P - continue", (center, 280))
        draw_centered_text(surface, game.font, "Q - back to menu", (center, 310))


class GameOverScene(Scene):
    def __init__(self, play_scene):
        self.play_scene = play_scene

    def handle_event(self, game, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_RETURN:
            game.change_scene(PlayScene())
        elif event.key == pygame.K_ESCAPE:
            game.change_scene(MenuScene())

    def draw(self, game, surface):
        self.play_scene.draw(game, surface)
        dim_screen(surface)
        center = settings.SCREEN_WIDTH // 2
        play = self.play_scene
        score = play.score
        draw_centered_text(surface, game.big_font, "GAME OVER", (center, 150), settings.COLOR_ENEMY)
        draw_centered_text(surface, game.font, f"Score: {score.points}", (center, 220))
        draw_centered_text(surface, game.font, f"Hits: {score.hits}", (center, 250))
        draw_centered_text(surface, game.font, f"Best combo: {score.best_combo}", (center, 280))
        draw_centered_text(surface, game.font, f"Knockdowns: {score.knockdowns}   K.O.: {score.defeated}", (center, 310))
        draw_centered_text(surface, game.font, f"Time: {play.time_alive:.1f} s", (center, 340))
        draw_centered_text(surface, game.font, "Enter - play again    Esc - menu", (center, 400))
