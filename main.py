import pygame
import sys
import math
import random
from pygame.locals import *
from typing import List, Tuple, Optional

# 初始化Pygame
pygame.init()
pygame.font.init()

# 屏幕配置
WIDTH, HEIGHT = 1280, 720
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("76周年快乐 - 国庆主题")
clock = pygame.time.Clock()
FPS = 60

# 字体缓存
FONT_CACHE = {}

# 增强红色调的颜色系统（加深国旗红色）
RED_DARK = (153, 0, 0)  # 加深国旗深红（更接近国旗标准）
RED_BASE = (204, 0, 0)  # 加深国旗标准红
RED_LIGHT = (230, 0, 0)  # 加深国旗浅红
GOLD_BASE = (255, 205, 0)  # 国旗金黄（保持不变以形成对比）
GOLD_LIGHT = (255, 230, 0)  # 浅金色（保持不变）
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


# 缓动函数
def ease_out_quart(t: float) -> float:
    return 1 - pow(1 - t, 4)


def ease_in_out_sine(t: float) -> float:
    return -(math.cos(math.pi * t) - 1) / 2


# 字体设置
def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    key = (size, bold)
    if key not in FONT_CACHE:
        try:
            FONT_CACHE[key] = pygame.font.SysFont(
                ["SimHei", "Microsoft YaHei", "WenQuanYi Micro Hei", "Heiti TC", "Arial"],
                size,
                bold=bold
            )
        except:
            FONT_CACHE[key] = pygame.font.SysFont(None, size, bold=bold)
    return FONT_CACHE[key]


