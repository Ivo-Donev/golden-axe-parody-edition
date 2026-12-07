import settings


class HeroState:
    name = "base"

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
    name = "attack"

    def enter(self, hero):
        self.timer = 0.0
        hero.hit_targets.clear()

    def update(self, hero, dt):
        self.timer += dt
        hero.attack_active = (
            settings.ATTACK_ACTIVE_FROM <= self.timer <= settings.ATTACK_ACTIVE_TO
        )
        if self.timer >= settings.ATTACK_DURATION:
            hero.attack_active = False
            return IdleState()
        return None
