import os
from utils import save_json, load_json

class StatsManager:
    def __init__(self, save_file='save_data.json'):
        self.save_file = save_file
        self.data = self._load_defaults()
        self.load()
    
    def _load_defaults(self):
        return {
            'coins': 100,
            'total_games_played': 0,
            'total_pipes_rotated': 0,
            'items': {
                'lock': 3,
                'xray': 3,
                'shuffle': 3,
                'repair': 3,
                'steps': 3,
                'speed': 3
            },
            'levels': {},
            'unlocked_levels': 1
        }
    
    def load(self):
        if os.path.exists(self.save_file):
            loaded = load_json(self.save_file, {})
            for key, value in loaded.items():
                self.data[key] = value
        else:
            self.save()
    
    def save(self):
        save_json(self.data, self.save_file)
    
    def get_coins(self):
        return self.data.get('coins', 0)
    
    def add_coins(self, amount):
        self.data['coins'] = self.data.get('coins', 0) + amount
        self.save()
    
    def spend_coins(self, amount):
        if self.data.get('coins', 0) >= amount:
            self.data['coins'] -= amount
            self.save()
            return True
        return False
    
    def get_item_count(self, item_type):
        return self.data.get('items', {}).get(item_type, 0)
    
    def add_item(self, item_type, count=1):
        if 'items' not in self.data:
            self.data['items'] = {}
        self.data['items'][item_type] = self.data['items'].get(item_type, 0) + count
        self.save()
    
    def use_item(self, item_type):
        if self.data.get('items', {}).get(item_type, 0) > 0:
            self.data['items'][item_type] -= 1
            self.save()
            return True
        return False
    
    def get_level_best(self, level_id):
        return self.data.get('levels', {}).get(str(level_id), {'steps': None, 'time': None})
    
    def update_level_best(self, level_id, steps, time):
        if 'levels' not in self.data:
            self.data['levels'] = {}
        
        level_str = str(level_id)
        current = self.data['levels'].get(level_str, {'steps': None, 'time': None})
        
        updated = False
        if current['steps'] is None or steps < current['steps']:
            current['steps'] = steps
            updated = True
        if current['time'] is None or time < current['time']:
            current['time'] = time
            updated = True
        
        self.data['levels'][level_str] = current
        if updated:
            self.save()
        return updated
    
    def get_unlocked_levels(self):
        return self.data.get('unlocked_levels', 1)
    
    def unlock_level(self, level_id):
        if level_id > self.data.get('unlocked_levels', 1):
            self.data['unlocked_levels'] = level_id
            self.save()
    
    def is_level_unlocked(self, level_id):
        return level_id <= self.data.get('unlocked_levels', 1)
    
    def increment_total_games(self):
        self.data['total_games_played'] = self.data.get('total_games_played', 0) + 1
        self.save()
    
    def add_pipes_rotated(self, count=1):
        self.data['total_pipes_rotated'] = self.data.get('total_pipes_rotated', 0) + count
        self.save()
    
    def get_total_stats(self):
        return {
            'coins': self.get_coins(),
            'games_played': self.data.get('total_games_played', 0),
            'pipes_rotated': self.data.get('total_pipes_rotated', 0),
            'unlocked_levels': self.get_unlocked_levels()
        }
