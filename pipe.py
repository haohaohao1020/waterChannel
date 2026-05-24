import pygame
import math
from constants import *
from utils import get_rotated_connections

class Pipe:
    def __init__(self, pipe_type, row, col, rotation=0, fixed=False, broken=False):
        self.pipe_type = pipe_type
        self.row = row
        self.col = col
        self.rotation = rotation % 4
        self.target_rotation = self.rotation
        self.rotation_progress = 1.0
        self.fixed = fixed
        self.locked = False
        self.broken = broken
        self.filled = 0.0
        self.highlighted = False
        self.xray_highlight = False

    def get_connections(self):
        return get_rotated_connections(self.pipe_type, self.rotation)

    def get_target_connections(self):
        return get_rotated_connections(self.pipe_type, self.target_rotation)

    def rotate(self, animate=True):
        if self.fixed or self.locked or self.broken:
            return False
        self.target_rotation = (self.target_rotation + 1) % 4
        if animate:
            self.rotation_progress = 0.0
        else:
            self.rotation = self.target_rotation
            self.rotation_progress = 1.0
        return True

    def update(self, dt):
        if self.rotation_progress < 1.0:
            speed = 8.0
            self.rotation_progress = min(1.0, self.rotation_progress + dt * speed)
            t = self.rotation_progress
            t = t * t * (3 - 2 * t)
            base = self.target_rotation - 1 if self.target_rotation > 0 else 3
            self.rotation = base + t
            if self.rotation >= 4:
                self.rotation -= 4

    def draw(self, surface, offset_x=GRID_OFFSET_X, offset_y=GRID_OFFSET_Y, tile_size=TILE_SIZE):
        x = offset_x + self.col * tile_size
        y = offset_y + self.row * tile_size
        center_x = x + tile_size // 2
        center_y = y + tile_size // 2
        
        bg_color = LIGHT_GRAY
        if self.highlighted:
            bg_color = YELLOW
        elif self.xray_highlight:
            bg_color = (150, 255, 255)
        elif self.filled > 0:
            bg_color = (150, 200, 255)
        
        pygame.draw.rect(surface, bg_color, (x+2, y+2, tile_size-4, tile_size-4), border_radius=5)
        
        if self.fixed:
            pygame.draw.rect(surface, DARK_GRAY, (x+2, y+2, tile_size-4, tile_size-4), 3, border_radius=5)
        
        if self.locked:
            lock_icon = FONT_SMALL.render("🔒", True, GOLD)
            surface.blit(lock_icon, (x + 5, y + 5))
        
        if self.broken:
            pygame.draw.line(surface, RED, (x+10, y+10), (x+tile_size-10, y+tile_size-10), 3)
            pygame.draw.line(surface, RED, (x+tile_size-10, y+10), (x+10, y+tile_size-10), 3)
            return
        
        self._draw_pipe_shape(surface, center_x, center_y, tile_size)
        
        if self.filled > 0:
            self._draw_water_fill(surface, center_x, center_y, tile_size)

    def _draw_pipe_shape(self, surface, cx, cy, tile_size):
        pipe_radius = tile_size // 4
        conn = get_rotated_connections(self.pipe_type, int(self.rotation))
        
        angle_step = self.rotation - int(self.rotation)
        if angle_step > 0:
            prev_conn = get_rotated_connections(self.pipe_type, int(self.rotation) - 1 if self.rotation > 0 else 3)
            t = angle_step
            conn = [int(prev + (curr - prev) * t) for prev, curr in zip(prev_conn, conn)]
        
        for i, has_conn in enumerate(conn):
            if has_conn:
                if i == 0:
                    end_x, end_y = cx, cy - tile_size//2
                elif i == 1:
                    end_x, end_y = cx + tile_size//2, cy
                elif i == 2:
                    end_x, end_y = cx, cy + tile_size//2
                else:
                    end_x, end_y = cx - tile_size//2, cy
                
                pygame.draw.line(surface, BROWN, (cx, cy), (end_x, end_y), pipe_radius)
                pygame.draw.circle(surface, BROWN, (end_x, end_y), pipe_radius//2)
        
        pygame.draw.circle(surface, BROWN, (cx, cy), pipe_radius//2 + 2)
        
        if self.pipe_type == 'source':
            pygame.draw.circle(surface, BLUE, (cx, cy), pipe_radius//3)
            text = FONT_SMALL.render("IN", True, WHITE)
            surface.blit(text, text.get_rect(center=(cx, cy)))
        elif self.pipe_type == 'sink':
            pygame.draw.circle(surface, GREEN, (cx, cy), pipe_radius//3)
            text = FONT_SMALL.render("OUT", True, WHITE)
            surface.blit(text, text.get_rect(center=(cx, cy)))

    def _draw_water_fill(self, surface, cx, cy, tile_size):
        fill_radius = int(tile_size // 6 * self.filled)
        if fill_radius <= 0:
            return
        
        conn = get_rotated_connections(self.pipe_type, int(self.rotation))
        for i, has_conn in enumerate(conn):
            if has_conn:
                if i == 0:
                    end_x, end_y = cx, cy - tile_size//2
                elif i == 1:
                    end_x, end_y = cx + tile_size//2, cy
                elif i == 2:
                    end_x, end_y = cx, cy + tile_size//2
                else:
                    end_x, end_y = cx - tile_size//2, cy
                
                mid_x = cx + (end_x - cx) * self.filled
                mid_y = cy + (end_y - cy) * self.filled
                pygame.draw.line(surface, BLUE, (cx, cy), (mid_x, mid_y), fill_radius//2)
        
        pygame.draw.circle(surface, LIGHT_BLUE, (cx, cy), fill_radius//2)
