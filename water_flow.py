from collections import deque
from constants import *
from level import LevelManager

class WaterFlowSystem:
    def __init__(self, level_manager: LevelManager):
        self.level_manager = level_manager
        self.flowing = False
        self.flow_complete = False
        self.flow_path = []
        self.current_flow_index = 0
        self.flow_progress = 0.0
        self.flow_speed = 2.0
        self.connected_pipes = set()
        self.is_connected = False
        
    def check_connection(self):
        if not self.level_manager.source or not self.level_manager.sink:
            return False, []
        
        source = self.level_manager.source
        sink = self.level_manager.sink
        visited = set()
        queue = deque([(source, [])])
        found_path = None
        
        while queue:
            pipe, path = queue.popleft()
            if pipe in visited:
                continue
            visited.add(pipe)
            
            new_path = path + [pipe]
            
            if pipe == sink:
                found_path = new_path
                break
            
            connections = pipe.get_target_connections()
            for dir_idx, has_conn in enumerate(connections):
                if has_conn:
                    dr, dc = DIRS[dir_idx]
                    nr, nc = pipe.row + dr, pipe.col + dc
                    neighbor = self.level_manager.get_pipe_at(nr, nc)
                    
                    if neighbor and neighbor not in visited and not neighbor.broken:
                        neighbor_conn = neighbor.get_target_connections()
                        if neighbor_conn[OPPOSITE[dir_idx]]:
                            queue.append((neighbor, new_path))
        
        self.connected_pipes = visited
        self.is_connected = found_path is not None
        self.flow_path = found_path if found_path else []
        
        return self.is_connected, self.flow_path
    
    def start_flow(self, speed_multiplier=1.0):
        is_connected, path = self.check_connection()
        if is_connected:
            self.flowing = True
            self.flow_complete = False
            self.current_flow_index = 0
            self.flow_progress = 0.0
            self.flow_speed = 2.0 * speed_multiplier
            self.level_manager.clear_water_fill()
            return True
        return False
    
    def stop_flow(self):
        self.flowing = False
        self.flow_complete = False
        self.level_manager.clear_water_fill()
    
    def update(self, dt):
        if not self.flowing or not self.flow_path:
            return
        
        self.flow_progress += dt * self.flow_speed
        
        if self.flow_progress >= 1.0:
            self.flow_progress = 0.0
            if self.current_flow_index < len(self.flow_path):
                self.flow_path[self.current_flow_index].filled = 1.0
                self.current_flow_index += 1
                
                if self.current_flow_index >= len(self.flow_path):
                    self.flowing = False
                    self.flow_complete = True
                    return
        
        if self.current_flow_index < len(self.flow_path):
            self.flow_path[self.current_flow_index].filled = self.flow_progress
    
    def get_connected_pipes(self):
        return self.connected_pipes
    
    def highlight_xray_path(self):
        is_connected, path = self.check_connection()
        for pipe in path:
            pipe.xray_highlight = True
        return is_connected, path
    
    def is_flow_finished(self):
        return self.flow_complete
