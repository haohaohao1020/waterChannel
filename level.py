from pipe import Pipe
from levels_data import LEVELS
from constants import *

class LevelManager:
    def __init__(self):
        self.levels = LEVELS
        self.current_level_id = 1
        self.grid = []
        self.source = None
        self.sink = None
        self.rows = 0
        self.cols = 0
    
    def get_total_levels(self):
        return len(self.levels)
    
    def get_level_data(self, level_id):
        for level in self.levels:
            if level['id'] == level_id:
                return level
        return None
    
    def load_level(self, level_id):
        level_data = self.get_level_data(level_id)
        if not level_data:
            return False
        
        self.current_level_id = level_id
        self.rows = level_data['rows']
        self.cols = level_data['cols']
        
        self.grid = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        
        for pipe_data in level_data['pipes']:
            row, col = pipe_data['row'], pipe_data['col']
            if 0 <= row < self.rows and 0 <= col < self.cols:
                pipe = Pipe(
                    pipe_type=pipe_data['type'],
                    row=row,
                    col=col,
                    rotation=pipe_data.get('rotation', 0),
                    fixed=pipe_data.get('fixed', False),
                    broken=pipe_data.get('broken', False)
                )
                self.grid[row][col] = pipe
                
                if pipe_data['type'] == 'source':
                    self.source = pipe
                elif pipe_data['type'] == 'sink':
                    self.sink = pipe
        
        return True
    
    def get_pipe_at(self, row, col):
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None
    
    def rotate_pipe(self, row, col, animate=True):
        pipe = self.get_pipe_at(row, col)
        if pipe and pipe.rotate(animate):
            return True
        return False
    
    def update(self, dt):
        for row in range(self.rows):
            for col in range(self.cols):
                pipe = self.grid[row][col]
                if pipe:
                    pipe.update(dt)
    
    def draw(self, surface):
        for row in range(self.rows):
            for col in range(self.cols):
                pipe = self.grid[row][col]
                if pipe:
                    pipe.draw(surface)
    
    def reset_level(self):
        return self.load_level(self.current_level_id)
    
    def get_max_steps(self):
        level_data = self.get_level_data(self.current_level_id)
        return level_data.get('max_steps', 100) if level_data else 100
    
    def get_reward(self):
        level_data = self.get_level_data(self.current_level_id)
        return level_data.get('reward', {'coins': 0, 'items': []}) if level_data else {'coins': 0, 'items': []}
    
    def clear_highlights(self):
        for row in range(self.rows):
            for col in range(self.cols):
                pipe = self.grid[row][col]
                if pipe:
                    pipe.highlighted = False
                    pipe.xray_highlight = False
    
    def clear_water_fill(self):
        for row in range(self.rows):
            for col in range(self.cols):
                pipe = self.grid[row][col]
                if pipe:
                    pipe.filled = 0.0
