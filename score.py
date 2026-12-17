import events
import settings
from ui import draw_centered_text


class Score:
    def __init__(self, event_bus):
        self.points = 0
        self.hits = 0
        self.best_combo = 0
        self.knockdowns = 0
        self.defeated = 0
        event_bus.subscribe(events.ENEMY_HIT, self.on_enemy_hit)
        event_bus.subscribe(events.ENEMY_KNOCKED_DOWN, self.on_knockdown)
        event_bus.subscribe(events.ENEMY_DEFEATED, self.on_defeated)

    def on_enemy_hit(self, enemy, damage, combo):
        self.hits += 1
        self.points += damage * combo
        self.best_combo = max(self.best_combo, combo)

    def on_knockdown(self, enemy):
        self.knockdowns += 1
        self.points += settings.POINTS_KNOCKDOWN

    def on_defeated(self, enemy):
        self.defeated += 1
        self.points += settings.POINTS_DEFEAT


class HudMessages:
    def __init__(self, event_bus):
        self.text = ""
        self.color = settings.COLOR_TEXT
        self.timer = 0.0
        event_bus.subscribe(events.ENEMY_HIT, self.on_enemy_hit)
        event_bus.subscribe(events.ENEMY_KNOCKED_DOWN, self.on_knockdown)
        event_bus.subscribe(events.ENEMY_DEFEATED, self.on_defeated)
        event_bus.subscribe(events.HERO_HURT, self.on_hero_hurt)
        event_bus.subscribe(events.HERO_DIED, self.on_hero_died)

    def show(self, text, color):
        self.text = text
        self.color = color
        self.timer = settings.HUD_MESSAGE_TIME

    def on_enemy_hit(self, enemy, damage, combo):
        if combo > 1:
            self.show(f"COMBO x{combo}", settings.COLOR_HERO_ATTACK)

    def on_knockdown(self, enemy):
        self.show("KNOCKDOWN!", settings.COLOR_HERO_ATTACK)

    def on_defeated(self, enemy):
        self.show("K.O.!", settings.COLOR_HP_FRONT)

    def on_hero_hurt(self, damage, hp):
        self.show(f"-{damage} HP", settings.COLOR_ENEMY)

    def on_hero_died(self):
        self.timer = 0.0

    def update(self, dt):
        if self.timer > 0:
            self.timer -= dt

    def draw(self, surface, font):
        if self.timer > 0:
            draw_centered_text(surface, font, self.text, (settings.SCREEN_WIDTH // 2, 120), self.color)
