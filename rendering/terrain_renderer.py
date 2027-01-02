"""
botyaraRTS - rendering/terrain_renderer.py
Рендер тайлов ландшафта: земля, стены, вода, ресурсы, рампы.
Каждый тайл — мини-пиксельарт из геометрии.
"""
import pygame
import math
import random
from settings import *
from rendering.colors import SciFiPalette, lerp_color, brighten, darken, shimmer_color
from core.tilemap import (TILE_GROUND, TILE_WALL, TILE_WATER,
                           TILE_RAMP, TILE_TITAN_ORE, TILE_PLASMA_GEYSER)


class TerrainRenderer:
    """Рендер ландшафта с кэшированием."""

    def __init__(self, tilemap):
        self.tilemap = tilemap

        # Кэш тайлов — рисуем каждый тайл один раз в Surface
        self.tile_cache = {}  # (tx, ty) -> Surface
        self.cache_zoom = 1.0

        # Сид для псевдослучайных деталей каждого тайла
        self.detail_rng = random.Random(tilemap.seed)
        self.tile_details = {}  # (tx, ty) -> {список деталей}
        self._details_generated = False

        # Анимация (вода, ресурсы)
        self.anim_time = 0

    def pregen(self):
        """Синхронная предгенерация деталей (для тестов)."""
        for _ in self.pregen_iter():
            pass
        self._details_generated = True

    def pregen_iter(self):
        """Чанковая предгенерация деталей: yield (progress, None)."""
        band = 24
        y = 0
        while y < self.tilemap.height:
            y_end = min(y + band, self.tilemap.height)
            for ty in range(y, y_end):
                for tx in range(self.tilemap.width):
                    self.tile_details[(tx, ty)] = self._make_tile_details(tx, ty)
            y = y_end
            yield y / self.tilemap.height, None
        self._details_generated = True

    def _get_details(self, tx, ty):
        """Детали тайла; при отсутствии — ленивая генерация одного тайла."""
        details = self.tile_details.get((tx, ty))
        if details is None:
            details = self._make_tile_details(tx, ty)
            self.tile_details[(tx, ty)] = details
        return details

    def _make_tile_details(self, tx, ty):
        """Детали одного тайла (камешки, трещины, травинки, кристаллы)."""
        rng = self.detail_rng
        tile = self.tilemap.get_tile(tx, ty)

        details = []

        if tile == TILE_GROUND:
            # Травинки / мелкие камешки
            num = rng.randint(0, 4)
            for _ in range(num):
                details.append({
                    'type': rng.choice(['pebble', 'grass', 'crack']),
                    'x': rng.randint(2, TILE_SIZE - 3),
                    'y': rng.randint(2, TILE_SIZE - 3),
                    'size': rng.randint(1, 3),
                    'shade': rng.randint(-15, 15),
                })

        elif tile == TILE_WALL:
            # Трещины, кристаллы в стенах
            num = rng.randint(1, 3)
            for _ in range(num):
                details.append({
                    'type': rng.choice(['crack', 'crystal', 'ridge']),
                    'x': rng.randint(3, TILE_SIZE - 4),
                    'y': rng.randint(3, TILE_SIZE - 4),
                    'size': rng.randint(2, 5),
                    'shade': rng.randint(-10, 10),
                    'angle': rng.randint(0, 360),
                })

        elif tile == TILE_TITAN_ORE:
            # Кристаллы титана
            num = rng.randint(2, 5)
            for _ in range(num):
                details.append({
                    'type': 'crystal',
                    'x': rng.randint(4, TILE_SIZE - 5),
                    'y': rng.randint(4, TILE_SIZE - 5),
                    'size': rng.randint(3, 7),
                    'angle': rng.randint(0, 360),
                    'height': rng.randint(4, 10),
                })

        elif tile == TILE_PLASMA_GEYSER:
            # Точки плазмы
            num = rng.randint(2, 4)
            for _ in range(num):
                details.append({
                    'type': 'vent',
                    'x': rng.randint(6, TILE_SIZE - 7),
                    'y': rng.randint(6, TILE_SIZE - 7),
                    'size': rng.randint(2, 5),
                })

        return details

    def update(self, dt):
        """Обновление анимации."""
        self.anim_time += dt

    def render(self, surface, camera):
        """Отрисовка видимых тайлов с кэшированием статического ландшафта."""
        start_x, start_y, end_x, end_y = camera.get_visible_tiles()
        zoom = camera.zoom

        # Сбрасываем кэш при смене зума
        if abs(self.cache_zoom - zoom) > 0.001:
            self.tile_cache.clear()
            self.cache_zoom = zoom

        for ty in range(start_y, end_y):
            for tx in range(start_x, end_x):
                wx = tx * TILE_SIZE
                wy = ty * TILE_SIZE
                sx, sy = camera.world_to_screen(wx, wy)
                # ceil, а не int: при дробном зуме шаг между int(sx)
                # соседних тайлов бывает на пиксель больше int(size),
                # и между тайлами просвечивал чёрный фон — «сетка»,
                # появлявшаяся/исчезавшая при зуме. Тайл на 1px больше
                # просто перекрывается соседним при отрисовке.
                size = int(math.ceil(TILE_SIZE * zoom))

                if size < 1:
                    continue

                tile = self.tilemap.get_tile(tx, ty)

                # Статические тайлы кэшируются
                if tile in (TILE_GROUND, TILE_WALL, TILE_RAMP):
                    cache_key = (tx, ty, size)
                    tile_surf = self.tile_cache.get(cache_key)
                    if tile_surf is None:
                        tile_surf = pygame.Surface((size, size))
                        height = self.tilemap.get_height(tx, ty)
                        if tile == TILE_GROUND:
                            self._render_ground(tile_surf, tx, ty, 0, 0, size, height, zoom)
                        elif tile == TILE_WALL:
                            self._render_wall(tile_surf, tx, ty, 0, 0, size, height, zoom)
                        elif tile == TILE_RAMP:
                            self._render_ramp(tile_surf, tx, ty, 0, 0, size, height, zoom)
                        self.tile_cache[cache_key] = tile_surf
                    surface.blit(tile_surf, (int(sx), int(sy)))
                else:
                    self._render_tile(surface, tx, ty, int(sx), int(sy), size, zoom)

    def _render_tile(self, surface, tx, ty, sx, sy, size, zoom):
        """Отрисовка динамических тайлов (анимированная вода, ресурсы)."""
        tile = self.tilemap.get_tile(tx, ty)
        if tile == TILE_WATER:
            self._render_water(surface, tx, ty, sx, sy, size, zoom)
        elif tile == TILE_TITAN_ORE:
            self._render_titan_ore(surface, tx, ty, sx, sy, size, zoom)
        elif tile == TILE_PLASMA_GEYSER:
            self._render_plasma_geyser(surface, tx, ty, sx, sy, size, zoom)

    def _render_ground(self, surface, tx, ty, sx, sy, size, height, zoom):
        """Земля с деталями."""
        # Базовый цвет по высоте
        if height == 0:
            base = SciFiPalette.GROUND_DARK
        elif height == 1:
            base = SciFiPalette.GROUND_MID
        else:
            base = SciFiPalette.GROUND_LIGHT

        # Плавные крупноразмерные органические пятна на несколько тайлов сразу (едва заметный оттенок)
        noise_val = math.sin(tx * 0.12) * math.cos(ty * 0.14) + math.sin((tx + ty) * 0.07)
        if noise_val > 0.65:
            base = darken(base, 2)
        elif noise_val < -0.65:
            base = brighten(base, 2)

        # Рисуем основу
        pygame.draw.rect(surface, base, (sx, sy, size, size))

        # Рельефное освещение: свет с северо-запада
        strip = max(2, size // 5)
        if size >= 8:
            w_h = self.tilemap.get_height(tx - 1, ty)
            n_h = self.tilemap.get_height(tx, ty - 1)
            e_h = self.tilemap.get_height(tx + 1, ty)
            s_h = self.tilemap.get_height(tx, ty + 1)
            if w_h > height:
                pygame.draw.rect(surface, darken(base, 16), (sx, sy, strip, size))
            if n_h > height:
                pygame.draw.rect(surface, darken(base, 12), (sx, sy, size, strip))
            if e_h < height:
                pygame.draw.rect(surface, brighten(base, 8),
                                 (sx + size - strip, sy, strip, size))
            if s_h < height:
                pygame.draw.rect(surface, brighten(base, 6),
                                 (sx, sy + size - strip, size, strip))

        # Граница высоты — тёмная линия для объёма
        if height > 0:
            # Проверяем соседей — если сосед ниже, рисуем край обрыва
            for dx, dy, edge in [(0, 1, 'bottom'), (1, 0, 'right'),
                                   (0, -1, 'top'), (-1, 0, 'left')]:
                ntx, nty = tx + dx, ty + dy
                if 0 <= ntx < self.tilemap.width and 0 <= nty < self.tilemap.height:
                    nh = self.tilemap.get_height(ntx, nty)
                    if nh < height and not self.tilemap.is_ramp(ntx, nty):
                        edge_color = darken(base, 35)
                        if edge == 'bottom':
                            pygame.draw.line(surface, edge_color,
                                             (sx, sy + size - 1), (sx + size, sy + size - 1), 2)
                        elif edge == 'top':
                            pygame.draw.line(surface, edge_color,
                                             (sx, sy), (sx + size, sy), 2)
                        elif edge == 'right':
                            pygame.draw.line(surface, edge_color,
                                             (sx + size - 1, sy), (sx + size - 1, sy + size), 2)
                        elif edge == 'left':
                            pygame.draw.line(surface, edge_color,
                                             (sx, sy), (sx, sy + size), 2)

        # Детали
        if size >= 12:
            details = self._get_details(tx, ty)
            scale = size / TILE_SIZE
            for d in details:
                dx = int(d['x'] * scale) + sx
                dy = int(d['y'] * scale) + sy
                ds = max(1, int(d['size'] * scale))

                if d['type'] == 'pebble':
                    c = brighten(base, d['shade'])
                    pygame.draw.circle(surface, c, (dx, dy), ds)
                elif d['type'] == 'grass':
                    c = brighten(base, d['shade'] + 15)
                    pygame.draw.line(surface, c, (dx, dy), (dx, dy - ds * 2), 1)
                elif d['type'] == 'crack':
                    c = darken(base, 20)
                    pygame.draw.line(surface, c, (dx, dy), (dx + ds, dy + ds), 1)

    def _render_wall(self, surface, tx, ty, sx, sy, size, height, zoom):
        """Стена/скала с 3D-эффектом."""
        # Основа
        base = SciFiPalette.ROCK_MID
        pygame.draw.rect(surface, base, (sx, sy, size, size))

        # Верхняя грань (светлая)
        top_h = max(2, size // 5)
        top_color = SciFiPalette.ROCK_LIGHT
        pygame.draw.rect(surface, top_color, (sx, sy, size, top_h))

        # Боковая грань (тёмная) — правая и нижняя
        side_w = max(2, size // 6)
        side_color = SciFiPalette.ROCK_DARK
        pygame.draw.rect(surface, side_color,
                         (sx + size - side_w, sy + top_h, side_w, size - top_h))
        pygame.draw.rect(surface, side_color,
                         (sx, sy + size - side_w, size - side_w, side_w))

        # Детали
        if size >= 12:
            details = self._get_details(tx, ty)
            scale = size / TILE_SIZE
            for d in details:
                dx = int(d['x'] * scale) + sx
                dy = int(d['y'] * scale) + sy
                ds = max(1, int(d['size'] * scale))

                if d['type'] == 'crack':
                    c = darken(base, 25)
                    angle = d.get('angle', 0)
                    ex = dx + int(math.cos(math.radians(angle)) * ds * 2)
                    ey = dy + int(math.sin(math.radians(angle)) * ds * 2)
                    pygame.draw.line(surface, c, (dx, dy), (ex, ey), 1)
                elif d['type'] == 'crystal':
                    c = brighten(base, 30)
                    pygame.draw.polygon(surface, c, [
                        (dx, dy - ds), (dx - ds // 2, dy + ds // 2),
                        (dx + ds // 2, dy + ds // 2)
                    ])
                elif d['type'] == 'ridge':
                    c = brighten(base, 15)
                    pygame.draw.line(surface, c, (dx, dy), (dx + ds, dy), 2)

        # Обводка
        pygame.draw.rect(surface, darken(base, 30), (sx, sy, size, size), 1)

    def _render_water(self, surface, tx, ty, sx, sy, size, zoom):
        """Вода с анимацией волн."""
        # Базовый цвет
        t = self.anim_time
        wave = math.sin(t * 1.5 + tx * 0.5 + ty * 0.3) * 0.5 + 0.5

        base = lerp_color(SciFiPalette.WATER_DEEP, SciFiPalette.WATER_SHALLOW, wave * 0.3)
        pygame.draw.rect(surface, base, (sx, sy, size, size))

        # Волны (горизонтальные линии)
        if size >= 8:
            wave_color = lerp_color(SciFiPalette.WATER_SHALLOW, SciFiPalette.WATER_SURFACE,
                                    wave)
            num_waves = max(1, size // 8)
            for i in range(num_waves):
                wy = sy + int((i + 0.5) * size / num_waves)
                offset = int(math.sin(t * 2 + i + tx * 0.8) * size * 0.1)
                pygame.draw.line(surface, wave_color,
                                 (sx + offset, wy), (sx + size + offset, wy), 1)

        # Блик
        if size >= 12:
            bx = sx + int((math.sin(t * 0.7 + tx) + 1) * size * 0.3)
            by = sy + int((math.cos(t * 0.5 + ty) + 1) * size * 0.2)
            bsize = max(2, size // 8)
            highlight = brighten(SciFiPalette.WATER_SURFACE, 40)
            pygame.draw.circle(surface, highlight, (bx, by), bsize)

        # Пена у берега: светлая кромка со стороны земли
        if size >= 6:
            foam = brighten(SciFiPalette.WATER_SURFACE, 55)
            foam_pulse = (math.sin(t * 2.2 + tx * 0.9 + ty * 0.7) + 1) / 2
            foam_col = lerp_color(SciFiPalette.WATER_SURFACE, foam, 0.4 + foam_pulse * 0.5)
            edge = max(1, size // 8)
            up_g = self.tilemap.get_tile(tx, ty - 1) not in (TILE_WATER, TILE_WALL)
            down_g = self.tilemap.get_tile(tx, ty + 1) not in (TILE_WATER, TILE_WALL)
            left_g = self.tilemap.get_tile(tx - 1, ty) not in (TILE_WATER, TILE_WALL)
            right_g = self.tilemap.get_tile(tx + 1, ty) not in (TILE_WATER, TILE_WALL)
            if up_g:
                pygame.draw.rect(surface, foam_col, (sx, sy, size, edge))
            if down_g:
                pygame.draw.rect(surface, foam_col, (sx, sy + size - edge, size, edge))
            if left_g:
                pygame.draw.rect(surface, foam_col, (sx, sy, edge, size))
            if right_g:
                pygame.draw.rect(surface, foam_col, (sx + size - edge, sy, edge, size))

    def _render_ramp(self, surface, tx, ty, sx, sy, size, height, zoom):
        """Рампа (переход между высотами) со стрелкой направления."""
        # Градиент от тёмного к светлому
        base_low = SciFiPalette.GROUND_DARK
        base_high = SciFiPalette.GROUND_LIGHT
        base_mid = lerp_color(base_low, base_high, 0.5)

        pygame.draw.rect(surface, base_mid, (sx, sy, size, size))

        # Определяем направление рампы
        direction = None
        for dx, dy, dir_name in [(0, -1, 'up'), (0, 1, 'down'),
                                    (-1, 0, 'left'), (1, 0, 'right')]:
            ntx, nty = tx + dx, ty + dy
            if 0 <= ntx < self.tilemap.width and 0 <= nty < self.tilemap.height:
                nh = self.tilemap.get_height(ntx, nty)
                if nh > height:
                    direction = dir_name
                    break

        # Градиентные полосы по направлению
        if size >= 8:
            num_stripes = max(2, size // 6)
            for i in range(num_stripes):
                t = i / num_stripes
                c = lerp_color(base_low, base_high, t)

                if direction == 'up':
                    y_pos = sy + size - int(t * size)
                    pygame.draw.line(surface, c, (sx, y_pos), (sx + size, y_pos), 2)
                elif direction == 'down':
                    y_pos = sy + int(t * size)
                    pygame.draw.line(surface, c, (sx, y_pos), (sx + size, y_pos), 2)
                elif direction == 'left':
                    x_pos = sx + size - int(t * size)
                    pygame.draw.line(surface, c, (x_pos, sy), (x_pos, sy + size), 2)
                elif direction == 'right':
                    x_pos = sx + int(t * size)
                    pygame.draw.line(surface, c, (x_pos, sy), (x_pos, sy + size), 2)

        # Стрелка направления
        if size >= 16:
            cx, cy = sx + size // 2, sy + size // 2
            arrow_size = size // 4
            arrow_color = brighten(base_mid, 50)

            if direction == 'up':
                pts = [(cx, cy - arrow_size), (cx - arrow_size, cy + arrow_size // 2),
                       (cx + arrow_size, cy + arrow_size // 2)]
            elif direction == 'down':
                pts = [(cx, cy + arrow_size), (cx - arrow_size, cy - arrow_size // 2),
                       (cx + arrow_size, cy - arrow_size // 2)]
            elif direction == 'left':
                pts = [(cx - arrow_size, cy), (cx + arrow_size // 2, cy - arrow_size),
                       (cx + arrow_size // 2, cy + arrow_size)]
            elif direction == 'right':
                pts = [(cx + arrow_size, cy), (cx - arrow_size // 2, cy - arrow_size),
                       (cx - arrow_size // 2, cy + arrow_size)]
            else:
                pts = None

            if pts:
                pygame.draw.polygon(surface, arrow_color, pts)

        # Обводка
        ramp_border = brighten(base_mid, 20)
        pygame.draw.rect(surface, ramp_border, (sx, sy, size, size), 1)

    def _render_titan_ore(self, surface, tx, ty, sx, sy, size, zoom):
        """Титановая руда — светящиеся кристаллы."""
        # Земля под рудой
        base = SciFiPalette.GROUND_MID
        pygame.draw.rect(surface, base, (sx, sy, size, size))

        # Свечение
        t = self.anim_time
        glow_color = shimmer_color(SciFiPalette.TITAN_ORE, t + tx * 0.5, speed=2, intensity=25)

        # Легкое свечение на фоне
        if size >= 8:
            glow_surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*glow_color, 20), (0, 0, size, size))
            surface.blit(glow_surf, (sx, sy))

        # Кристаллы
        details = self._get_details(tx, ty)
        scale = size / TILE_SIZE
        for d in details:
            if d['type'] != 'crystal':
                continue
            dx = int(d['x'] * scale) + sx
            dy = int(d['y'] * scale) + sy
            ds = max(2, int(d['size'] * scale))
            dh = max(3, int(d.get('height', 6) * scale))

            # Кристалл — вытянутый ромб с тёмной гранью
            crystal_color = shimmer_color(SciFiPalette.TITAN_ORE, t + d['x'] * 0.1)
            pts = [
                (dx, dy - dh),           # верх
                (dx - ds // 2, dy),      # лево
                (dx, dy + ds // 3),      # низ
                (dx + ds // 2, dy),      # право
            ]
            pygame.draw.polygon(surface, crystal_color, pts)
            # Тёмная левая грань — объём
            pygame.draw.polygon(surface, darken(crystal_color, 45), [pts[0], pts[1], pts[2]])
            # Блик
            bright = brighten(crystal_color, 60)
            pygame.draw.line(surface, bright, pts[0],
                             ((pts[0][0] + pts[3][0]) // 2, (pts[0][1] + pts[3][1]) // 2), 1)
            # Искра-звёздочка (мерцает у отдельных кристаллов)
            if (d['x'] + d['y']) % 3 == 0 and size >= 12:
                tw = (math.sin(t * 4 + d['x'] * 1.7) + 1) / 2
                if tw > 0.75:
                    sr_ = max(1, int(2 * scale))
                    pygame.draw.circle(surface, (255, 255, 230),
                                       (pts[0][0], pts[0][1]), sr_)

        # Рамка ресурса
        if size >= 12:
            pygame.draw.rect(surface, darken(SciFiPalette.TITAN_ORE, 30),
                             (sx, sy, size, size), 1)

    def _render_plasma_geyser(self, surface, tx, ty, sx, sy, size, zoom):
        """Плазменный гейзер — пульсирующая энергия."""
        # Земля
        base = darken(SciFiPalette.GROUND_MID, 10)
        pygame.draw.rect(surface, base, (sx, sy, size, size))

        t = self.anim_time
        cx, cy = sx + size // 2, sy + size // 2

        # Центральная воронка
        vent_r = max(3, size // 4)
        vent_color = lerp_color(SciFiPalette.PLASMA_SOURCE, SciFiPalette.PLASMA_GLOW,
                                (math.sin(t * 3) + 1) / 2)

        # Внешнее свечение (пульсирующее)
        pulse = (math.sin(t * 2.5) + 1) / 2
        glow_r = int(vent_r * (1.5 + pulse * 0.5))
        glow_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        glow_alpha = int(20 + pulse * 25)
        pygame.draw.circle(glow_surf, (*SciFiPalette.PLASMA_GLOW, glow_alpha),
                           (size // 2, size // 2), glow_r)
        surface.blit(glow_surf, (sx, sy))

        # Кольца
        ring_r = int(vent_r * (1.2 + pulse * 0.3))
        pygame.draw.circle(surface, darken(vent_color, 20), (cx, cy), ring_r, 1)

        # Центр
        pygame.draw.circle(surface, vent_color, (cx, cy), vent_r)
        core_color = brighten(vent_color, 50)
        pygame.draw.circle(surface, core_color, (cx, cy), max(1, vent_r // 2))

        # Пузырьки / вентиляционные отверстия
        details = self._get_details(tx, ty)
        scale = size / TILE_SIZE
        for d in details:
            if d['type'] != 'vent':
                continue
            dx = int(d['x'] * scale) + sx
            dy = int(d['y'] * scale) + sy
            ds = max(1, int(d['size'] * scale))
            bubble_phase = (t * 2 + d['x'] * 0.5) % 3
            if bubble_phase < 1:
                bc = brighten(SciFiPalette.PLASMA_GLOW, 30)
                pygame.draw.circle(surface, bc, (dx, dy), ds)

        # Поднимающийся пар
        if size >= 10:
            for i in range(2):
                phase = (t * 0.7 + i * 0.5) % 1.0
                steam_y = cy - int(phase * size * 0.9)
                steam_x = cx + int(math.sin(t * 2 + i * 2.4 + tx) * size * 0.12)
                steam_r = max(2, int((3 + phase * 5) * scale))
                steam_a = max(0, int(50 * (1 - phase)))
                if steam_a > 3:
                    puff = pygame.Surface((steam_r * 3, steam_r * 3), pygame.SRCALPHA)
                    pygame.draw.circle(puff, (*SciFiPalette.PLASMA_GLOW, steam_a),
                                       (steam_r * 3 // 2, steam_r * 3 // 2), steam_r)
                    surface.blit(puff, (steam_x - steam_r * 3 // 2,
                                        steam_y - steam_r * 3 // 2))

        # Рамка ресурса
        if size >= 12:
            pygame.draw.rect(surface, darken(SciFiPalette.PLASMA_SOURCE, 20),
                             (sx, sy, size, size), 1)

    def render_grid(self, surface, camera, color=None):
        """Отрисовка сетки поверх карты."""
        if color is None:
            color = (40, 50, 45)
        elif len(color) == 4:
            color = color[:3]

        start_x, start_y, end_x, end_y = camera.get_visible_tiles()
        zoom = camera.zoom
        tile_size = int(TILE_SIZE * zoom)

        if tile_size < 6:
            return  # Слишком мелко

        for ty in range(start_y, end_y + 1):
            wy = ty * TILE_SIZE
            sx1, sy1 = camera.world_to_screen(start_x * TILE_SIZE, wy)
            sx2, sy2 = camera.world_to_screen(end_x * TILE_SIZE, wy)
            pygame.draw.line(surface, color, (int(sx1), int(sy1)), (int(sx2), int(sy2)))

        for tx in range(start_x, end_x + 1):
            wx = tx * TILE_SIZE
            sx1, sy1 = camera.world_to_screen(wx, start_y * TILE_SIZE)
            sx2, sy2 = camera.world_to_screen(wx, end_y * TILE_SIZE)
            pygame.draw.line(surface, color, (int(sx1), int(sy1)), (int(sx2), int(sy2)))
