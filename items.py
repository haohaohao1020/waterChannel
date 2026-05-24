import random
import pygame
from constants import *
from utils import draw_rounded_rect
from level import LevelManager

class Item:
    def __init__(self, item_type, count=1):
        self.type = item_type
        self.count = count
        self.config = ITEM_TYPES[item_type]
    
    def use(self):
        if self.count > 0:
            self.count -= 1
            return True
        return False
    
    def add(self, amount=1):
        self.count += amount

class ItemManager:
    def __init__(self, level_manager: LevelManager):
        self.level_manager = level_manager
        self.items = {}
        self.selected_item = None
        self.active_effects = {}
        self.notification = None
        self.notification_timer = 0
        
        for item_type in ITEM_TYPES:
            self.items[item_type] = Item(item_type, 0)
    
    def add_item(self, item_type, count=1):
        if item_type in self.items:
            self.items[item_type].add(count)
            return True
        return False
    
    def has_item(self, item_type):
        return item_type in self.items and self.items[item_type].count > 0
    
    def get_item_count(self, item_type):
        return self.items[item_type].count if item_type in self.items else 0
    
    def select_item(self, item_type):
        if self.has_item(item_type):
            self.selected_item = item_type
            return True
        self.selected_item = None
        return False
    
    def deselect_item(self):
        self.selected_item = None
    
    def use_on_pipe(self, row, col, game_state=None):
        if not self.selected_item or not self.has_item(self.selected_item):
            return False
        
        item_type = self.selected_item
        pipe = self.level_manager.get_pipe_at(row, col)
        
        result = False
        
        if item_type == 'lock':
            result = self._use_lock(pipe)
        elif item_type == 'shuffle':
            result = self._use_shuffle(row, col)
        elif item_type == 'repair':
            result = self._use_repair(pipe)
        elif item_type == 'xray':
            result = self._use_xray()
        elif item_type == 'steps':
            result = self._use_steps(game_state)
        elif item_type == 'speed':
            result = self._use_speed(game_state)
        
        if result:
            self.items[item_type].use()
            if not self.has_item(item_type):
                self.selected_item = None
        
        return result
    
    def use_global_item(self, item_type, game_state=None):
        if not self.has_item(item_type):
            return False
        
        result = False
        
        if item_type == 'xray':
            result = self._use_xray()
        elif item_type == 'steps':
            result = self._use_steps(game_state)
        elif item_type == 'speed':
            result = self._use_speed(game_state)
        
        if result:
            self.items[item_type].use()
            if not self.has_item(item_type):
                self.selected_item = None
        
        return result
    
    def is_global_item(self, item_type):
        return item_type in ['xray', 'steps', 'speed']
    
    def _use_lock(self, pipe):
        if pipe and not pipe.fixed and not pipe.locked and not pipe.broken:
            pipe.locked = True
            self._show_notification("Pipe Locked!", GOLD)
            return True
        return False
    
    def _use_xray(self):
        from water_flow import WaterFlowSystem
        water_system = WaterFlowSystem(self.level_manager)
        is_connected, path = water_system.highlight_xray_path()
        
        if is_connected:
            self._show_notification("Path Found!", CYAN)
            self.active_effects['xray'] = 5.0
        else:
            self._show_notification("No Path Found", RED)
        
        return True
    
    def _use_shuffle(self, center_row, center_col):
        radius = 1
        shuffled = 0
        
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                r, c = center_row + dr, center_col + dc
                pipe = self.level_manager.get_pipe_at(r, c)
                if pipe and not pipe.fixed and not pipe.locked and not pipe.broken:
                    pipe.rotation = random.randint(0, 3)
                    pipe.target_rotation = pipe.rotation
                    pipe.rotation_progress = 1.0
                    shuffled += 1
        
        if shuffled > 0:
            self._show_notification(f"Shuffled {shuffled} pipes!", ORANGE)
            return True
        return False
    
    def _use_repair(self, pipe):
        if pipe and pipe.broken:
            pipe.pipe_type = 'curve'
            pipe.broken = False
            pipe.rotation = random.randint(0, 3)
            pipe.target_rotation = pipe.rotation
            self._show_notification("Pipe Repaired!", GREEN)
            return True
        return False
    
    def _use_steps(self, game_state):
        if game_state and 'steps_remaining' in game_state:
            game_state['steps_remaining'] += 15
            self._show_notification("+15 Steps Added!", PURPLE)
            return True
        return False
    
    def _use_speed(self, game_state):
        if game_state:
            game_state['speed_boost'] = True
            self._show_notification("Fast Flow Activated!", RED)
            return True
        return False
    
    def _show_notification(self, text, color):
        self.notification = {'text': text, 'color': color}
        self.notification_timer = 2.0
    
    def update(self, dt):
        if self.notification_timer > 0:
            self.notification_timer -= dt
            if self.notification_timer <= 0:
                self.notification = None
        
        if 'xray' in self.active_effects:
            self.active_effects['xray'] -= dt
            if self.active_effects['xray'] <= 0:
                del self.active_effects['xray']
                self.level_manager.clear_highlights()
    
    def draw_item_bar(self, surface, x, y):
        item_width = 140
        item_height = 50
        spacing = 10
        
        for i, (item_type, item) in enumerate(self.items.items()):
            ix = x
            iy = y + i * (item_height + spacing)
            
            bg_color = item.config['color'] if self.selected_item == item_type else DARK_GRAY
            border_color = YELLOW if self.selected_item == item_type else GRAY
            
            draw_rounded_rect(surface, (ix, iy, item_width, item_height), bg_color, 8)
            pygame.draw.rect(surface, border_color, (ix, iy, item_width, item_height), 2, border_radius=8)
            
            icon_text = self._get_item_icon(item_type)
            icon_surf = FONT_MEDIUM.render(icon_text, True, WHITE)
            surface.blit(icon_surf, icon_surf.get_rect(center=(ix + 25, iy + item_height//2)))
            
            name_text = item.config['name']
            name_surf = FONT_SMALL.render(name_text, True, WHITE)
            surface.blit(name_surf, (ix + 50, iy + 8))
            
            count_text = f"x{item.count}"
            count_surf = FONT_SMALL.render(count_text, True, WHITE)
            surface.blit(count_surf, (ix + 50, iy + 28))
            
            if item.count > 0:
                mouse = pygame.mouse.get_pos()
                if ix < mouse[0] < ix + item_width and iy < mouse[1] < iy + item_height:
                    tooltip = f"{item.config['description']}"
                    self._draw_tooltip(surface, tooltip, mouse[0] + 15, mouse[1])
    
    def _get_item_icon(self, item_type):
        icons = {
            'lock': '🔒',
            'xray': '👁',
            'shuffle': '🔨',
            'repair': '🔧',
            'steps': '📊',
            'speed': '⚡'
        }
        return icons.get(item_type, '?')
    
    def _draw_tooltip(self, surface, text, x, y):
        text_surf = FONT_SMALL.render(text, True, WHITE)
        padding = 5
        draw_rounded_rect(surface, (x, y, text_surf.get_width() + padding*2, text_surf.get_height() + padding*2), (40, 40, 40))
        surface.blit(text_surf, (x + padding, y + padding))
    
    def handle_click(self, x, y, bar_x, bar_y, game_state=None):
        item_width = 140
        item_height = 50
        spacing = 10
        
        for i, item_type in enumerate(self.items.keys()):
            ix = bar_x
            iy = bar_y + i * (item_height + spacing)
            
            if ix <= x <= ix + item_width and iy <= y <= iy + item_height:
                if self.is_global_item(item_type) and self.has_item(item_type):
                    return self.use_global_item(item_type, game_state)
                else:
                    self.select_item(item_type)
                return True
        return False
    
    def draw_notification(self, surface, center_x, center_y):
        if self.notification:
            text = self.notification['text']
            color = self.notification['color']
            alpha = min(255, int(self.notification_timer * 127.5))
            
            text_surf = FONT_LARGE.render(text, True, color)
            text_surf.set_alpha(alpha)
            rect = text_surf.get_rect(center=(center_x, center_y))
            
            bg_rect = (rect.x - 20, rect.y - 10, rect.width + 40, rect.height + 20)
            bg_surf = pygame.Surface((bg_rect[2], bg_rect[3]), pygame.SRCALPHA)
            bg_surf.fill((0, 0, 0, alpha // 2))
            surface.blit(bg_surf, (bg_rect[0], bg_rect[1]))
            
            surface.blit(text_surf, rect)