# 五角星类
class FivePointedStar:
    def __init__(self, x: float, y: float, size: float, layer: int = 1):
        self.x = x
        self.y = y
        self.base_size = size
        self.size = size
        self.angle = 0.0
        self.rotate_speed = random.uniform(0.3, 1.0) * (1 if random.random() > 0.5 else -1)
        self.pulse_factor = random.uniform(0.02, 0.04)
        self.pulse_phase = random.uniform(0, 2 * math.pi)
        self.layer = layer
        self.shimmer = 1.0
        self.shimmer_speed = random.uniform(0.01, 0.02)
        self.points_cache = []

    def get_points(self) -> List[Tuple[float, float]]:
        current_size = self.size * (0.95 + 0.05 * math.sin(self.pulse_phase))

        if not self.points_cache or abs(current_size - self.size) > 0.1 or self.angle % 360 > 1:
            self.points_cache = []
            for i in range(5):
                outer_angle = math.radians(self.angle + i * 72)
                outer_x = self.x + current_size * math.cos(outer_angle)
                outer_y = self.y - current_size * math.sin(outer_angle)
                self.points_cache.append((outer_x, outer_y))

                inner_angle = math.radians(self.angle + 36 + i * 72)
                inner_x = self.x + (current_size // 3) * math.cos(inner_angle)
                inner_y = self.y - (current_size // 3) * math.sin(inner_angle)
                self.points_cache.append((inner_x, inner_y))

        return self.points_cache

    def update(self) -> None:
        self.angle = (self.angle + self.rotate_speed) % 360
        self.pulse_phase += self.pulse_factor
        self.shimmer = 0.9 + 0.1 * math.sin(pygame.time.get_ticks() * self.shimmer_speed * 0.001)

    def draw(self, surface: pygame.Surface) -> None:
        points = self.get_points()
        main_color = (
            min(255, int(GOLD_BASE[0] * self.shimmer)),
            min(255, int(GOLD_BASE[1] * self.shimmer)),
            min(255, int(GOLD_BASE[2] * self.shimmer))
        )
        highlight_color = (
            min(255, int(GOLD_LIGHT[0] * self.shimmer)),
            min(255, int(GOLD_LIGHT[1] * self.shimmer)),
            min(255, int(GOLD_LIGHT[2] * self.shimmer))
        )

        pygame.draw.polygon(surface, main_color, points)
        pygame.draw.polygon(surface, highlight_color, points, 2)
        center_size = max(2, int(self.base_size // 8))
        pygame.draw.circle(surface, GOLD_LIGHT, (int(self.x), int(self.y)), center_size)


# 粒子系统（增强红色粒子比例）
class Particle:
    def __init__(self, particle_type: str = "mixed"):
        self.type = particle_type
        self.reset()

    def reset(self) -> None:
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(-HEIGHT // 2, 0)
        self.size = random.uniform(1, 3)
        self.speed_x = random.uniform(-1.2, 1.2)
        self.speed_y = random.uniform(0.8, 2.5)
        self.life = random.randint(80, 200)
        self.max_life = self.life
        self.trail = []
        self.max_trail_length = random.randint(3, 6)

        if self.type == "gold":
            self.color = (
                random.randint(240, 255),
                random.randint(190, 220),
                random.randint(0, 40)
            )
        elif self.type == "red":
            # 加深红色粒子颜色
            self.color = (
                random.randint(200, 230),
                random.randint(0, 30),
                random.randint(10, 40)
            )
        else:
            self.color = random.choice([
                (random.randint(240, 255), random.randint(190, 220), random.randint(0, 40)),
                (random.randint(200, 230), random.randint(0, 30), random.randint(10, 40))
            ])

    def update(self) -> None:
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += 0.015

        self.trail.append((self.x, self.y))
        if len(self.trail) > self.max_trail_length:
            self.trail.pop(0)

        self.life -= 1
        if self.life <= 0 or self.y > HEIGHT + 10 or self.x < -10 or self.x > WIDTH + 10:
            self.reset()

    def draw(self, surface: pygame.Surface) -> None:
        for i, (x, y) in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)) * (self.life / self.max_life) * 0.7)
            size = self.size * (i / len(self.trail) + 0.2)
            s = pygame.Surface((int(size * 2), int(size * 2)), pygame.SRCALPHA)
            r, g, b = self.color
            pygame.draw.circle(s, (r, g, b, alpha), (int(size), int(size)), int(size))
            surface.blit(s, (int(x), int(y)))

        alpha = int(255 * (self.life / self.max_life))
        s = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)
        r, g, b = self.color
        pygame.draw.circle(s, (r, g, b, alpha), (int(self.size), int(self.size)), int(self.size))
        if self.size > 1.5:
            pygame.draw.circle(s, (255, 255, 255, alpha // 3),
                               (int(self.size * 0.6), int(self.size * 0.6)), int(self.size * 0.25))
        surface.blit(s, (int(self.x), int(self.y)))


# 背景装饰元素
class BackgroundElement:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.uniform(60, 180)
        self.alpha = random.randint(3, 8)
        self.speed = random.uniform(0.05, 0.2)
        self.type = random.choice(["circle", "star"])
        self.surface = self._pre_render()

    def _pre_render(self) -> pygame.Surface:
        s = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)

        if self.type == "circle":
            pygame.draw.circle(s, (255, 255, 255, self.alpha),
                               (int(self.size), int(self.size)), int(self.size))
        elif self.type == "star":
            points = []
            for i in range(5):
                angle = math.radians(90 + i * 72)
                x = self.size + self.size * math.cos(angle)
                y = self.size - self.size * math.sin(angle)
                points.append((x, y))

                angle = math.radians(90 + 36 + i * 72)
                x = self.size + (self.size // 3) * math.cos(angle)
                y = self.size - (self.size // 3) * math.sin(angle)
                points.append((x, y))
            pygame.draw.polygon(s, (255, 255, 255, self.alpha), points)
        return s

    def update(self) -> None:
        self.y += self.speed
        if self.y > HEIGHT + self.size:
            self.y = -self.size
            self.x = random.randint(0, WIDTH)

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.surface, (int(self.x - self.size), int(self.y - self.size)))


# 文字动画效果类
class AnimatedText:
    def __init__(self, text: str, size: int, color: Tuple[int, int, int],
                 x: int, y: int, delay: int = 0, animation_duration: int = 1500):
        self.text = text
        self.size = size
        self.color = color
        self.x = x
        self.y = y
        self.delay = delay
        self.animation_duration = animation_duration
        self.font = get_font(size, bold=True)

        self.start_time: Optional[int] = None
        self.alpha = 0.0
        self.scale = 0.7
        self.target_scale = 1.0
        self.wave_offset = random.uniform(0, 2 * math.pi)

        self.base_surface = self.font.render(self.text, True, self.color)
        self.width, self.height = self.base_surface.get_size()
        self.scaled_surface_cache = None

    def update(self, current_time: int) -> None:
        if current_time < self.delay:
            return

        if self.start_time is None:
            self.start_time = current_time

        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.animation_duration)
        eased_progress = ease_out_quart(progress)

        self.alpha = eased_progress
        self.scale = self.target_scale * (0.7 + 0.3 * eased_progress)

        if progress >= 1.0:
            new_scale = self.target_scale * (1.0 + 0.008 * math.sin(pygame.time.get_ticks() * 0.001 + self.wave_offset))
            if abs(new_scale - self.scale) > 0.005:
                self.scale = new_scale
                self.scaled_surface_cache = None
        else:
            self.scaled_surface_cache = None

    def draw(self, surface: pygame.Surface) -> None:
        if self.alpha <= 0:
            return

        current_width = int(self.width * self.scale)
        current_height = int(self.height * self.scale)

        if not self.scaled_surface_cache or self.scaled_surface_cache.get_size() != (current_width, current_height):
            self.scaled_surface_cache = pygame.transform.smoothscale(self.base_surface, (current_width, current_height))
            self.scaled_surface_cache.set_alpha(int(self.alpha * 255))

        x = self.x - current_width // 2
        y = self.y - current_height // 2
        surface.blit(self.scaled_surface_cache, (x, y))


# 主应用类
class NationalDayDisplay:
    def __init__(self):
        self.stars = self.create_stars()
        # 增加红色粒子比例，强化红色主题
        self.particles = [Particle("gold") for _ in range(40)] + [Particle("red") for _ in range(100)]
        self.background_elements = [BackgroundElement() for _ in range(6)]

        current_time = pygame.time.get_ticks()
        self.title = AnimatedText(
            "76周年快乐", 90, GOLD_BASE,
            WIDTH // 2, HEIGHT // 2 - 80,
            current_time + 300,
            2000
        )
        self.subtitle = AnimatedText(
            "庆祝中华人民共和国成立76周年", 38, WHITE,
            WIDTH // 2, HEIGHT // 2 + 40,
            current_time + 1200,
            1800
        )
        self.date_text = AnimatedText(
            "2025年10月1日", 26, WHITE,
            WIDTH // 2, HEIGHT // 2 + 100,
            current_time + 1800,
            1500
        )

        self.mouse_stars: List[FivePointedStar] = []
        self.running = True
        self.bg_offset = 0
        self.bg_gradient_surface = self._pre_render_gradient()

    def _pre_render_gradient(self) -> pygame.Surface:
        """预渲染更深的红色渐变背景"""
        surface = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            # 强化红色浓度，减少绿色和蓝色分量
            r = int(RED_LIGHT[0] - (RED_LIGHT[0] - RED_DARK[0]) * ratio * 0.6)
            g = int(RED_LIGHT[1] * 0.9 - (RED_LIGHT[1] - RED_DARK[1]) * ratio * 0.5)
            b = int(RED_LIGHT[2] * 0.9 - (RED_LIGHT[2] - RED_DARK[2]) * ratio * 0.5)
            pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))
        return surface

    def create_stars(self) -> List[FivePointedStar]:
        stars = []
        for _ in range(10):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            size = random.randint(8, 14)
            stars.append(FivePointedStar(x, y, size, layer=1))

        for _ in range(5):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            size = random.randint(15, 24)
            stars.append(FivePointedStar(x, y, size, layer=2))

        for _ in range(3):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            size = random.randint(25, 35)
            stars.append(FivePointedStar(x, y, size, layer=3))

        return stars

    def draw_background(self) -> None:
        # 绘制加深的红色渐变背景
        SCREEN.blit(self.bg_gradient_surface, (0, 0))

        # 柔和的波浪效果，使用更暗的白色以适应深红背景
        self.bg_offset = (self.bg_offset + 0.2) % HEIGHT
        wave_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        for y in range(HEIGHT):
            wave = 5 * math.sin((y + self.bg_offset) * 0.08)
            wave_factor = 0.02 * abs(wave)
            # 波浪颜色调整为淡金色，与红色背景更协调
            alpha = int(200 * wave_factor)  # 降低透明度，避免冲淡红色
            pygame.draw.line(wave_surface, (255, 230, 153, alpha), (0, y), (WIDTH, y))

        SCREEN.blit(wave_surface, (0, 0))

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.running = False
                if event.key == K_SPACE:
                    new_particles = [Particle() for _ in range(15)]
                    self.particles.extend(new_particles)

            if event.type == MOUSEMOTION:
                x, y = event.pos
                if random.random() < 0.3:
                    self.mouse_stars.append(
                        FivePointedStar(x, y, random.randint(5, 10))
                    )

            if event.type == MOUSEBUTTONDOWN:
                x, y = event.pos
                self.create_explosion(x, y)

    def create_explosion(self, x: int, y: int) -> None:
        # 爆炸效果增加红色粒子比例
        for _ in range(10):
            p = Particle("gold")
            p.x = x
            p.y = y
            p.size = random.uniform(1, 2.5)
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.8, 3)
            p.speed_x = math.cos(angle) * speed
            p.speed_y = -math.sin(angle) * speed
            p.life = random.randint(50, 90)
            p.max_life = p.life
            self.particles.append(p)

        for _ in range(15):  # 红色粒子更多
            p = Particle("red")
            p.x = x
            p.y = y
            p.size = random.uniform(1, 2.5)
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.8, 3)
            p.speed_x = math.cos(angle) * speed
            p.speed_y = -math.sin(angle) * speed
            p.life = random.randint(50, 90)
            p.max_life = p.life
            self.particles.append(p)

    def update(self) -> None:
        current_time = pygame.time.get_ticks()

        for star in self.stars:
            star.update()

        for star in self.mouse_stars[:]:
            star.update()
            star.size *= 0.93
            if star.size < 0.8:
                self.mouse_stars.remove(star)

        for particle in self.particles:
            particle.update()

        if len(self.particles) > 250:
            self.particles = self.particles[-200:]

        for elem in self.background_elements:
            elem.update()

        self.title.update(current_time)
        self.subtitle.update(current_time)
        self.date_text.update(current_time)

    def draw(self) -> None:
        self.draw_background()

        for elem in self.background_elements:
            elem.draw(SCREEN)

        for star in sorted(self.stars, key=lambda s: s.layer):
            star.draw(SCREEN)

        for particle in self.particles:
            particle.draw(SCREEN)

        for star in self.mouse_stars:
            star.draw(SCREEN)

        self.draw_text_shadow()

        self.title.draw(SCREEN)
        self.subtitle.draw(SCREEN)
        self.date_text.draw(SCREEN)

        pygame.display.flip()

    def draw_text_shadow(self) -> None:
        shadow_offset = 2
        shadow_alpha = 80

        shadow_font = get_font(int(90 * self.title.scale), bold=True)
        shadow = shadow_font.render("76周年快乐", True, (0, 0, 0))
        shadow.set_alpha(int(shadow_alpha * self.title.alpha))
        shadow_rect = shadow.get_rect(center=(WIDTH // 2 + shadow_offset, HEIGHT // 2 - 80 + shadow_offset))
        SCREEN.blit(shadow, shadow_rect)

        sub_shadow_font = get_font(int(38 * self.subtitle.scale))
        sub_shadow = sub_shadow_font.render("庆祝中华人民共和国成立76周年", True, (0, 0, 0))
        sub_shadow.set_alpha(int(shadow_alpha * 0.5 * self.subtitle.alpha))
        sub_rect = sub_shadow.get_rect(center=(WIDTH // 2 + shadow_offset, HEIGHT // 2 + 40 + shadow_offset))
        SCREEN.blit(sub_shadow, sub_rect)

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            clock.tick(FPS)
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    app = NationalDayDisplay()
    app.run()
