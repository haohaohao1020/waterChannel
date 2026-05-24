import pygame
import sys
import time
from constants import *
from utils import draw_rounded_rect, format_time
from level import LevelManager
from water_flow import WaterFlowSystem
from items import ItemManager
from stats import StatsManager

class GameState:
    MENU = 'menu'
    PLAYING = 'playing'
    LEVEL_SELECT = 'level_select'
    VICTORY = 'victory'
    GAME_OVER = 'game_over'
    SHOP = 'shop'

class WaterPipeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Water Pipe Puzzle")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.level_manager = LevelManager()
        self.water_system = WaterFlowSystem(self.level_manager)
        self.item_manager = ItemManager(self.level_manager)
        self.stats_manager = StatsManager()
        
        self.state = GameState.MENU
        self.game_start_time = 0
        self.current_steps = 0
        self.steps_remaining = 0
        self.elapsed_time = 0
        self.speed_boost = False
        
        self.victory_particles = []
        self._load_initial_items()
    
    def _load_initial_items(self):
        for item_type in ITEM_TYPES:
            count = self.stats_manager.get_item_count(item_type)
            if count > 0:
                self.item_manager.add_item(item_type, count)
    
    def start_level(self, level_id):
        if not self.stats_manager.is_level_unlocked(level_id):
            return False
        
        self.level_manager.load_level(level_id)
        self.water_system = WaterFlowSystem(self.level_manager)
        self.item_manager.deselect_item()
        
        self.game_start_time = time.time()
        self.current_steps = 0
        self.steps_remaining = self.level_manager.get_max_steps()
        self.elapsed_time = 0
        self.speed_boost = False
        self.victory_particles = []
        
        self.state = GameState.PLAYING
        self.stats_manager.increment_total_games()
        return True
    
    def handle_grid_click(self, pos):
        if self.state != GameState.PLAYING or self.water_system.flowing:
            return
        
        x, y = pos
        col = (x - GRID_OFFSET_X) // TILE_SIZE
        row = (y - GRID_OFFSET_Y) // TILE_SIZE
        
        pipe = self.level_manager.get_pipe_at(row, col)
        if not pipe:
            return
        
        if self.item_manager.selected_item:
            game_state = {
                'steps_remaining': self.steps_remaining,
                'speed_boost': self.speed_boost
            }
            if self.item_manager.use_on_pipe(row, col, game_state):
                self.steps_remaining = game_state['steps_remaining']
                self.speed_boost = game_state['speed_boost']
            return
        
        if self.steps_remaining <= 0:
            return
        
        if self.level_manager.rotate_pipe(row, col):
            self.current_steps += 1
            self.steps_remaining -= 1
            self.stats_manager.add_pipes_rotated(1)
            self.water_system.stop_flow()
    
    def check_victory(self):
        speed_mult = 5.0 if self.speed_boost else 1.0
        if self.water_system.start_flow(speed_mult):
            self.speed_boost = False
        else:
            self.item_manager._show_notification("Not Connected!", RED)
    
    def update(self, dt):
        if self.state == GameState.PLAYING:
            self.elapsed_time = time.time() - self.game_start_time
            self.level_manager.update(dt)
            self.water_system.update(dt)
            self.item_manager.update(dt)
            
            if self.water_system.is_flow_finished():
                self._on_victory()
            
            if self.steps_remaining <= 0 and not self.water_system.flowing:
                is_connected, _ = self.water_system.check_connection()
                if not is_connected:
                    pass
        
        self._update_particles(dt)
    
    def _on_victory(self):
        self.state = GameState.VICTORY
        self.stats_manager.update_level_best(
            self.level_manager.current_level_id,
            self.current_steps,
            self.elapsed_time
        )
        
        reward = self.level_manager.get_reward()
        self.stats_manager.add_coins(reward['coins'])
        for item_type in reward['items']:
            self.stats_manager.add_item(item_type, 1)
            self.item_manager.add_item(item_type, 1)
        
        next_level = self.level_manager.current_level_id + 1
        if next_level <= self.level_manager.get_total_levels():
            self.stats_manager.unlock_level(next_level)
        
        self._create_victory_particles()
    
    def _create_victory_particles(self):
        import random
        self.victory_particles = []
        for _ in range(50):
            self.victory_particles.append({
                'x': SCREEN_WIDTH // 2,
                'y': SCREEN_HEIGHT // 2,
                'vx': random.uniform(-5, 5),
                'vy': random.uniform(-8, -2),
                'life': 1.0,
                'color': random.choice([YELLOW, GOLD, GREEN, BLUE, PURPLE])
            })
    
    def _update_particles(self, dt):
        for p in self.victory_particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.2
            p['life'] -= dt * 0.5
    
    def draw(self):
        self.screen.fill((20, 30, 50))
        
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.PLAYING:
            self._draw_game()
        elif self.state == GameState.LEVEL_SELECT:
            self._draw_level_select()
        elif self.state == GameState.VICTORY:
            self._draw_game()
            self._draw_victory()
        elif self.state == GameState.GAME_OVER:
            self._draw_game()
            self._draw_game_over()
        elif self.state == GameState.SHOP:
            self._draw_shop()
        
        pygame.display.flip()
    
    def _draw_menu(self):
        title = FONT_TITLE.render("WATER PIPE PUZZLE", True, BLUE)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 150)))
        
        subtitle = FONT_MEDIUM.render("Connect the pipes and let the water flow!", True, LIGHT_GRAY)
        self.screen.blit(subtitle, subtitle.get_rect(center=(SCREEN_WIDTH//2, 220)))
        
        button_y = 300
        button_w, button_h = 250, 60
        spacing = 30
        
        self._draw_button("START GAME", SCREEN_WIDTH//2 - button_w//2, button_y, button_w, button_h, BLUE, DARK_BLUE)
        self._draw_button("LEVEL SELECT", SCREEN_WIDTH//2 - button_w//2, button_y + button_h + spacing, button_w, button_h, GREEN, (30, 150, 30))
        
        coins_text = FONT_MEDIUM.render(f"Coins: {self.stats_manager.get_coins()}", True, GOLD)
        self.screen.blit(coins_text, (20, 20))
        
        instructions = [
            "Click pipes to rotate them",
            "Connect the water source (IN) to the sink (OUT)",
            "Use items to help solve puzzles",
            "Complete levels for rewards!"
        ]
        for i, text in enumerate(instructions):
            instr_text = FONT_SMALL.render(text, True, LIGHT_GRAY)
            self.screen.blit(instr_text, instr_text.get_rect(center=(SCREEN_WIDTH//2, 500 + i * 30)))
    
    def _draw_level_select(self):
        title = FONT_LARGE.render("SELECT LEVEL", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 80)))
        
        cols = 4
        rows = 2
        button_w, button_h = 150, 100
        spacing = 20
        start_x = (SCREEN_WIDTH - (cols * button_w + (cols-1) * spacing)) // 2
        start_y = 150
        
        total_levels = self.level_manager.get_total_levels()
        for i in range(total_levels):
            col = i % cols
            row = i // cols
            x = start_x + col * (button_w + spacing)
            y = start_y + row * (button_h + spacing)
            
            level_id = i + 1
            unlocked = self.stats_manager.is_level_unlocked(level_id)
            
            color = BLUE if unlocked else DARK_GRAY
            draw_rounded_rect(self.screen, (x, y, button_w, button_h), color)
            
            level_text = FONT_LARGE.render(str(level_id), True, WHITE)
            self.screen.blit(level_text, level_text.get_rect(center=(x + button_w//2, y + 30)))
            
            best = self.stats_manager.get_level_best(level_id)
            if best['steps'] is not None:
                best_text = FONT_SMALL.render(f"Best: {best['steps']} steps", True, GOLD)
                self.screen.blit(best_text, best_text.get_rect(center=(x + button_w//2, y + 65)))
            
            if not unlocked:
                lock_text = FONT_LARGE.render("🔒", True, GRAY)
                self.screen.blit(lock_text, lock_text.get_rect(center=(x + button_w//2, y + button_h//2)))
        
        self._draw_button("BACK", 50, SCREEN_HEIGHT - 80, 120, 50, GRAY, DARK_GRAY)
        
        coins_text = FONT_MEDIUM.render(f"Coins: {self.stats_manager.get_coins()}", True, GOLD)
        self.screen.blit(coins_text, (SCREEN_WIDTH - coins_text.get_width() - 20, 20))
    
    def _draw_game(self):
        self._draw_hud()
        self.level_manager.draw(self.screen)
        self.item_manager.draw_item_bar(self.screen, 50, 150)
        self.item_manager.draw_notification(self.screen, SCREEN_WIDTH//2, SCREEN_HEIGHT - 100)
        self._draw_control_buttons()
    
    def _draw_hud(self):
        level_data = self.level_manager.get_level_data(self.level_manager.current_level_id)
        level_name = level_data['name'] if level_data else f"Level {self.level_manager.current_level_id}"
        
        hud_bg = (30, 40, 60)
        pygame.draw.rect(self.screen, hud_bg, (0, 0, SCREEN_WIDTH, 100))
        
        title = FONT_MEDIUM.render(level_name, True, WHITE)
        self.screen.blit(title, (200, 20))
        
        time_text = FONT_MEDIUM.render(f"Time: {format_time(self.elapsed_time)}", True, WHITE)
        self.screen.blit(time_text, (200, 55))
        
        steps_text = FONT_MEDIUM.render(f"Steps: {self.current_steps}", True, WHITE)
        self.screen.blit(steps_text, (450, 20))
        
        remaining_color = GREEN if self.steps_remaining > 10 else RED
        remaining_text = FONT_MEDIUM.render(f"Remaining: {self.steps_remaining}", True, remaining_color)
        self.screen.blit(remaining_text, (450, 55))
        
        best = self.stats_manager.get_level_best(self.level_manager.current_level_id)
        if best['steps']:
            best_text = FONT_SMALL.render(f"Best: {best['steps']} steps / {format_time(best['time'])}", True, GOLD)
            self.screen.blit(best_text, (700, 35))
        
        coins_text = FONT_MEDIUM.render(f"Coins: {self.stats_manager.get_coins()}", True, GOLD)
        self.screen.blit(coins_text, (SCREEN_WIDTH - coins_text.get_width() - 20, 30))
        
        pygame.draw.line(self.screen, BLUE, (0, 100), (SCREEN_WIDTH, 100), 2)
    
    def _draw_control_buttons(self):
        button_y = SCREEN_HEIGHT - 70
        button_w, button_h = 100, 45
        spacing = 15
        start_x = 400
        
        self._draw_button("TEST FLOW", start_x, button_y, button_w + 30, button_h, BLUE, DARK_BLUE)
        self._draw_button("RESET", start_x + button_w + spacing + 30, button_y, button_w, button_h, ORANGE, (200, 100, 30))
        self._draw_button("BACK", start_x + (button_w + spacing) * 2 + 30, button_y, button_w, button_h, GRAY, DARK_GRAY)
    
    def _draw_victory(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        for p in self.victory_particles:
            if p['life'] > 0:
                pygame.draw.circle(self.screen, p['color'], (int(p['x']), int(p['y'])), int(8 * p['life']))
        
        panel_x, panel_y = SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 - 180
        panel_w, panel_h = 400, 360
        
        draw_rounded_rect(self.screen, (panel_x, panel_y, panel_w, panel_h), (40, 50, 70))
        pygame.draw.rect(self.screen, GOLD, (panel_x, panel_y, panel_w, panel_h), 3, border_radius=15)
        
        title = FONT_TITLE.render("VICTORY!", True, GOLD)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, panel_y + 50)))
        
        stats = [
            f"Steps: {self.current_steps}",
            f"Time: {format_time(self.elapsed_time)}"
        ]
        for i, text in enumerate(stats):
            stat_text = FONT_MEDIUM.render(text, True, WHITE)
            self.screen.blit(stat_text, stat_text.get_rect(center=(SCREEN_WIDTH//2, panel_y + 120 + i * 35)))
        
        reward = self.level_manager.get_reward()
        reward_text = FONT_MEDIUM.render(f"Reward: +{reward['coins']} coins", True, GOLD)
        self.screen.blit(reward_text, reward_text.get_rect(center=(SCREEN_WIDTH//2, panel_y + 200)))
        
        if reward['items']:
            items_text = FONT_SMALL.render(f"+ {', '.join(reward['items'])} items", True, CYAN)
            self.screen.blit(items_text, items_text.get_rect(center=(SCREEN_WIDTH//2, panel_y + 235)))
        
        button_y = panel_y + 270
        self._draw_button("NEXT LEVEL", panel_x + 30, button_y, 150, 50, GREEN, (30, 150, 30))
        self._draw_button("MENU", panel_x + panel_w - 180, button_y, 150, 50, BLUE, DARK_BLUE)
    
    def _draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        panel_x, panel_y = SCREEN_WIDTH//2 - 180, SCREEN_HEIGHT//2 - 120
        panel_w, panel_h = 360, 240
        
        draw_rounded_rect(self.screen, (panel_x, panel_y, panel_w, panel_h), (50, 30, 30))
        pygame.draw.rect(self.screen, RED, (panel_x, panel_y, panel_w, panel_h), 3, border_radius=15)
        
        title = FONT_TITLE.render("FAILED", True, RED)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, panel_y + 50)))
        
        msg = FONT_MEDIUM.render("Out of steps!", True, WHITE)
        self.screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH//2, panel_y + 100)))
        
        self._draw_button("RETRY", panel_x + 40, panel_y + 150, 120, 50, ORANGE, (200, 100, 30))
        self._draw_button("MENU", panel_x + panel_w - 160, panel_y + 150, 120, 50, GRAY, DARK_GRAY)
    
    def _draw_shop(self):
        title = FONT_LARGE.render("ITEM SHOP", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 50)))
        
        item_w, item_h = 200, 150
        spacing = 30
        cols = 3
        start_x = (SCREEN_WIDTH - (cols * item_w + (cols-1) * spacing)) // 2
        start_y = 120
        
        prices = {'lock': 50, 'xray': 60, 'shuffle': 80, 'repair': 70, 'steps': 40, 'speed': 45}
        
        for i, (item_type, config) in enumerate(ITEM_TYPES.items()):
            col = i % cols
            row = i // cols
            x = start_x + col * (item_w + spacing)
            y = start_y + row * (item_h + spacing)
            
            draw_rounded_rect(self.screen, (x, y, item_w, item_h), config['color'])
            
            name_text = FONT_MEDIUM.render(config['name'], True, WHITE)
            self.screen.blit(name_text, name_text.get_rect(center=(x + item_w//2, y + 25)))
            
            price = prices.get(item_type, 50)
            owned = self.stats_manager.get_item_count(item_type)
            price_text = FONT_MEDIUM.render(f"💰 {price}  (Owned: {owned})", True, GOLD)
            self.screen.blit(price_text, price_text.get_rect(center=(x + item_w//2, y + 60)))
            
            desc_text = FONT_SMALL.render(config['description'], True, LIGHT_GRAY)
            self.screen.blit(desc_text, desc_text.get_rect(center=(x + item_w//2, y + 90)))
            
            buy_text = FONT_MEDIUM.render("BUY", True, WHITE)
            self.screen.blit(buy_text, buy_text.get_rect(center=(x + item_w//2, y + 125)))
        
        self._draw_button("BACK", 50, SCREEN_HEIGHT - 80, 120, 50, GRAY, DARK_GRAY)
        
        coins_text = FONT_MEDIUM.render(f"Coins: {self.stats_manager.get_coins()}", True, GOLD)
        self.screen.blit(coins_text, (SCREEN_WIDTH - coins_text.get_width() - 20, 20))
    
    def _draw_button(self, text, x, y, w, h, color, hover_color):
        mouse = pygame.mouse.get_pos()
        current_color = hover_color if (x < mouse[0] < x+w and y < mouse[1] < y+h) else color
        draw_rounded_rect(self.screen, (x, y, w, h), current_color)
        
        text_surf = FONT_MEDIUM.render(text, True, WHITE)
        self.screen.blit(text_surf, text_surf.get_rect(center=(x+w//2, y+h//2)))
    
    def handle_click(self, pos):
        x, y = pos
        
        if self.state == GameState.MENU:
            self._handle_menu_click(x, y)
        elif self.state == GameState.LEVEL_SELECT:
            self._handle_level_select_click(x, y)
        elif self.state == GameState.PLAYING:
            self._handle_game_click(x, y)
        elif self.state == GameState.VICTORY:
            self._handle_victory_click(x, y)
        elif self.state == GameState.GAME_OVER:
            self._handle_game_over_click(x, y)
        elif self.state == GameState.SHOP:
            self._handle_shop_click(x, y)
    
    def _handle_menu_click(self, x, y):
        if 475 < x < 725 and 300 < y < 360:
            self.start_level(1)
        elif 475 < x < 725 and 390 < y < 450:
            self.state = GameState.LEVEL_SELECT
    
    def _handle_level_select_click(self, x, y):
        if 50 < x < 170 and SCREEN_HEIGHT - 80 < y < SCREEN_HEIGHT - 30:
            self.state = GameState.MENU
            return
        
        cols = 4
        button_w, button_h = 150, 100
        spacing = 20
        start_x = (SCREEN_WIDTH - (cols * button_w + (cols-1) * spacing)) // 2
        start_y = 150
        
        total_levels = self.level_manager.get_total_levels()
        for i in range(total_levels):
            col = i % cols
            row = i // cols
            bx = start_x + col * (button_w + spacing)
            by = start_y + row * (button_h + spacing)
            
            if bx < x < bx + button_w and by < y < by + button_h:
                self.start_level(i + 1)
                return
    
    def _handle_game_click(self, x, y):
        game_state = {
            'steps_remaining': self.steps_remaining,
            'speed_boost': self.speed_boost
        }
        if self.item_manager.handle_click(x, y, 30, 150, game_state):
            self.steps_remaining = game_state['steps_remaining']
            self.speed_boost = game_state['speed_boost']
            return
        
        button_y = SCREEN_HEIGHT - 70
        if 400 < x < 530 and button_y < y < button_y + 45:
            self.check_victory()
            return
        elif 545 < x < 645 and button_y < y < button_y + 45:
            self.start_level(self.level_manager.current_level_id)
            return
        elif 660 < x < 760 and button_y < y < button_y + 45:
            self.state = GameState.MENU
            return
        
        if GRID_OFFSET_X <= x < GRID_OFFSET_X + self.level_manager.cols * TILE_SIZE and \
           GRID_OFFSET_Y <= y < GRID_OFFSET_Y + self.level_manager.rows * TILE_SIZE:
            self.handle_grid_click((x, y))
        else:
            self.item_manager.deselect_item()
    
    def _handle_victory_click(self, x, y):
        panel_x, panel_y = SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 - 180
        
        if panel_x + 30 < x < panel_x + 180 and panel_y + 270 < y < panel_y + 320:
            next_level = self.level_manager.current_level_id + 1
            if next_level <= self.level_manager.get_total_levels():
                self.start_level(next_level)
            else:
                self.state = GameState.MENU
        elif panel_x + 220 < x < panel_x + 370 and panel_y + 270 < y < panel_y + 320:
            self.state = GameState.MENU
    
    def _handle_game_over_click(self, x, y):
        panel_x, panel_y = SCREEN_WIDTH//2 - 180, SCREEN_HEIGHT//2 - 120
        
        if panel_x + 40 < x < panel_x + 160 and panel_y + 150 < y < panel_y + 200:
            self.start_level(self.level_manager.current_level_id)
        elif panel_x + 200 < x < panel_x + 320 and panel_y + 150 < y < panel_y + 200:
            self.state = GameState.MENU
    
    def _handle_shop_click(self, x, y):
        if 50 < x < 170 and SCREEN_HEIGHT - 80 < y < SCREEN_HEIGHT - 30:
            self.state = GameState.MENU
    
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_click(event.pos)
            
            self.update(dt)
            self.draw()
        
        pygame.quit()
        sys.exit()

def main():
    game = WaterPipeGame()
    game.run()

if __name__ == "__main__":
    main()
