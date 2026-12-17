import settings


class HeroState:
    name = "base"
    is_attack = False

    def enter(self, hero):
        pass

    def update(self, hero, dt):
        return None


class IdleState(HeroState):
    name = "idle"

    def update(self, hero, dt):
        if hero.attack_requested:
            return AttackState()
        if hero.move_x or hero.move_y:
            return WalkState()
        return None


class WalkState(HeroState):
    name = "walk"

    def update(self, hero, dt):
        if hero.attack_requested:
            return AttackState()
        if not (hero.move_x or hero.move_y):
            return IdleState()
        hero.move(dt)
        return None


class AttackState(HeroState):
    is_attack = True

    def __init__(self, step=0):
        self.step = step
        self.name = f"attack {step + 1}"

    def enter(self, hero):
        self.timer = 0.0
        self.next_queued = False
        hero.combo_step = self.step
        hero.current_move = settings.COMBO[self.step]
        hero.hit_targets.clear()

    def update(self, hero, dt):
        self.timer += dt
        move = hero.current_move
        has_next = self.step + 1 < len(settings.COMBO)
        if hero.attack_requested and has_next:
            self.next_queued = True

        hero.attack_active = move["active_from"] <= self.timer <= move["active_to"]

        if self.next_queued and self.timer > move["active_to"]:
            hero.attack_active = False
            return AttackState(self.step + 1)
        if self.timer >= move["duration"]:
            hero.attack_active = False
            return IdleState()
        return None
