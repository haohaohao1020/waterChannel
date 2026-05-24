import pygame

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
TILE_SIZE = 80
GRID_OFFSET_X = 200
GRID_OFFSET_Y = 120

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
BLUE = (50, 150, 255)
DARK_BLUE = (30, 100, 200)
LIGHT_BLUE = (100, 200, 255)
GREEN = (50, 200, 50)
RED = (255, 50, 50)
YELLOW = (255, 220, 50)
ORANGE = (255, 150, 50)
PURPLE = (150, 50, 255)
CYAN = (50, 255, 255)
PINK = (255, 100, 150)
BROWN = (139, 69, 19)
GOLD = (255, 215, 0)

PIPE_TYPES = {
    'straight': {'connections': [1, 0, 1, 0], 'name': 'Straight'},
    'curve': {'connections': [1, 1, 0, 0], 'name': 'Curve'},
    'tee': {'connections': [1, 1, 1, 0], 'name': 'Tee'},
    'cross': {'connections': [1, 1, 1, 1], 'name': 'Cross'},
    'plug': {'connections': [0, 0, 0, 0], 'name': 'Plug'},
    'source': {'connections': [0, 0, 1, 0], 'name': 'Source'},
    'sink': {'connections': [0, 1, 0, 0], 'name': 'Sink'}
}

ITEM_TYPES = {
    'lock': {'name': 'Direction Lock', 'color': GOLD, 'description': 'Lock pipe rotation'},
    'xray': {'name': 'Path X-Ray', 'color': CYAN, 'description': 'Highlight valid path'},
    'shuffle': {'name': 'Shuffle Hammer', 'color': ORANGE, 'description': 'Randomize area'},
    'repair': {'name': 'Repair Kit', 'color': GREEN, 'description': 'Fix broken pipes'},
    'steps': {'name': 'Step Boost', 'color': PURPLE, 'description': 'Add more steps'},
    'speed': {'name': 'Flow Speed', 'color': RED, 'description': 'Fast water flow'}
}

DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
OPPOSITE = [2, 3, 0, 1]

pygame.font.init()
FONT_SMALL = pygame.font.SysFont('Arial', 16)
FONT_MEDIUM = pygame.font.SysFont('Arial', 24)
FONT_LARGE = pygame.font.SysFont('Arial', 36)
FONT_TITLE = pygame.font.SysFont('Arial', 48, bold=True)
