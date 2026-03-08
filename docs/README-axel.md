# 🎮 雷电射击游戏 (Raiden Style Shooter)

一款经典的纵向卷轴射击游戏，使用 Python 和 Pygame 开发。

![游戏类型](https://img.shields.io/badge/游戏类型 - 射击-blue)
![技术栈](https://img.shields.io/badge/技术栈-Python%20%2B%20Pygame-green)
![版本](https://img.shields.io/badge/版本-1.0.0-yellow)

## 📖 目录

- [游戏特色](#游戏特色)
- [系统要求](#系统要求)
- [安装说明](#安装说明)
- [运行方法](#运行方法)
- [游戏控制](#游戏控制)
- [游戏机制](#游戏机制)
- [代码架构](#代码架构)
- [扩展开发](#扩展开发)
- [常见问题](#常见问题)

---

## ✨ 游戏特色

- 🎯 **经典雷电玩法** - 纵向卷轴射击，躲避敌机子弹
- ✈️ **多种敌机类型** - 小型、中型、大型 (Boss) 敌机
- 🔫 **武器升级系统** - 击毁敌机可提升武器等级 (最多 3 级)
- 💥 **炫酷爆炸效果** - 敌机击毁时的动画效果
- 🌟 **动态背景** - 滚动星空背景
- ❤️ **生命系统** - 3 条生命，受伤后短暂无敌
- 📊 **分数系统** - 不同敌机不同分值

---

## 💻 系统要求

- **操作系统**: Windows / macOS / Linux
- **Python**: 3.7+
- **Pygame**: 2.0+
- **屏幕分辨率**: 最低 480x640

---

## 📦 安装说明

### 1. 安装 Python

确保已安装 Python 3.7 或更高版本：

```bash
python3 --version
```

如未安装，请前往 [python.org](https://www.python.org/downloads/) 下载。

### 2. 安装 Pygame

使用 pip 安装 Pygame：

```bash
pip install pygame
```

或使用 pip3：

```bash
pip3 install pygame
```

### 3. 验证安装

```bash
python3 -c "import pygame; print(pygame.version.ver)"
```

---

## 🚀 运行方法

### 方法一：直接运行

```bash
cd /media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-code
python3 game.py
```

### 方法二：添加执行权限后运行

```bash
chmod +x game.py
./game.py
```

### 方法三：使用 Python -m 运行

```bash
python3 -m game
```

---

## 🎮 游戏控制

| 按键 | 功能 |
|------|------|
| **↑ / W** | 向上移动 |
| **↓ / S** | 向下移动 |
| **← / A** | 向左移动 |
| **→ / D** | 向右移动 |
| **空格 / Z** | 发射子弹 |
| **P** | 暂停/继续游戏 |
| **ESC** | 暂停游戏 / 返回菜单 |

### 游戏流程

1. **主菜单**: 按 `SPACE` 开始游戏，按 `ESC` 退出
2. **游戏中**: 控制飞机躲避敌机并射击
3. **暂停**: 按 `P` 或 `ESC` 暂停，再次按继续
4. **游戏结束**: 按 `SPACE` 重新开始，按 `ESC` 返回菜单

---

## ⚙️ 游戏机制

### 玩家飞机

- **生命值**: 3 点 HP，归零后损失 1 条生命
- **生命数**: 初始 3 条生命
- **无敌时间**: 受伤后 2 秒无敌
- **武器等级**: 初始 1 级，最高 3 级

### 武器升级

| 等级 | 子弹数量 | 效果 |
|------|----------|------|
| **Lv.1** | 1 发 | 普通单发子弹 |
| **Lv.2** | 2 发 | 双发平行子弹 |
| **Lv.3** | 3 发 | 三发散射子弹 |

### 敌机类型

| 类型 | 颜色 | 生命值 | 速度 | 分数 | 特性 |
|------|------|--------|------|------|------|
| **小型** | 红色 | 1 | 快 | 100 | 直线移动 |
| **中型** | 紫色 | 5 | 中 | 300 | 正弦波移动 |
| **大型** | 橙色 | 20 | 慢 | 1000 | 散射子弹 + 血条 |

### 难度系统

游戏时间越长，难度越高：
- 大型敌机出现概率增加
- 敌机生成速度加快 (可通过修改 `ENEMY_SPAWN_DELAY` 调整)

---

## 🏗️ 代码架构

### 目录结构

```
ann-code/
├── game.py          # 游戏主文件
├── README.md        # 说明文档
├── assets/          # 资源文件 (可扩展)
│   ├── images/      # 图片资源
│   └── sounds/      # 音效资源
└── tests/           # 测试文件 (可扩展)
```

### 核心类

```
GameObject (基类)
├── Player           # 玩家飞机
├── Enemy            # 敌机
├── Bullet           # 子弹
└── Explosion        # 爆炸效果

Game                 # 游戏主类
```

### 主要模块

1. **配置常量** - 屏幕、颜色、游戏参数
2. **数据类** - `Vector2D`, `GameObject`
3. **玩家类** - `Player` (移动、射击、受伤)
4. **敌机类** - `Enemy` (类型、移动模式、AI)
5. **子弹类** - `Bullet` (玩家/敌机子弹)
6. **爆炸类** - `Explosion` (动画效果)
7. **游戏类** - `Game` (主循环、状态管理)

---

## 🔧 扩展开发

### 添加新敌机类型

1. 在 `EnemyType` 枚举中添加新类型
2. 在 `ENEMY_CONFIGS` 中添加配置
3. 在 `Enemy.draw()` 中添加绘制逻辑

```python
# 示例：添加精英敌机
EnemyType.ELITE = 4
ENEMY_CONFIGS[EnemyType.ELITE] = EnemyConfig(
    EnemyType.ELITE, 60, 60, 10, 2.5, 500, COLOR_GREEN, 0.03
)
```

### 添加道具系统

1. 创建 `PowerUp` 类
2. 在敌机被击毁时随机掉落
3. 玩家拾取后获得效果

```python
class PowerUp(GameObject):
    def __init__(self, x, y, power_type):
        # power_type: 'health', 'power', 'bomb'
        ...
```

### 添加 Boss 战

1. 创建 `Boss` 类 (继承 `Enemy`)
2. 设计 Boss 攻击模式
3. 在特定分数触发 Boss 战

### 添加音效

```python
# 在 Game.__init__() 中加载音效
self.shoot_sound = pygame.mixer.Sound('assets/sounds/shoot.wav')
self.explosion_sound = pygame.mixer.Sound('assets/sounds/explosion.wav')

# 在射击/爆炸时播放
self.shoot_sound.play()
```

### 修改游戏参数

在文件顶部的配置常量区域修改：

```python
# 调整玩家速度
PLAYER_SPEED = 7  # 默认 5

# 调整射击频率
PLAYER_SHOOT_DELAY = 100  # 默认 150 (毫秒)

# 调整敌机生成速度
ENEMY_SPAWN_DELAY = 1000  # 默认 1500 (毫秒)
```

---

## ❓ 常见问题

### Q: 游戏运行卡顿怎么办？

**A:** 尝试以下方法：
1. 降低 FPS (修改 `FPS = 30`)
2. 减少背景星星数量
3. 关闭其他占用资源的程序

### Q: 如何修改屏幕分辨率？

**A:** 修改配置常量：
```python
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 800
```

### Q: 游戏画面太小怎么办？

**A:** 可以全屏运行：
```python
self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
```

### Q: 如何保存最高分？

**A:** 添加文件读写功能：
```python
import json

# 保存分数
with open('highscore.json', 'w') as f:
    json.dump({'highscore': self.player.score}, f)

# 读取分数
with open('highscore.json', 'r') as f:
    highscore = json.load(f)['highscore']
```

### Q: Pygame 安装失败怎么办？

**A:** 尝试以下方法：
```bash
# 升级 pip
pip install --upgrade pip

# 使用国内镜像
pip install pygame -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用 conda
conda install pygame
```

---

## 📝 开发日志

### v1.0.0 (2026-03-08)
- ✅ 实现玩家飞机控制
- ✅ 实现子弹发射系统
- ✅ 实现敌机生成和移动
- ✅ 实现碰撞检测系统
- ✅ 实现分数系统
- ✅ 实现生命系统
- ✅ 添加武器升级机制
- ✅ 添加爆炸动画效果
- ✅ 添加动态背景星星

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 代码规范
- 遵循 PEP 8 规范
- 函数添加 docstring
- 关键逻辑添加注释

### 提交格式
```
[功能] 添加 xxx 功能
[修复] 修复 xxx bug
[优化] 优化 xxx 性能
```

---

## 📄 许可证

MIT License

---

## 👨‍💻 作者

**Ann** - AI 编程大师

---

## 🎯 致谢

感谢 Pygame 社区提供的优秀框架！

---

**祝你游戏愉快！** 🎮✨
