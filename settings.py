SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FPS = 60
TITLE = "Golden Axe Parody Version"

FLOOR_TOP = 300
FLOOR_BOTTOM = 500

COLOR_SKY = (40, 44, 72)
COLOR_FLOOR = (92, 74, 56)
COLOR_FLOOR_LINE = (110, 90, 68)
COLOR_HERO = (70, 140, 220)
COLOR_HERO_ATTACK = (240, 200, 80)
COLOR_ENEMY = (190, 70, 70)
COLOR_ENEMY_HIT = (255, 255, 255)
COLOR_SHADOW = (40, 32, 24)
COLOR_TEXT = (235, 235, 235)
COLOR_HP_BACK = (60, 20, 20)
COLOR_HP_FRONT = (80, 200, 90)
COLOR_HITBOX = (255, 230, 0)

HERO_SPEED = 220
HERO_SIZE = (48, 96)
HERO_MAX_HP = 100
HERO_HURT_TIME = 0.8
HERO_HURT_KNOCKBACK = 40

COMBO = [
    {"duration": 0.30, "active_from": 0.08, "active_to": 0.18, "range": 52, "damage": 12, "knockdown": False},
    {"duration": 0.32, "active_from": 0.08, "active_to": 0.20, "range": 56, "damage": 15, "knockdown": False},
    {"duration": 0.50, "active_from": 0.14, "active_to": 0.28, "range": 68, "damage": 30, "knockdown": True},
]
ATTACK_DEPTH_TOLERANCE = 24

ENEMY_SIZE = (52, 100)
ENEMY_MAX_HP = 100
ENEMY_HIT_FLASH = 0.12
ENEMY_KNOCKBACK = 18
ENEMY_RESPAWN_TIME = 2.0
ENEMY_KNOCKDOWN_TIME = 1.2
ENEMY_KNOCKDOWN_PUSH = 90
ENEMY_TOUCH_DAMAGE = 10

DEBUG_HITBOXES = False
