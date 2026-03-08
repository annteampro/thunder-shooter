#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
雷电风格射击游戏 - 核心实现
Raiden-style Shooting Game - Core Implementation

技术栈：Python + Pygame
游戏类型：纵向卷轴射击游戏

功能特性:
- 玩家飞机控制 (键盘方向键/WASD)
- 子弹发射系统 (自动/手动)
- 敌机生成和移动 (多种类型)
- 碰撞检测系统
- 分数系统
- 生命系统
- 道具系统 (可扩展)

作者：Ann (AI 编程大师)
日期：2026-03-08
"""

import pygame
import random
import math
from enum import Enum
from typing import List, Optional, Tuple
from dataclasses import dataclass, field

# ==================== 配置常量 ====================

# 屏幕设置
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 640
FPS = 60

# 颜色定义 (RGB)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_RED = (255, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (0, 0, 255)
COLOR_YELLOW = (255, 255, 0)
COLOR_CYAN = (0, 255, 255)
COLOR_PURPLE = (128, 0, 128)
COLOR_ORANGE = (255, 165, 0)

# 玩家设置
PLAYER_SPEED = 5
PLAYER_MAX_HP = 3
PLAYER_SHOOT_DELAY = 150  # 毫秒

# 敌机设置
ENEMY_SPAWN_DELAY = 1500  # 毫秒
ENEMY_TYPES = ['small', 'medium', 'large']

# 子弹设置
BULLET_SPEED = 10
ENEMY_BULLET_SPEED = 5

# ==================== 游戏状态枚举 ====================

class GameState(Enum):
    """游戏状态枚举"""
    MENU = 1        # 主菜单
    PLAYING = 2     # 游戏中
    PAUSED = 3      # 暂停
    GAME_OVER = 4   # 游戏结束


# ==================== 数据类定义 ====================

@dataclass
class Vector2D:
    """二维向量类"""
    x: float = 0.0
    y: float = 0.0
    
    def __add__(self, other: 'Vector2D') -> 'Vector2D':
        return Vector2D(self.x + other.x, self.y + other.y)
    
    def __mul__(self, scalar: float) -> 'Vector2D':
        return Vector2D(self.x * scalar, self.y * scalar)


@dataclass
class GameObject:
    """游戏对象基类"""
    x: float
    y: float
    width: int
    height: int
    speed: float = 0.0
    active: bool = True
    
    @property
    def rect(self) -> pygame.Rect:
        """获取碰撞矩形"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    @property
    def center(self) -> Tuple[float, float]:
        """获取中心点坐标"""
        return (self.x + self.width / 2, self.y + self.height / 2)
    
    def collides_with(self, other: 'GameObject') -> bool:
        """检测与另一个对象的碰撞"""
        return self.rect.colliderect(other.rect)
    
    def is_out_of_bounds(self, screen_height: int) -> bool:
        """检查是否超出屏幕边界"""
        return (self.y > screen_height or 
                self.y + self.height < 0 or
                self.x > SCREEN_WIDTH or
                self.x + self.width < 0)


# ==================== 玩家飞机类 ====================

