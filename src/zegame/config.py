from importlib.resources import files
from types import SimpleNamespace

import nova
import pygame

from ddframework.gridlayout import GridLayout

TITLE = 'ZeGame'
SCREEN = pygame.Rect(0, 0, 640, 360)
WINDOW = pygame.Rect(0, 0, 1280, 720)
FPS = 60

ASSETS = files('zegame.assets')

PLAY_AUDIO = False  # FIXME

ROWS, COLUMNS = 22, 16
TILESIZE = 16

PLAYER_SPEED = 100
PLAYER_INITIAL_POS = (SCREEN.centerx, 3 * (SCREEN.height / 4))
PLAYER_CATCH_RADIUS = 48

DEFAULT_SHOOT_COOLDOWN = 0.25
BALL_NO_INITIAL = 3
BALL_SPEED_INITIAL = 250
BALL_CAPTURE_DISTANCE = TILESIZE
BALL_HEALTH_INITIAL = 10
BALL_DAMAGE_INITIAL = 10

MOB_MARCH_STEP = 8
MOB_MARCH_COOLDOWN = 5
MOB_HEALTH_INITIAL = 30
MOB_DAMAGE_INITIAL = 10
MOB_LOOT_DROP_CHANCE = 0.20

SQUADRON_ROWS = 5
SQUARDON_COLUMNS = 10

ZE_ELASTIC_MATERIAL = nova.Material(restitution=1.0, friction=0.0)

pygame.font.init()

# basefont = ASSETS / 'DSEG14Classic-Regular.ttf'
basefont = ASSETS / 'Kenney Mini Square Mono.ttf'
FONTS = SimpleNamespace(
    tiny=pygame.font.Font(basefont, 6),
    small=pygame.font.Font(basefont, 8),
    normal=pygame.font.Font(basefont, 11),
    large=pygame.font.Font(basefont, 16),
    larger=pygame.font.Font(basefont, 24),
    huge=pygame.font.Font(basefont, 32),
    giant=pygame.font.Font(basefont, 64),
)

COLORS = SimpleNamespace(
    background=pygame.Color('darkslategrey'),
    default=pygame.Color('limegreen'),
)

WALLS = {
    'nw': '18-0',
    'n':  '19-0',
    'ne': '20-0',
    'w':  '18-1',
    'e':  '20-1',
    'sw': '18-2',
    's':  '19-2',
    'se': '20-2',
}

MOBS_COLOR = [
    '4-0', '5-0', '6-0', '7-0', '8-0', '9-0', '10-0', '11-0', '12-0', '13-0', '14-0', '15-0',
    '4-1', '5-1', '6-1', '7-1', '8-1', '9-1', '10-1', '11-1', '12-1',
]

MOBS_1BIT = [
    '24-0', '25-0', '26-0', '27-0', '28-0', '29-0', '30-0', '31-0',
    '24-1', '25-1', '26-1', '27-1', '28-1', '29-1', '30-1', '31-1',
    '24-2', '25-2', '26-2', '27-2', '28-2', '29-2', '30-2', '31-2',
    '24-3', '25-3', '26-3', '27-3', '28-3', '29-3', '30-3', '31-3',
    '24-4', '25-4', '26-4', '27-4', '28-4', '29-4', '30-4', '31-4',
    '24-5', '25-5', '26-5', '27-5', '28-5', '29-5', '30-5', '31-5',
    '24-6', '25-6', '26-6', '27-6', '28-6', '29-6', '30-6', '31-6',
    '24-7', '25-7', '26-7', '27-7', '28-7', '29-7', '30-7', '31-7',
    '24-8', '25-8', '26-8', '27-8', '28-8', '29-8', '30-8', '31-8',
    '24-9', '25-9', '26-9', '27-9', '28-9', '29-9', '30-9', '31-9',
]

CURSORS_1BIT = [
    '20-14', '21-14', '22-14', '23-14', '24-14', '25-14', '26-14', '27-14', '28-14', '29-14', '30-14', '31-14',
]

DEFAULT_CURSOR = 1

BALLS_1BIT = [
    '5-24', '6-24', '7-24', '8-24',
]

CARDS = [
    '20-16', '21-16', '22-16', '23-16', '24-16', '25-16', '26-16', '27-16', '28-16', '29-16', '30-16', '31-16',
    '20-17', '21-17', '22-17', '23-17', '24-17', '25-17', '26-17', '27-17', '28-17', '29-17', '30-17', '31-17',
    '20-18', '21-18', '22-18', '23-18', '24-18', '25-18', '26-18', '27-18', '28-18', '29-18', '30-18', '31-18',
    '20-19', '21-19', '22-19', '23-19', '24-19', '25-19', '26-19', '27-19', '28-19', '29-19', '30-19', '31-19',
]

BONUS_DROPS = {
    'armor': [
        '1-22', '2-22', '3-22', '4-22', '5-22', '6-22', '7-22', '8-22', '9-22', '10-22',
        '1-23', '2-23', '3-23', '4-23', '5-23', '6-23', '7-23', '8-23', '9-23', '10-23',
        '5-24', '6-24', '7-24', '8-24',
        '5-25', '6-25', '7-25', '8-25',
        '5-26', '6-26', '7-26', '8-26',

    ],
    'player-powerups': [
        '0-24', '1-24', '2-24', '3-24', '4-24',
        '0-25', '1-25', '2-25', '3-25', '4-25',
        '0-26', '1-26', '2-26', '3-26', '4-26',
        '0-27', '1-27', '2-27', '3-27', '4-27',
        '0-28', '1-28', '2-28', '3-28', '4-28',
        '0-29', '1-29', '2-29', '3-29', '4-29',
        '0-30', '1-30', '2-30', '3-30', '4-30',
        '0-31', '1-31', '2-31', '3-31', '4-31',
    ],
    'ball-powerups': [
        '5-27', '6-27', '7-27', '8-27', '9-27',
        '5-28', '6-28', '7-28', '8-28', '9-28',
        '5-29', '6-29', '7-29', '8-29', '9-29',
        '5-30', '6-30', '7-30', '8-30', '9-30',
    ],
    'score': [
        '12-24', '13-24', '10-25', '11-25', '12-25',
        '13-27', '14-27', '15-27', '16-27',
        '13-28', '14-28', '15-28', '16-28',
        '13-29', '14-29', '15-29', '16-29',
        '17-22', '18-22', '19-22',
        '17-23', '18-23', '19-23',
        '11-28',
    ],
    'poison': [
        '17-24', '18-24', '19-24',
        '23-22',
    ],
    'health': [
        '24-22', '25-22', '26-22', '27-22',
        '24-23', '25-23', '26-23', '27-23',
    ]
}

MARCHING_SOUNDS = [
    'marching-001', 'marching-002', 'marching-003', 'marching-004', 'marching-005', 'marching-006',
    'marching-007', 'marching-008', 'marching-009', 'marching-010', 'marching-011', 'marching-012',
    'marching-013', 'marching-014', 'marching-015', 'marching-016', 'marching-017', 'marching-018',
    'marching-019', 'marching-020', 'marching-021', 'marching-022', 'marching-023', 'marching-024',
    'marching-025', 'marching-026', 'marching-027', 'marching-028', 'marching-029', 'marching-030',
]

