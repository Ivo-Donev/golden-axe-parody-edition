import pygame

import settings


def draw_health_bar(surface, x, y, width, height, current, maximum):
    pygame.draw.rect(surface, settings.COLOR_HP_BACK, (x, y, width, height), border_radius=3)
    if maximum > 0 and current > 0:
        filled = int(width * current / maximum)
        pygame.draw.rect(surface, settings.COLOR_HP_FRONT, (x, y, filled, height), border_radius=3)


def draw_text(surface, font, text, pos, color=settings.COLOR_TEXT):
    surface.blit(font.render(text, True, color), pos)
