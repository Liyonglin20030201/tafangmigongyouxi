import pygame
import csv
import time
import math
from collections import deque
from datetime import datetime

pygame.init()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (200, 200, 200)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
BROWN = (139, 69, 19)
DARK_GREEN = (0, 100, 0)

GRID_SIZE = 40
GRID_COLS = 15
GRID_ROWS = 12
SIDEBAR_WIDTH = 180
INFO_HEIGHT = 70

SCREEN_WIDTH = GRID_COLS * GRID_SIZE + SIDEBAR_WIDTH
SCREEN_HEIGHT = GRID_ROWS * GRID_SIZE + INFO_HEIGHT

INITIAL_GOLD = 300

WAVE_INTERVAL = 10
TOTAL_WAVES = 5

class TowerData:
    def __init__(self):
        self.towers = self.load_data()
    
    def load_data(self):
        towers = {}
        try:
            with open('tower_data.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    tower_type = row['tower_type']
                    level = int(row['level'])
                    if tower_type not in towers:
                        towers[tower_type] = {}
                    towers[tower_type][level] = {
                        'damage': int(row['damage']),
                        'range': float(row['range']),
                        'attack_speed': float(row['attack_speed']),
                        'upgrade_cost': int(row['upgrade_cost']),
                        'cost': int(row['cost'])
                    }
        except FileNotFoundError:
            towers = {
                'arrow_tower': {
                    1: {'damage': 15, 'range': 2, 'attack_speed': 1.0, 'upgrade_cost': 50, 'cost': 100},
                    2: {'damage': 25, 'range': 2.5, 'attack_speed': 1.2, 'upgrade_cost': 80, 'cost': 150},
                    3: {'damage': 40, 'range': 3, 'attack_speed': 1.5, 'upgrade_cost': 0, 'cost': 230}
                },
                'cannon_tower': {
                    1: {'damage': 30, 'range': 1.5, 'attack_speed': 0.5, 'upgrade_cost': 80, 'cost': 150},
                    2: {'damage': 50, 'range': 2, 'attack_speed': 0.7, 'upgrade_cost': 120, 'cost': 230},
                    3: {'damage': 80, 'range': 2.5, 'attack_speed': 0.9, 'upgrade_cost': 0, 'cost': 350}
                },
                'slow_tower': {
                    1: {'damage': 5, 'range': 2.5, 'attack_speed': 0.8, 'upgrade_cost': 60, 'cost': 120},
                    2: {'damage': 8, 'range': 3, 'attack_speed': 1.0, 'upgrade_cost': 90, 'cost': 180},
                    3: {'damage': 12, 'range': 3.5, 'attack_speed': 1.2, 'upgrade_cost': 0, 'cost': 270}
                }
            }
        return towers
    
    def get_tower(self, tower_type, level):
        return self.towers.get(tower_type, {}).get(level, None)

class EnemyData:
    def __init__(self):
        self.enemies = self.load_data()
    
    def load_data(self):
        enemies = {}
        try:
            with open('enemy_data.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    enemy_type = row['enemy_type']
                    wave = int(row['wave'])
                    if enemy_type not in enemies:
                        enemies[enemy_type] = {}
                    enemies[enemy_type][wave] = {
                        'base_hp': int(row['base_hp']),
                        'hp_growth_rate': float(row['hp_growth_rate']),
                        'count': int(row['count']),
                        'bounty': int(row['bounty']),
                        'speed': float(row['speed']),
                        'armor': int(row['armor'])
                    }
        except FileNotFoundError:
            enemies = {
                'normal': {
                    1: {'base_hp': 50, 'hp_growth_rate': 0.15, 'count': 5, 'bounty': 10, 'speed': 1.0, 'armor': 0},
                    2: {'base_hp': 57, 'hp_growth_rate': 0.15, 'count': 8, 'bounty': 10, 'speed': 1.0, 'armor': 0},
                    3: {'base_hp': 66, 'hp_growth_rate': 0.15, 'count': 10, 'bounty': 10, 'speed': 1.0, 'armor': 0},
                    4: {'base_hp': 76, 'hp_growth_rate': 0.15, 'count': 12, 'bounty': 10, 'speed': 1.0, 'armor': 0},
                    5: {'base_hp': 87, 'hp_growth_rate': 0.15, 'count': 15, 'bounty': 10, 'speed': 1.0, 'armor': 0}
                },
                'fast': {
                    2: {'base_hp': 30, 'hp_growth_rate': 0.12, 'count': 3, 'bounty': 15, 'speed': 1.8, 'armor': 0},
                    3: {'base_hp': 34, 'hp_growth_rate': 0.12, 'count': 5, 'bounty': 15, 'speed': 1.8, 'armor': 0},
                    4: {'base_hp': 38, 'hp_growth_rate': 0.12, 'count': 7, 'bounty': 15, 'speed': 1.8, 'armor': 0},
                    5: {'base_hp': 43, 'hp_growth_rate': 0.12, 'count': 10, 'bounty': 15, 'speed': 1.8, 'armor': 0}
                },
                'tank': {
                    3: {'base_hp': 150, 'hp_growth_rate': 0.2, 'count': 2, 'bounty': 25, 'speed': 0.6, 'armor': 5},
                    4: {'base_hp': 180, 'hp_growth_rate': 0.2, 'count': 4, 'bounty': 25, 'speed': 0.6, 'armor': 5},
                    5: {'base_hp': 216, 'hp_growth_rate': 0.2, 'count': 6, 'bounty': 25, 'speed': 0.6, 'armor': 5}
                },
                'boss': {
                    5: {'base_hp': 500, 'hp_growth_rate': 0.3, 'count': 1, 'bounty': 100, 'speed': 0.4, 'armor': 15}
                }
            }
        return enemies
    
    def get_enemies_for_wave(self, wave):
        enemies = []
        for enemy_type, wave_data in self.enemies.items():
            if wave in wave_data:
                data = wave_data[wave]
                hp = int(data['base_hp'] * (1 + data['hp_growth_rate']) ** (wave - 1))
                for _ in range(data['count']):
                    enemies.append({
                        'type': enemy_type,
                        'hp': hp,
                        'max_hp': hp,
                        'speed': data['speed'],
                        'armor': data['armor'],
                        'bounty': data['bounty']
                    })
        return enemies

class PathFinder:
    def __init__(self, grid, cols, rows):
        self.grid = grid
        self.cols = cols
        self.rows = rows
    
    def bfs(self, start, end):
        queue = deque([start])
        visited = set([start])
        parent = {start: None}
        
        while queue:
            current = queue.popleft()
            
            if current == end:
                path = []
                while current is not None:
                    path.append(current)
                    current = parent[current]
                return path[::-1]
            
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = current[0] + dx, current[1] + dy
                if 0 <= nx < self.cols and 0 <= ny < self.rows:
                    if (nx, ny) not in visited:
                        if self.grid[ny][nx] != 'wall':
                            visited.add((nx, ny))
                            parent[(nx, ny)] = current
                            queue.append((nx, ny))
        
        return None
    
    def is_path_connected(self, start, end):
        return self.bfs(start, end) is not None

class Tower:
    def __init__(self, x, y, tower_type, tower_data):
        self.grid_x = x
        self.grid_y = y
        self.x = x * GRID_SIZE + GRID_SIZE // 2
        self.y = y * GRID_SIZE + GRID_SIZE // 2 + INFO_HEIGHT
        self.type = tower_type
        self.level = 1
        self.tower_data = tower_data
        self.update_stats()
        self.last_attack_time = 0
        self.target = None
        self.current_target = None
    
    def update_stats(self):
        data = self.tower_data.get_tower(self.type, self.level)
        if data:
            self.damage = data['damage']
            self.range = data['range']
            self.attack_speed = data['attack_speed']
            self.upgrade_cost = data['upgrade_cost']
            self.cost = data['cost']
    
    def upgrade(self):
        if self.level < 3:
            self.level += 1
            self.update_stats()
            return True
        return False
    
    def can_upgrade(self):
        return self.level < 3
    
    def get_upgrade_cost(self):
        return self.upgrade_cost
    
    def in_range(self, enemy):
        dx = enemy.x - self.x
        dy = enemy.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= self.range * GRID_SIZE
    
    def attack(self, enemies, current_time):
        attack_interval = 1000 / self.attack_speed
        if current_time - self.last_attack_time >= attack_interval:
            if self.current_target and self.current_target.alive and self.in_range(self.current_target):
                self.target = self.current_target
                self.last_attack_time = current_time
                return self.target
            
            in_range_enemies = [e for e in enemies if self.in_range(e) and e.alive]
            if in_range_enemies:
                self.current_target = max(in_range_enemies, key=lambda e: e.path_index)
                self.target = self.current_target
                self.last_attack_time = current_time
                return self.target
            else:
                self.current_target = None
        
        return None
    
    def draw(self, screen, selected=False):
        colors = {
            'arrow_tower': GREEN,
            'cannon_tower': ORANGE,
            'slow_tower': CYAN
        }
        color = colors.get(self.type, GRAY)
        
        pygame.draw.rect(screen, color, (
            self.grid_x * GRID_SIZE + 4,
            self.grid_y * GRID_SIZE + 4 + INFO_HEIGHT,
            GRID_SIZE - 8,
            GRID_SIZE - 8
        ))
        
        font = pygame.font.Font(None, 20)
        text = font.render(str(self.level), True, WHITE)
        text_rect = text.get_rect(center=(self.x, self.y))
        screen.blit(text, text_rect)
        
        if selected:
            pygame.draw.circle(screen, YELLOW, (self.x, self.y), int(self.range * GRID_SIZE), 2)

class Enemy:
    def __init__(self, enemy_data, path, spawn_delay=0):
        self.type = enemy_data['type']
        self.hp = enemy_data['hp']
        self.max_hp = enemy_data['max_hp']
        self.base_speed = enemy_data['speed']
        self.speed = enemy_data['speed']
        self.armor = enemy_data['armor']
        self.bounty = enemy_data['bounty']
        
        self.path = path
        self.path_index = 0
        self.spawn_delay = spawn_delay
        self.spawned = spawn_delay <= 0
        self.alive = True
        
        if path:
            start_pos = path[0]
            self.x = start_pos[0] * GRID_SIZE + GRID_SIZE // 2
            self.y = start_pos[1] * GRID_SIZE + GRID_SIZE // 2 + INFO_HEIGHT
        
        self.slow_effect = 0
        self.slow_duration = 0
        
        self.progress = 0.0
        
        self.hit_flash = 0
        self.hit_flash_duration = 150
    
    def update(self, dt, current_time):
        if not self.spawned:
            self.spawn_delay -= dt
            if self.spawn_delay <= 0:
                self.spawned = True
            return
        
        if not self.alive or not self.path:
            return
        
        if self.hit_flash > 0:
            self.hit_flash -= dt
            if self.hit_flash < 0:
                self.hit_flash = 0
        
        if self.slow_duration > 0:
            self.slow_duration -= dt
            self.speed = self.base_speed * (1 - self.slow_effect)
        else:
            self.speed = self.base_speed
            self.slow_effect = 0
        
        if self.path_index < len(self.path) - 1:
            current = self.path[self.path_index]
            next_pos = self.path[self.path_index + 1]
            
            target_x = next_pos[0] * GRID_SIZE + GRID_SIZE // 2
            target_y = next_pos[1] * GRID_SIZE + GRID_SIZE // 2 + INFO_HEIGHT
            
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            move_speed = self.speed * GRID_SIZE * dt / 1000
            
            if distance <= move_speed:
                self.x = target_x
                self.y = target_y
                self.path_index += 1
                self.progress = self.path_index / (len(self.path) - 1)
            else:
                ratio = move_speed / distance
                self.x += dx * ratio
                self.y += dy * ratio
    
    def apply_slow(self, slow_amount, duration):
        self.slow_effect = max(self.slow_effect, slow_amount)
        self.slow_duration = max(self.slow_duration, duration)
    
    def take_damage(self, damage):
        actual_damage = max(1, damage - self.armor)
        self.hp -= actual_damage
        if self.hp <= 0:
            self.alive = False
            return True
        return False
    
    def has_reached_end(self):
        return self.path_index >= len(self.path) - 1
    
    def draw(self, screen):
        if not self.spawned or not self.alive:
            return
        
        colors = {
            'normal': RED,
            'fast': YELLOW,
            'tank': PURPLE,
            'boss': ORANGE
        }
        color = colors.get(self.type, RED)
        
        if self.hit_flash > 0:
            color = WHITE
        
        size = 30 if self.type == 'boss' else 20
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), size // 2)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), size // 2, 2)
        
        bar_width = 35
        bar_height = 6
        bar_x = self.x - bar_width // 2
        bar_y = self.y - size // 2 - 12
        
        pygame.draw.rect(screen, BLACK, (bar_x - 1, bar_y - 1, bar_width + 2, bar_height + 2))
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
        hp_ratio = max(0, self.hp / self.max_hp)
        if hp_ratio > 0.5:
            bar_color = GREEN
        elif hp_ratio > 0.25:
            bar_color = YELLOW
        else:
            bar_color = RED
        pygame.draw.rect(screen, bar_color, (bar_x, bar_y, bar_width * hp_ratio, bar_height))

class Bullet:
    def __init__(self, tower, target):
        self.x = tower.x
        self.y = tower.y
        self.target = target
        self.target_start_x = target.x
        self.target_start_y = target.y
        self.target_final_x = target.x
        self.target_final_y = target.y
        self.damage = tower.damage
        self.tower_type = tower.type
        self.alive = True
        self.progress = 0.0
        self.speed = 500
        self.target_was_alive = True
        self.damage_applied = False
    
    def update(self, dt):
        if not self.alive:
            return
        
        if self.target.alive:
            self.target_final_x = self.target.x
            self.target_final_y = self.target.y
        
        self.progress += (self.speed * dt / 1000) / GRID_SIZE
        
        if self.progress >= 1.0:
            self.progress = 1.0
            self.alive = False
            
            if self.target.alive and not self.damage_applied:
                actual_damage = max(1, self.damage - self.target.armor)
                self.target.hp -= actual_damage
                self.target.hit_flash = self.target.hit_flash_duration
                self.damage_applied = True
                
                if self.tower_type == 'slow_tower':
                    self.target.apply_slow(0.5, 2000)
                
                if self.target.hp <= 0:
                    self.target.alive = False
        
        if self.target.alive:
            self.x = self.target_start_x + (self.target.x - self.target_start_x) * self.progress
            self.y = self.target_start_y + (self.target.y - self.target_start_y) * self.progress
        else:
            self.x = self.target_start_x + (self.target_final_x - self.target_start_x) * self.progress
            self.y = self.target_start_y + (self.target_final_y - self.target_start_y) * self.progress
    
    def draw(self, screen):
        if not self.alive:
            return
        
        colors = {
            'arrow_tower': DARK_GREEN,
            'cannon_tower': BROWN,
            'slow_tower': CYAN
        }
        color = colors.get(self.tower_type, WHITE)
        
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 6)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), 4)
        
        if self.progress < 0.8:
            tail_length = 0.3
            tail_progress = max(0, self.progress - tail_length)
            if self.target.alive:
                tail_x = self.target_start_x + (self.target.x - self.target_start_x) * tail_progress
                tail_y = self.target_start_y + (self.target.y - self.target_start_y) * tail_progress
            else:
                tail_x = self.target_start_x + (self.target_final_x - self.target_start_x) * tail_progress
                tail_y = self.target_start_y + (self.target_final_y - self.target_start_y) * tail_progress
            
            pygame.draw.line(screen, color, (int(tail_x), int(tail_y)), (int(self.x), int(self.y)), 2)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("塔防迷宫策略游戏")
        
        self.tower_data = TowerData()
        self.enemy_data = EnemyData()
        
        self.reset_game()
    
    def reset_game(self):
        self.grid = [['empty' for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        self.start_pos = None
        self.end_pos = None
        self.path = []
        
        self.gold = INITIAL_GOLD
        self.score = 0
        self.total_kills = 0
        self.start_time = None
        
        self.current_wave = 0
        self.wave_enemies = []
        self.wave_timer = WAVE_INTERVAL * 1000
        self.wave_active = False
        self.game_over = False
        self.victory = False
        
        self.towers = []
        self.enemies = []
        self.bullets = []
        
        self.game_state = 'editing'
        self.edit_mode = 'start'
        
        self.selected_tower = None
        self.selected_tower_type = 'arrow_tower'
        
        self.path_finder = PathFinder(self.grid, GRID_COLS, GRID_ROWS)
    
    def check_path(self):
        if self.start_pos and self.end_pos:
            self.path_finder.grid = self.grid
            return self.path_finder.bfs(self.start_pos, self.end_pos)
        return None
    
    def start_game(self):
        self.path = self.check_path()
        if not self.path:
            return False
        
        self.game_state = 'playing'
        self.start_time = time.time()
        return True
    
    def spawn_wave(self):
        self.current_wave += 1
        if self.current_wave > TOTAL_WAVES:
            self.victory = True
            self.game_over = True
            self.save_game_record()
            return
        
        self.wave_enemies = self.enemy_data.get_enemies_for_wave(self.current_wave)
        self.wave_active = True
        
        spawn_delay = 0
        for enemy_data in self.wave_enemies:
            enemy = Enemy(enemy_data, self.path, spawn_delay)
            self.enemies.append(enemy)
            spawn_delay += 500
    
    def update(self, dt, current_time):
        if self.game_state == 'editing':
            return
        
        if self.game_over:
            return
        
        if not self.wave_active:
            self.wave_timer -= dt
            if self.wave_timer <= 0:
                self.spawn_wave()
                self.wave_timer = WAVE_INTERVAL * 1000
        
        for enemy in self.enemies:
            enemy.update(dt, current_time)
            
            if enemy.has_reached_end() and enemy.alive:
                self.game_over = True
                return
            
            if not enemy.alive and enemy.spawned:
                self.gold += enemy.bounty
                self.score += enemy.bounty * 10
                self.total_kills += 1
        
        self.enemies = [e for e in self.enemies if e.alive or not e.spawned]
        
        alive_spawned = [e for e in self.enemies if e.alive and e.spawned]
        if self.wave_active and len(alive_spawned) == 0:
            self.wave_active = False
        
        for tower in self.towers:
            target = tower.attack(self.enemies, current_time)
            if target:
                bullet = Bullet(tower, target)
                self.bullets.append(bullet)
        
        for bullet in self.bullets:
            bullet.update(dt)
        
        self.bullets = [b for b in self.bullets if b.alive]
    
    def place_tower(self, grid_x, grid_y):
        if self.grid[grid_y][grid_x] != 'empty':
            return False
        
        tower_cost = self.tower_data.get_tower(self.selected_tower_type, 1)['cost']
        if self.gold < tower_cost:
            return False
        
        self.grid[grid_y][grid_x] = 'tower'
        temp_path = self.check_path()
        self.grid[grid_y][grid_x] = 'empty'
        
        if not temp_path:
            return False
        
        tower = Tower(grid_x, grid_y, self.selected_tower_type, self.tower_data)
        self.towers.append(tower)
        self.gold -= tower_cost
        self.grid[grid_y][grid_x] = 'tower'
        self.path = temp_path
        
        for enemy in self.enemies:
            enemy.path = self.path
        
        return True
    
    def upgrade_tower(self, tower):
        if not tower.can_upgrade():
            return False
        
        upgrade_cost = tower.get_upgrade_cost()
        if self.gold < upgrade_cost:
            return False
        
        tower.upgrade()
        self.gold -= upgrade_cost
        return True
    
    def sell_tower(self, tower):
        sell_value = tower.cost // 2
        self.gold += sell_value
        self.towers.remove(tower)
        self.grid[tower.grid_y][tower.grid_x] = 'empty'
        self.selected_tower = None
        
        self.path = self.check_path()
        for enemy in self.enemies:
            enemy.path = self.path
    
    def save_game_record(self):
        time_used = time.time() - self.start_time if self.start_time else 0
        
        if self.victory:
            if self.gold >= 500:
                rating = 'S'
            elif self.gold >= 300:
                rating = 'A'
            else:
                rating = 'B'
        else:
            if self.current_wave >= 4:
                rating = 'C'
            elif self.current_wave >= 2:
                rating = 'D'
            else:
                rating = 'F'
        
        try:
            with open('game_records.csv', 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    self.current_wave,
                    self.score,
                    self.total_kills,
                    f"{time_used:.1f}",
                    rating,
                    self.gold
                ])
        except Exception as e:
            print(f"保存游戏记录失败: {e}")
    
    def draw(self, current_time):
        self.screen.fill(LIGHT_GRAY)
        
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE + INFO_HEIGHT, GRID_SIZE, GRID_SIZE)
                
                cell_color = WHITE
                if self.grid[y][x] == 'wall':
                    cell_color = GRAY
                elif (x, y) == self.start_pos:
                    cell_color = GREEN
                elif (x, y) == self.end_pos:
                    cell_color = RED
                
                pygame.draw.rect(self.screen, cell_color, rect)
                pygame.draw.rect(self.screen, BLACK, rect, 1)
        
        if self.path and self.game_state == 'playing':
            for x, y in self.path:
                rect = pygame.Rect(x * GRID_SIZE + 5, y * GRID_SIZE + 5 + INFO_HEIGHT, GRID_SIZE - 10, GRID_SIZE - 10)
                pygame.draw.rect(self.screen, (200, 200, 255), rect)
        
        for tower in self.towers:
            tower.draw(self.screen, tower == self.selected_tower)
        
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        self.draw_info_bar()
        self.draw_sidebar()
        
        if self.game_over:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def draw_info_bar(self):
        info_rect = pygame.Rect(0, 0, SCREEN_WIDTH, INFO_HEIGHT)
        pygame.draw.rect(self.screen, DARK_GREEN, info_rect)
        pygame.draw.rect(self.screen, BLACK, info_rect, 2)
        
        font = pygame.font.Font(None, 28)
        label_font = pygame.font.Font(None, 20)
        
        gold_label = label_font.render("金币", True, WHITE)
        gold_value = font.render(f"{self.gold}", True, YELLOW)
        
        score_label = label_font.render("得分", True, WHITE)
        score_value = font.render(f"{self.score}", True, WHITE)
        
        wave_label = label_font.render("波次", True, WHITE)
        wave_value = font.render(f"{self.current_wave}/{TOTAL_WAVES}", True, WHITE)
        
        kills_label = label_font.render("击杀", True, WHITE)
        kills_value = font.render(f"{self.total_kills}", True, WHITE)
        
        if not self.wave_active and self.game_state == 'playing' and not self.game_over:
            next_label = label_font.render("下一波倒计时", True, WHITE)
            next_value = font.render(f"{int(self.wave_timer / 1000) + 1}秒", True, ORANGE)
        else:
            next_label = label_font.render("剩余敌人", True, WHITE)
            remaining = len([e for e in self.enemies if e.alive and e.spawned])
            next_value = font.render(f"{remaining}", True, ORANGE)
        
        self.screen.blit(gold_label, (20, 8))
        self.screen.blit(gold_value, (20, 32))
        
        self.screen.blit(score_label, (110, 8))
        self.screen.blit(score_value, (110, 32))
        
        self.screen.blit(wave_label, (200, 8))
        self.screen.blit(wave_value, (200, 32))
        
        self.screen.blit(kills_label, (310, 8))
        self.screen.blit(kills_value, (310, 32))
        
        self.screen.blit(next_label, (420, 8))
        self.screen.blit(next_value, (420, 32))
        
        if self.game_state == 'playing' and not self.game_over and not self.wave_active:
            skip_button = pygame.Rect(GRID_COLS * GRID_SIZE - 130, 15, 120, 40)
            pygame.draw.rect(self.screen, ORANGE, skip_button)
            pygame.draw.rect(self.screen, BLACK, skip_button, 2)
            skip_text = font.render("开始下一波", True, WHITE)
            text_rect = skip_text.get_rect(center=skip_button.center)
            self.screen.blit(skip_text, text_rect)
    
    def draw_sidebar(self):
        sidebar_rect = pygame.Rect(GRID_COLS * GRID_SIZE, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT)
        
        if self.game_state == 'editing':
            pygame.draw.rect(self.screen, DARK_GRAY, sidebar_rect)
        else:
            pygame.draw.rect(self.screen, BLACK, sidebar_rect)
        
        pygame.draw.rect(self.screen, GRAY, sidebar_rect, 2)
        
        font = pygame.font.Font(None, 24)
        small_font = pygame.font.Font(None, 20)
        
        if self.game_state == 'editing':
            mode_text = font.render(f"编辑模式", True, WHITE)
            self.screen.blit(mode_text, (GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 10))
            
            modes = [
                ('start', '设置起点', GREEN),
                ('end', '设置终点', RED),
                ('wall', '绘制墙体', GRAY),
                ('clear', '清除格子', WHITE)
            ]
            
            for i, (mode, text, color) in enumerate(modes):
                y = INFO_HEIGHT + 50 + i * 40
                rect = pygame.Rect(GRID_COLS * GRID_SIZE + 10, y, 160, 35)
                
                pygame.draw.rect(self.screen, (80, 80, 80), rect)
                
                if self.edit_mode == mode:
                    pygame.draw.rect(self.screen, YELLOW, rect, 2)
                
                pygame.draw.rect(self.screen, color, (rect.x + 5, rect.y + 5, 25, 25))
                mode_label = small_font.render(text, True, WHITE)
                self.screen.blit(mode_label, (rect.x + 35, rect.y + 8))
            
            start_button = pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 220, 160, 40)
            pygame.draw.rect(self.screen, GREEN, start_button)
            pygame.draw.rect(self.screen, BLACK, start_button, 2)
            start_text = font.render("开始游戏", True, WHITE)
            self.screen.blit(start_text, (GRID_COLS * GRID_SIZE + 35, INFO_HEIGHT + 228))
            
            if self.start_pos and self.end_pos:
                path_status = self.check_path()
                if path_status:
                    status_text = small_font.render("路径连通 ✓", True, GREEN)
                else:
                    status_text = small_font.render("路径不通 ✗", True, RED)
            else:
                status_text = small_font.render("请设置起点和终点", True, YELLOW)
            self.screen.blit(status_text, (GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 270))
        
        elif self.game_state == 'playing':
            tower_text = font.render("选择防御塔", True, WHITE)
            self.screen.blit(tower_text, (GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 10))
            
            tower_types = [
                ('arrow_tower', '箭塔', GREEN),
                ('cannon_tower', '炮塔', ORANGE),
                ('slow_tower', '减速塔', CYAN)
            ]
            
            for i, (tower_type, text, color) in enumerate(tower_types):
                y = INFO_HEIGHT + 40 + i * 50
                rect = pygame.Rect(GRID_COLS * GRID_SIZE + 10, y, 160, 45)
                
                pygame.draw.rect(self.screen, (50, 50, 50), rect)
                
                if self.selected_tower_type == tower_type:
                    pygame.draw.rect(self.screen, YELLOW, rect, 2)
                
                cost = self.tower_data.get_tower(tower_type, 1)['cost']
                can_afford = self.gold >= cost
                
                pygame.draw.rect(self.screen, color if can_afford else (100, 100, 100), 
                               (rect.x + 5, rect.y + 5, 35, 35))
                
                tower_label = small_font.render(text, True, WHITE)
                cost_label = small_font.render(f"费用: {cost}", True, YELLOW)
                self.screen.blit(tower_label, (rect.x + 45, rect.y + 5))
                self.screen.blit(cost_label, (rect.x + 45, rect.y + 22))
            
            if self.selected_tower:
                info_y = INFO_HEIGHT + 200
                pygame.draw.rect(self.screen, (50, 50, 50), 
                               (GRID_COLS * GRID_SIZE + 5, info_y, 170, 150))
                pygame.draw.rect(self.screen, GRAY, 
                               (GRID_COLS * GRID_SIZE + 5, info_y, 170, 150), 2)
                
                tower_names = {'arrow_tower': '箭塔', 'cannon_tower': '炮塔', 'slow_tower': '减速塔'}
                name = tower_names.get(self.selected_tower.type, '未知')
                
                info_text = small_font.render(f"{name} Lv.{self.selected_tower.level}", True, WHITE)
                damage_text = small_font.render(f"伤害: {self.selected_tower.damage}", True, WHITE)
                range_text = small_font.render(f"射程: {self.selected_tower.range}", True, WHITE)
                speed_text = small_font.render(f"攻速: {self.selected_tower.attack_speed}/秒", True, WHITE)
                
                self.screen.blit(info_text, (GRID_COLS * GRID_SIZE + 15, info_y + 10))
                self.screen.blit(damage_text, (GRID_COLS * GRID_SIZE + 15, info_y + 35))
                self.screen.blit(range_text, (GRID_COLS * GRID_SIZE + 15, info_y + 60))
                self.screen.blit(speed_text, (GRID_COLS * GRID_SIZE + 15, info_y + 85))
                
                if self.selected_tower.can_upgrade():
                    upgrade_cost = self.selected_tower.get_upgrade_cost()
                    upgrade_button = pygame.Rect(GRID_COLS * GRID_SIZE + 15, info_y + 110, 75, 30)
                    can_upgrade = self.gold >= upgrade_cost
                    pygame.draw.rect(self.screen, GREEN if can_upgrade else (100, 100, 100), upgrade_button)
                    upgrade_text = small_font.render(f"升级({upgrade_cost})", True, WHITE)
                    self.screen.blit(upgrade_text, (GRID_COLS * GRID_SIZE + 18, info_y + 117))
                else:
                    max_text = small_font.render("已满级", True, YELLOW)
                    self.screen.blit(max_text, (GRID_COLS * GRID_SIZE + 15, info_y + 117))
                
                sell_button = pygame.Rect(GRID_COLS * GRID_SIZE + 95, info_y + 110, 75, 30)
                pygame.draw.rect(self.screen, RED, sell_button)
                sell_value = self.selected_tower.cost // 2
                sell_text = small_font.render(f"出售(+{sell_value})", True, WHITE)
                self.screen.blit(sell_text, (GRID_COLS * GRID_SIZE + 98, info_y + 117))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        font = pygame.font.Font(None, 48)
        small_font = pygame.font.Font(None, 28)
        
        if self.victory:
            title_text = font.render("胜利！", True, GREEN)
        else:
            title_text = font.render("游戏结束", True, RED)
        
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title_text, title_rect)
        
        info_texts = [
            f"完成波次: {self.current_wave}/{TOTAL_WAVES}",
            f"总得分: {self.score}",
            f"总击杀: {self.total_kills}",
            f"剩余金币: {self.gold}"
        ]
        
        for i, text in enumerate(info_texts):
            rendered = small_font.render(text, True, WHITE)
            rect = rendered.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20 + i * 35))
            self.screen.blit(rendered, rect)
        
        restart_button = pygame.Rect(SCREEN_WIDTH // 2 - 70, SCREEN_HEIGHT // 2 + 100, 140, 50)
        pygame.draw.rect(self.screen, GREEN, restart_button)
        restart_text = small_font.render("重新开始", True, WHITE)
        restart_rect = restart_text.get_rect(center=restart_button.center)
        self.screen.blit(restart_text, restart_rect)
    
    def handle_click(self, pos, button):
        x, y = pos
        
        if self.game_over:
            restart_button = pygame.Rect(SCREEN_WIDTH // 2 - 70, SCREEN_HEIGHT // 2 + 100, 140, 50)
            if restart_button.collidepoint(pos):
                self.reset_game()
            return
        
        if self.game_state == 'playing' and not self.game_over and not self.wave_active:
            skip_button = pygame.Rect(GRID_COLS * GRID_SIZE - 130, 15, 120, 40)
            if skip_button.collidepoint(pos):
                self.spawn_wave()
                self.wave_timer = WAVE_INTERVAL * 1000
                return
        
        if x < GRID_COLS * GRID_SIZE and y > INFO_HEIGHT:
            grid_x = x // GRID_SIZE
            grid_y = (y - INFO_HEIGHT) // GRID_SIZE
            
            if self.game_state == 'editing':
                if self.edit_mode == 'start':
                    if (grid_x, grid_y) != self.end_pos:
                        if self.start_pos:
                            old_x, old_y = self.start_pos
                            self.grid[old_y][old_x] = 'empty'
                        self.start_pos = (grid_x, grid_y)
                        self.grid[grid_y][grid_x] = 'start'
                elif self.edit_mode == 'end':
                    if (grid_x, grid_y) != self.start_pos:
                        if self.end_pos:
                            old_x, old_y = self.end_pos
                            self.grid[old_y][old_x] = 'empty'
                        self.end_pos = (grid_x, grid_y)
                        self.grid[grid_y][grid_x] = 'end'
                elif self.edit_mode == 'wall':
                    if (grid_x, grid_y) not in [self.start_pos, self.end_pos]:
                        self.grid[grid_y][grid_x] = 'wall'
                elif self.edit_mode == 'clear':
                    if (grid_x, grid_y) == self.start_pos:
                        self.start_pos = None
                    elif (grid_x, grid_y) == self.end_pos:
                        self.end_pos = None
                    self.grid[grid_y][grid_x] = 'empty'
            
            elif self.game_state == 'playing':
                clicked_tower = None
                for tower in self.towers:
                    if tower.grid_x == grid_x and tower.grid_y == grid_y:
                        clicked_tower = tower
                        break
                
                if clicked_tower:
                    self.selected_tower = clicked_tower
                else:
                    self.selected_tower = None
                    self.place_tower(grid_x, grid_y)
        
        elif x >= GRID_COLS * GRID_SIZE:
            if self.game_state == 'editing':
                mode_buttons = [
                    (pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 50, 180, 35), 'start'),
                    (pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 90, 180, 35), 'end'),
                    (pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 130, 180, 35), 'wall'),
                    (pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 170, 180, 35), 'clear')
                ]
                
                for rect, mode in mode_buttons:
                    if rect.collidepoint(pos):
                        self.edit_mode = mode
                        break
                
                start_button = pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 220, 180, 40)
                if start_button.collidepoint(pos):
                    self.start_game()
            
            elif self.game_state == 'playing':
                tower_buttons = [
                    (pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 40, 180, 45), 'arrow_tower'),
                    (pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 90, 180, 45), 'cannon_tower'),
                    (pygame.Rect(GRID_COLS * GRID_SIZE + 10, INFO_HEIGHT + 140, 180, 45), 'slow_tower')
                ]
                
                for rect, tower_type in tower_buttons:
                    if rect.collidepoint(pos):
                        self.selected_tower_type = tower_type
                        self.selected_tower = None
                        break
                
                if self.selected_tower:
                    info_y = INFO_HEIGHT + 200
                    
                    if self.selected_tower.can_upgrade():
                        upgrade_button = pygame.Rect(GRID_COLS * GRID_SIZE + 15, info_y + 110, 85, 30)
                        if upgrade_button.collidepoint(pos):
                            self.upgrade_tower(self.selected_tower)
                    
                    sell_button = pygame.Rect(GRID_COLS * GRID_SIZE + 105, info_y + 110, 85, 30)
                    if sell_button.collidepoint(pos):
                        self.sell_tower(self.selected_tower)

def main():
    game = Game()
    clock = pygame.time.Clock()
    running = True
    
    while running:
        dt = clock.tick(60)
        current_time = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                game.handle_click(event.pos, event.button)
        
        game.update(dt, current_time)
        game.draw(current_time)
    
    pygame.quit()

if __name__ == "__main__":
    main()
