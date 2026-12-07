import pygame


class Command:
    def execute(self, actor):
        raise NotImplementedError


class MoveCommand(Command):
    def __init__(self, dx, dy):
        self.dx = dx
        self.dy = dy

    def execute(self, actor):
        actor.add_move_input(self.dx, self.dy)


class AttackCommand(Command):
    def execute(self, actor):
        actor.request_attack()


HOLD_BINDINGS = {
    pygame.K_LEFT: MoveCommand(-1, 0),
    pygame.K_RIGHT: MoveCommand(1, 0),
    pygame.K_UP: MoveCommand(0, -1),
    pygame.K_DOWN: MoveCommand(0, 1),
    pygame.K_a: MoveCommand(-1, 0),
    pygame.K_d: MoveCommand(1, 0),
    pygame.K_w: MoveCommand(0, -1),
    pygame.K_s: MoveCommand(0, 1),
}

PRESS_BINDINGS = {
    pygame.K_SPACE: AttackCommand(),
    pygame.K_j: AttackCommand(),
}


class InputHandler:
    def __init__(self):
        self.hold_bindings = HOLD_BINDINGS
        self.press_bindings = PRESS_BINDINGS

    def commands_for_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in self.press_bindings:
            return [self.press_bindings[event.key]]
        return []

    def commands_for_held_keys(self, pressed):
        return [cmd for key, cmd in self.hold_bindings.items() if pressed[key]]