class Player(GameObject):
    """玩家飞机类"""
    
    def __init__(self, x: float = None, y: float = None):
        """
        初始化玩家飞机
        
        Args:
            x: 初始 X 坐标 (默认居中)
            y: 初始 Y 坐标 (默认底部)
        """
        if x is None:
            x = SCREEN_WIDTH / 2
        if y is None:
            y = SCREEN_HEIGHT - 100
            
        super().__init__(x, y, 50, 50, PLAYER_SPEED)
        
        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP
        self.score = 0
        self.lives = 3
        self.shoot_timer = 0
        self.invincible = False
        self.invincible_timer = 0
        self.power_level = 1  # 武器等级
        
        # 动画相关
        self.animation_frame = 0
        self.animation_timer = 0
        
    def update(self, keys: pygame.key.ScancodeWrapper, dt: float):
        """
        更新玩家状态
        
        Args:
            keys: 键盘状态
            dt: 时间增量 (秒)
        """
        # 水平移动
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
            
        # 垂直移动
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
            
        # 边界限制
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
        
        # 更新无敌状态
        if self.invincible:
            self.invincible_timer -= dt * 1000
            if self.invincible_timer <= 0:
                self.invincible = False
                
        # 更新射击计时器
        if self.shoot_timer > 0:
            self.shoot_timer -= dt * 1000
            
    def can_shoot(self) -> bool:
        """检查是否可以射击"""
        return self.shoot_timer <= 0
    
    def shoot(self) -> List['Bullet']:
        """
        发射子弹
        
        Returns:
            子弹列表
        """
        if not self.can_shoot():
            return []
            
        self.shoot_timer = PLAYER_SHOOT_DELAY
        bullets = []
        
        # 根据武器等级发射不同数量的子弹
        if self.power_level == 1:
            # 单发
            bullets.append(Bullet(
                self.x + self.width / 2 - 2,
                self.y,
                4, 10,
                COLOR_YELLOW,
                is_player_bullet=True
            ))
        elif self.power_level == 2:
            # 双发
            bullets.append(Bullet(
                self.x + 10,
                self.y,
                4, 10,
                COLOR_YELLOW,
                is_player_bullet=True
            ))
            bullets.append(Bullet(
                self.x + self.width - 14,
                self.y,
                4, 10,
                COLOR_YELLOW,
                is_player_bullet=True
            ))
        else:
            # 三发 (散射)
            bullets.append(Bullet(
                self.x + self.width / 2 - 2,
                self.y,
                4, 10,
                COLOR_YELLOW,
                is_player_bullet=True
            ))
            bullets.append(Bullet(
                self.x + 5,
                self.y + 10,
                4, 10,
                COLOR_CYAN,
                is_player_bullet=True,
                angle=-15
            ))
            bullets.append(Bullet(
                self.x + self.width - 9,
                self.y + 10,
                4, 10,
                COLOR_CYAN,
                is_player_bullet=True,
                angle=15
            ))
            
        return bullets
    
    def take_damage(self, damage: int = 1):
        """
        受到伤害
        
        Args:
            damage: 伤害值
        """
        if self.invincible:
            return
            
        self.hp -= damage
        if self.hp <= 0:
            self.hp = self.max_hp
            self.lives -= 1
            self.invincible = True
            self.invincible_timer = 2000  # 2 秒无敌时间
            self.power_level = 1  # 重置武器等级
            
    def heal(self, amount: int = 1):
        """
        治疗
        
        Args:
            amount: 治疗量
        """
        self.hp = min(self.hp + amount, self.max_hp)
        
    def power_up(self):
        """升级武器"""
        self.power_level = min(self.power_level + 1, 3)
        
    def draw(self, screen: pygame.Surface):
        """
        绘制玩家飞机
        
        Args:
            screen: Pygame 屏幕表面
        """
        # 无敌状态闪烁效果
        if self.invincible and int(self.invincible_timer / 100) % 2 == 0:
            return
            
        # 绘制飞机主体 (三角形)
        points = [
            (self.x + self.width / 2, self.y),  # 顶部
            (self.x, self.y + self.height),      # 左下
            (self.x + self.width, self.y + self.height)  # 右下
        ]
        pygame.draw.polygon(screen, COLOR_BLUE, points)
        
        # 绘制机翼
        wing_points = [
            (self.x + self.width / 2, self.y + 20),
            (self.x - 10, self.y + 40),
            (self.x + 10, self.y + 40)
        ]
        pygame.draw.polygon(screen, COLOR_CYAN, wing_points)
        
        wing_points = [
            (self.x + self.width / 2, self.y + 20),
            (self.x + self.width - 10, self.y + 40),
            (self.x + self.width + 10, self.y + 40)
        ]
        pygame.draw.polygon(screen, COLOR_CYAN, wing_points)
        
        # 绘制引擎火焰
        flame_height = random.randint(10, 20)
        flame_points = [
            (self.x + self.width / 2 - 5, self.y + self.height),
            (self.x + self.width / 2 + 5, self.y + self.height),
            (self.x + self.width / 2, self.y + self.height + flame_height)
        ]
        pygame.draw.polygon(screen, COLOR_ORANGE, flame_points)


