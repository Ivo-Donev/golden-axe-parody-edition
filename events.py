ENEMY_HIT = "enemy_hit"
ENEMY_KNOCKED_DOWN = "enemy_knocked_down"
ENEMY_DEFEATED = "enemy_defeated"
HERO_HURT = "hero_hurt"
HERO_DIED = "hero_died"


class EventBus:
    def __init__(self):
        self.listeners = {}

    def subscribe(self, event_type, callback):
        self.listeners.setdefault(event_type, []).append(callback)

    def unsubscribe(self, event_type, callback):
        if callback in self.listeners.get(event_type, []):
            self.listeners[event_type].remove(callback)

    def emit(self, event_type, **data):
        for callback in list(self.listeners.get(event_type, [])):
            callback(**data)
