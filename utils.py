import json
import os
from constants import *

def rotate_connections(connections, rotation):
    r = rotation % 4
    return connections[-r:] + connections[:-r]

def get_rotated_connections(pipe_type, rotation):
    base = PIPE_TYPES[pipe_type]['connections']
    return rotate_connections(base, rotation)

def draw_rounded_rect(surface, rect, color, radius=10):
    x, y, w, h = rect
    pygame.draw.rect(surface, color, (x+radius, y, w-2*radius, h))
    pygame.draw.rect(surface, color, (x, y+radius, w, h-2*radius))
    pygame.draw.circle(surface, color, (x+radius, y+radius), radius)
    pygame.draw.circle(surface, color, (x+w-radius, y+radius), radius)
    pygame.draw.circle(surface, color, (x+radius, y+h-radius), radius)
    pygame.draw.circle(surface, color, (x+w-radius, y+h-radius), radius)

def draw_button(surface, text, x, y, w, h, color, hover_color, action=None):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    
    current_color = hover_color if (x < mouse[0] < x+w and y < mouse[1] < y+h) else color
    draw_rounded_rect(surface, (x, y, w, h), current_color)
    
    text_surf = FONT_MEDIUM.render(text, True, WHITE)
    text_rect = text_surf.get_rect(center=(x+w//2, y+h//2))
    surface.blit(text_surf, text_rect)
    
    if click[0] == 1 and x < mouse[0] < x+w and y < mouse[1] < y+h and action:
        pygame.time.delay(150)
        return action()
    return None

def save_json(data, filename):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def load_json(filename, default=None):
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            return json.load(f)
    return default or {}

def format_time(seconds):
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"