# ==================== 敌机类 ====================

class EnemyType(Enum):
    """敌机类型枚举"""
    SMALL = 1   # 小型敌机
    MEDIUM = 2  # 中型敌机
    LARGE = 3   # 大型敌机 (Boss)


@dataclass
class EnemyConfig:
    """敌机配置数据类"""
    enemy_type: EnemyType
    width: int
    height: int
    hp: int
    speed: float
    score: int
    color: Tuple[int, int, int]
    shoot_probability: float = 0.0


# 敌机配置表
ENEMY_CONFIGS = {
    EnemyType.SMALL: EnemyConfig(
        EnemyType.SMALL, 30, 30, 1, 3, 100, COLOR_RED, 0.01
    ),
    EnemyType.MEDIUM: EnemyConfig(
        EnemyType.MEDIUM, 50, 50, 5, 2, 300, COLOR_PURPLE, 0.02
    ),
    EnemyType.LARGE: EnemyConfig(
        EnemyType.LARGE, 80, 80, 20, 1, 1000, COLOR_ORANGE, 0.05
    ),
}


class Enemy(GameObject):
    """敌机类"""
    
    def __init__(self, enemy_type: EnemyType = EnemyType.SMALL, 
                 x: float = None, y: float = -50):
        """
        初始化敌机
        
        Args:
            enemy_type: 敌机类型
            x: X 坐标 (默认随机)
            y: Y 坐标 (默认屏幕外顶部)
        """
        config = ENEMY_CONFIGS[enemy_type]
        
        if x is None:
            x = random.randint(0, SCREEN_WIDTH - config.width)
            
        super().__init__(x, y, config.width, config.height, config.speed)
        
        self.enemy_type = enemy_type
        self.hp = config.hp
        self.max_hp = config.hp
        self.score_value = config.score
        self.color = config.color
        self.shoot_probability = config.shoot_probability
        
        # 移动模式
        self.move_pattern = random.choice(['straight', 'sine', 'zigzag'])
        self.move_timer = 0
        self.initial_x = x
        
    def update(self, dt: float):
        """
        更新敌机状态
        
        Args:
            dt: 时间增量 (秒)
        """
        self.move_timer += dt
        
        # 根据移动模式更新位置
        if self.move_pattern == 'straight':
            self.y += self.speed
        elif self.move_pattern == 'sine':
            self.y += self.speed
            self.x = self.initial_x + math.sin(self.move_timer * 3) * 50
        elif self.move_pattern == 'zigzag':
            self.y += self.speed
            if int(self.move_timer * 2) % 2 == 0:
                self.x += 2
            else:
                self.x -= 2
                
        # 边界限制
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        
    def can_shoot(self) -> bool:
        """检查是否可以射击"""
        return random.random() < self.shoot_probability
    
    def shoot(self) -> List['Bullet']:
        """
        发射子弹
        
        Returns:
            子弹列表
        """
        if not self.can_shoot():
            return []
            
        bullets = []
        
        if self.enemy_type == EnemyType.LARGE:
            # 大型敌机发射散射子弹
            for angle in [-30, -15, 0, 15, 30]:
                bullets.append(Bullet(
                    self.x + self.width / 2 - 2,
                    self.y + self.height,
                    6, 12,
                    COLOR_RED,
                    is_player_bullet=False,
                    angle=angle
                ))
        else:
            # 普通敌机发射单发子弹
            bullets.append(Bullet(
                self.x + self.width / 2 - 2,
                self.y + self.height,
                5, 10,
                COLOR_RED,
                is_player_bullet=False
            ))
            
        return bullets
    
    def take_damage(self, damage: int = 1) -> bool:
        """
        受到伤害
        
        Args:
            damage: 伤害值
            
        Returns:
            是否被击毁
        """
        self.hp -= damage
        return self.hp <= 0
    
    def draw(self, screen: pygame.Surface):
        """
        绘制敌机
        
        Args:
            screen: Pygame 屏幕表面
        """
        # 根据类型绘制不同形状
        if self.enemy_type == EnemyType.SMALL:
            # 小型敌机 - 倒三角形
            points = [
                (self.x, self.y),
                (self.x + self.width, self.y),
                (self.x + self.width / 2, self.y + self.height)
            ]
            pygame.draw.polygon(screen, self.color, points)
        elif self.enemy_type == EnemyType.MEDIUM:
            # 中型敌机 - 菱形
            points = [
                (self.x + self.width / 2, self.y),
                (self.x + self.width, self.y + self.height / 2),
                (self.x + self.width / 2, self.y + self.height),
                (self.x, self.y + self.height / 2)
            ]
            pygame.draw.polygon(screen, self.color, points)
        else:
            # 大型敌机 - 圆形
            pygame.draw.circle(
                screen, self.color,
                (int(self.x + self.width / 2), int(self.y + self.height / 2)),
                int(self.width / 2)
            )
            # 绘制血条
            self._draw_health_bar(screen)
            
    def _draw_health_bar(self, screen: pygame.Surface):
        """绘制血条"""
        bar_width = self.width
        bar_height = 5
        bar_x = self.x
        bar_y = self.y - 10
        
        # 背景
        pygame.draw.rect(screen, COLOR_BLACK, 
                        (bar_x, bar_y, bar_width, bar_height))
        # 血量
        hp_ratio = self.hp / self.max_hp
        hp_width = int(bar_width * hp_ratio)
        hp_color = COLOR_GREEN if hp_ratio > 0.5 else COLOR_RED
        pygame.draw.rect(screen, hp_color,
                        (bar_x, bar_y, hp_width, bar_height))


