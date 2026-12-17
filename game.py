import pygame

import settings
from scenes import MenuScene


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.DOUBLEBUF
        )
        pygame.display.set_caption(settings.TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 26)
        self.big_font = pygame.font.Font(None, 64)
        self.running = True
        self.show_hitboxes = settings.DEBUG_HITBOXES
        self.scene = MenuScene()

    def change_scene(self, scene):
        self.scene = scene

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            else:
                self.scene.handle_event(self, event)

    def run(self):
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000.0
            self.handle_events()
            self.scene.update(self, dt)
            self.scene.draw(self, self.screen)
            pygame.display.flip()
        pygame.quit()