# ==================== 子弹类 ====================

class Bullet(GameObject):
    """子弹类"""
    
    def __init__(self, x: float, y: float, width: int, height: int,
                 color: Tuple[int, int, int], speed: float = None,
                 is_player_bullet: bool = True, angle: float = 0):
        """
        初始化子弹
        
        Args:
            x: X 坐标
            y: Y 坐标
            width: 宽度
            height: 高度
            color: 颜色
            speed: 速度 (默认根据类型)
            is_player_bullet: 是否玩家子弹
            angle: 发射角度 (度)
        """
        super().__init__(x, y, width, height, 
                        speed if speed else (BULLET_SPEED if is_player_bullet 
                                            else ENEMY_BULLET_SPEED))
        
        self.color = color
        self.is_player_bullet = is_player_bullet
        self.angle = angle  # 角度 (度)
        
        # 计算速度向量
        if angle != 0:
            rad = math.radians(angle)
            self.vx = self.speed * math.sin(rad)
            self.vy = self.speed * math.cos(rad) * (-1 if is_player_bullet else 1)
        else:
            self.vx = 0
            self.vy = -self.speed if is_player_bullet else self.speed
            
    def update(self, dt: float):
        """
        更新子弹位置
        
        Args:
            dt: 时间增量 (秒)
        """
        self.x += self.vx
        self.y += self.vy
        
    def draw(self, screen: pygame.Surface):
        """
        绘制子弹
        
        Args:
            screen: Pygame 屏幕表面
        """
        pygame.draw.ellipse(screen, self.color, self.rect)


# ==================== 爆炸效果类 ====================

class Explosion(GameObject):
    """爆炸效果类"""
    
    def __init__(self, x: float, y: float, size: int = 30):
        """
        初始化爆炸效果
        
        Args:
            x: X 坐标
            y: Y 坐标
            size: 爆炸大小
        """
        super().__init__(x, y, size, size)
        
        self.frame = 0
        self.max_frames = 10
        self.active = True
        
    def update(self, dt: float):
        """更新爆炸动画"""
        self.frame += 1
        if self.frame >= self.max_frames:
            self.active = False
            
    def draw(self, screen: pygame.Surface):
        """绘制爆炸效果"""
        # 爆炸半径随帧数变化
        radius = int(self.width / 2 * (1 - self.frame / self.max_frames))
        if radius > 0:
            # 外圈
            pygame.draw.circle(screen, COLOR_ORANGE,
                             (int(self.x + self.width / 2), 
                              int(self.y + self.height / 2)),
                             radius)
            # 内圈
            inner_radius = int(radius * 0.6)
            if inner_radius > 0:
                pygame.draw.circle(screen, COLOR_YELLOW,
                                 (int(self.x + self.width / 2), 
                                  int(self.y + self.height / 2)),
                                 inner_radius)


# ==================== 游戏主类 ====================

class Game:
    """游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        pygame.init()
        pygame.mixer.init()
        
        # 创建窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("雷电射击游戏 - Raiden Style Shooter")
        
        # 时钟
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.state = GameState.MENU
        self.running = True
        
        # 游戏对象
        self.player: Optional[Player] = None
        self.enemies: List[Enemy] = []
        self.player_bullets: List[Bullet] = []
        self.enemy_bullets: List[Bullet] = []
        self.explosions: List[Explosion] = []
        
        # 计时器
        self.enemy_spawn_timer = 0
        self.game_time = 0
        
        # 字体
        self.font_large = pygame.font.Font(None, 74)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        # 背景星星
        self.stars = [(random.randint(0, SCREEN_WIDTH), 
                      random.randint(0, SCREEN_HEIGHT),
                      random.randint(1, 3)) for _ in range(50)]
        
    def reset_game(self):
        """重置游戏"""
        self.player = Player()
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.explosions = []
        self.enemy_spawn_timer = 0
        self.game_time = 0
        
    def spawn_enemy(self):
        """生成敌机"""
        # 根据游戏时间调整难度
        difficulty = min(self.game_time / 60000, 1.0)  # 0-1
        
        # 随机选择敌机类型 (时间越长，大型敌机概率越高)
        rand = random.random()
        if rand < 0.1 + difficulty * 0.2:
            enemy_type = EnemyType.LARGE
        elif rand < 0.4 + difficulty * 0.3:
            enemy_type = EnemyType.MEDIUM
        else:
            enemy_type = EnemyType.SMALL
            
        enemy = Enemy(enemy_type)
        self.enemies.append(enemy)
        
    def check_collisions(self):
        """碰撞检测"""
        # 玩家子弹 vs 敌机
        for bullet in self.player_bullets[:]:
            for enemy in self.enemies[:]:
                if bullet.collides_with(enemy):
                    bullet.active = False
                    if enemy.take_damage():
                        # 敌机被击毁
                        enemy.active = False
                        self.player.score += enemy.score_value
                        self.explosions.append(
                            Explosion(enemy.x, enemy.y, enemy.width)
                        )
                    break
                    
        # 敌机/敌机子弹 vs 玩家
        if self.player and not self.player.invincible:
            # 敌机撞击
            for enemy in self.enemies[:]:
                if enemy.collides_with(self.player):
                    enemy.active = False
                    self.player.take_damage()
                    self.explosions.append(
                        Explosion(enemy.x, enemy.y, enemy.width)
                    )
                    
            # 敌机子弹击中
            for bullet in self.enemy_bullets[:]:
                if bullet.collides_with(self.player):
                    bullet.active = False
                    self.player.take_damage()
                    
        # 检查游戏结束
        if self.player and self.player.lives <= 0:
            self.state = GameState.GAME_OVER
            
    def update(self, dt: float):
        """
        更新游戏状态
        
        Args:
            dt: 时间增量 (秒)
        """
        if self.state != GameState.PLAYING:
            return
            
        self.game_time += dt * 1000
        
        # 更新玩家
        if self.player:
            keys = pygame.key.get_pressed()
            self.player.update(keys, dt)
            
            # 自动射击
            if keys[pygame.K_SPACE] or keys[pygame.K_z]:
                bullets = self.player.shoot()
                self.player_bullets.extend(bullets)
                
        # 生成敌机
        self.enemy_spawn_timer += dt * 1000
        if self.enemy_spawn_timer >= ENEMY_SPAWN_DELAY:
            self.enemy_spawn_timer = 0
            self.spawn_enemy()
            
        # 更新敌机
        for enemy in self.enemies[:]:
            enemy.update(dt)
            if enemy.is_out_of_bounds(SCREEN_HEIGHT):
                enemy.active = False
            elif enemy.can_shoot():
                bullets = enemy.shoot()
                self.enemy_bullets.extend(bullets)
                
        # 更新子弹
        for bullet in self.player_bullets[:]:
            bullet.update(dt)
            if bullet.is_out_of_bounds(SCREEN_HEIGHT):
                bullet.active = False
                
        for bullet in self.enemy_bullets[:]:
            bullet.update(dt)
            if bullet.is_out_of_bounds(SCREEN_HEIGHT):
                bullet.active = False
                
        # 更新爆炸效果
        for explosion in self.explosions[:]:
            explosion.update(dt)
            if not explosion.active:
                self.explosions.remove(explosion)
                
        # 清理非活动对象
        self.enemies = [e for e in self.enemies if e.active]
        self.player_bullets = [b for b in self.player_bullets if b.active]
        self.enemy_bullets = [b for b in self.enemy_bullets if b.active]
        
        # 碰撞检测
        self.check_collisions()
        
        # 更新背景星星
        self._update_stars(dt)
        
    def _update_stars(self, dt: float):
        """更新背景星星"""
        for i, (x, y, size) in enumerate(self.stars):
            y += size * dt * 50
            if y > SCREEN_HEIGHT:
                self.stars[i] = (x, 0, size)
                
    def draw(self):
        """绘制游戏画面"""
        # 清空屏幕
        self.screen.fill(COLOR_BLACK)
        
        # 绘制背景星星
        for x, y, size in self.stars:
            color = (200, 200, 200) if size > 2 else (150, 150, 150)
            pygame.draw.circle(self.screen, color, (int(x), int(y)), size)
            
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.PLAYING:
            self._draw_game()
        elif self.state == GameState.PAUSED:
            self._draw_game()
            self._draw_pause()
        elif self.state == GameState.GAME_OVER:
            self._draw_game()
            self._draw_game_over()
            
        pygame.display.flip()
        
    def _draw_menu(self):
        """绘制主菜单"""
        title = self.font_large.render("雷电射击", True, COLOR_YELLOW)
        subtitle = self.font_medium.render("RAIDEN STYLE SHOOTER", True, COLOR_WHITE)
        start_text = self.font_medium.render("按 SPACE 开始游戏", True, COLOR_GREEN)
        quit_text = self.font_small.render("按 ESC 退出", True, COLOR_WHITE)
        
        self.screen.blit(title, 
                        (SCREEN_WIDTH // 2 - title.get_width() // 2, 
                         SCREEN_HEIGHT // 3))
        self.screen.blit(subtitle,
                        (SCREEN_WIDTH // 2 - subtitle.get_width() // 2,
                         SCREEN_HEIGHT // 3 + 60))
        self.screen.blit(start_text,
                        (SCREEN_WIDTH // 2 - start_text.get_width() // 2,
                         SCREEN_HEIGHT // 2))
        self.screen.blit(quit_text,
                        (SCREEN_WIDTH // 2 - quit_text.get_width() // 2,
                         SCREEN_HEIGHT // 2 + 50))
                         
    def _draw_game(self):
        """绘制游戏画面"""
        # 绘制游戏对象
        if self.player:
            self.player.draw(self.screen)
            
        for enemy in self.enemies:
            enemy.draw(self.screen)
            
        for bullet in self.player_bullets:
            bullet.draw(self.screen)
            
        for bullet in self.enemy_bullets:
            bullet.draw(self.screen)
            
        for explosion in self.explosions:
            explosion.draw(self.screen)
            
        # 绘制 UI
        self._draw_ui()
        
    def _draw_ui(self):
        """绘制用户界面"""
        if not self.player:
            return
            
        # 分数
        score_text = self.font_small.render(f"Score: {self.player.score}", 
                                           True, COLOR_WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # 生命
        lives_text = self.font_small.render(f"Lives: {self.player.lives}", 
                                           True, COLOR_WHITE)
        self.screen.blit(lives_text, (10, 40))
        
        # 血量条
        hp_bar_width = 100
        hp_bar_height = 10
        hp_x = SCREEN_WIDTH - hp_bar_width - 10
        hp_y = 10
        
        pygame.draw.rect(self.screen, COLOR_BLACK,
                        (hp_x, hp_y, hp_bar_width, hp_bar_height))
        hp_ratio = self.player.hp / self.player.max_hp
        hp_width = int(hp_bar_width * hp_ratio)
        hp_color = COLOR_GREEN if hp_ratio > 0.5 else COLOR_RED
        pygame.draw.rect(self.screen, hp_color,
                        (hp_x, hp_y, hp_width, hp_bar_height))
        
        # 武器等级
        power_text = self.font_small.render(f"PWR: {self.player.power_level}", 
                                           True, COLOR_CYAN)
        self.screen.blit(power_text, (hp_x, hp_y + 20))
        
    def _draw_pause(self):
        """绘制暂停画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font_large.render("PAUSED", True, COLOR_YELLOW)
        resume_text = self.font_medium.render("按 P 继续游戏", True, COLOR_WHITE)
        
        self.screen.blit(pause_text,
                        (SCREEN_WIDTH // 2 - pause_text.get_width() // 2,
                         SCREEN_HEIGHT // 3))
        self.screen.blit(resume_text,
                        (SCREEN_WIDTH // 2 - resume_text.get_width() // 2,
                         SCREEN_HEIGHT // 2))
                         
    def _draw_game_over(self):
        """绘制游戏结束画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("GAME OVER", True, COLOR_RED)
        score_text = self.font_medium.render(f"Final Score: {self.player.score}", 
                                            True, COLOR_WHITE)
        restart_text = self.font_medium.render("按 SPACE 重新开始", True, COLOR_GREEN)
        menu_text = self.font_small.render("按 ESC 返回菜单", True, COLOR_WHITE)
        
        self.screen.blit(game_over_text,
                        (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2,
                         SCREEN_HEIGHT // 3))
        self.screen.blit(score_text,
                        (SCREEN_WIDTH // 2 - score_text.get_width() // 2,
                         SCREEN_HEIGHT // 2))
        self.screen.blit(restart_text,
                        (SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                         SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(menu_text,
                        (SCREEN_WIDTH // 2 - menu_text.get_width() // 2,
                         SCREEN_HEIGHT // 2 + 100))
                         
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                        
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                        
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                        
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                        
    def run(self):
        """运行游戏主循环"""
        print("🎮 雷电射击游戏启动...")
        print("控制说明:")
        print("  - 方向键/WASD: 移动飞机")
        print("  - 空格键/Z: 射击")
        print("  - P/ESC: 暂停游戏")
        print("  - ESC (菜单): 退出游戏")
        print("-" * 40)
        
        while self.running:
            # 计算时间增量
            dt = self.clock.tick(FPS) / 1000.0
            
            # 处理事件
            self.handle_events()
            
            # 更新游戏状态
            self.update(dt)
            
            # 绘制画面
            self.draw()
            
        pygame.quit()
        print("游戏已退出")


# ==================== 主程序入口 ====================

def main():
    """主程序入口"""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏运行错误：{e}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
