"""
botyaraRTS - ui/icons.py
Иконки Lucide для Pygame.

Иконки лежат в assets/icons/*.png (рагстеризованные SVG из npm-пакета
lucide-static — весь пакет сохранён в assets/lucide/, ничего не удалялось).
Иконки нарисованы белым штрихом на прозрачном фоне: окрашиваем их в
цвет UI через BLEND_RGBA_MULT и масштабируем под нужный размер.

Основные функции:
    get_icon(name, size, color)   -> pygame.Surface (с кэшем)
    draw_icon(surface, name, rect, color, size)
    draw_icon_text(surface, name, text, font, x, y, color, gap)
"""
import os
import pygame

from settings import resource_path, COLOR_UI_TEXT

ICON_DIR = resource_path('assets', 'icons')

# Кэш: (имя, размер, цвет) -> Surface
_cache = {}


def _load_master(name):
    """Загрузить master-иконку (без окрашивания и масштаба)."""
    path = os.path.join(ICON_DIR, f'{name}.png')
    if not os.path.exists(path):
        return None
    surf = pygame.image.load(path)
    if surf.get_alpha() is None:
        surf = surf.convert_alpha()
    return surf


def get_icon(name, size=24, color=COLOR_UI_TEXT):
    """Получить иконку заданного размера и цвета (с кэшированием)."""
    key = (name, int(size), tuple(color))
    cached = _cache.get(key)
    if cached is not None:
        return cached

    master = _load_master(name)
    if master is None:
        return None

    target = int(size)
    if master.get_width() == target and master.get_height() == target:
        surf = master.copy()
    else:
        surf = pygame.transform.smoothscale(master, (target, target))

    # Белая иконка → окрашиваем в нужный цвет, сохраняя прозрачность
    surf.fill(color, special_flags=pygame.BLEND_RGBA_MULT)
    _cache[key] = surf
    return surf


def draw_icon(surface, name, rect, color=COLOR_UI_TEXT, size=None):
    """Нарисовать иконку, центрированную в rect (или в (x, y) — центр)."""
    if size is None:
        size = max(12, min(rect.width, rect.height) - 4)
    icon = get_icon(name, size, color)
    if icon is None:
        return False
    surface.blit(icon, (rect.centerx - icon.get_width() // 2,
                        rect.centery - icon.get_height() // 2))
    return True


def draw_icon_at(surface, name, center, color=COLOR_UI_TEXT, size=24):
    """Нарисовать иконку с центром в точке (x, y)."""
    icon = get_icon(name, size, color)
    if icon is None:
        return False
    surface.blit(icon, (center[0] - icon.get_width() // 2,
                        center[1] - icon.get_height() // 2))
    return True


def draw_icon_text(surface, name, text, font, x, y, color=COLOR_UI_TEXT,
                   gap=8, icon_size=None, align='left'):
    """Нарисовать иконку + текст. Возвращает общую ширину.

    align: 'left' — текст слева от иконки, 'right' — справа.
    """
    text_surf = font.render(text, True, color)
    if icon_size is None:
        icon_size = max(14, font.get_height() - 2)
    icon = get_icon(name, icon_size, color)

    if align == 'right':
        total = text_surf.get_width() + (icon.get_width() if icon else 0) + gap
        tx = x + total - text_surf.get_width()
        ix = tx - gap - (icon.get_width() if icon else 0)
    else:
        ix = x
        tx = x + (icon.get_width() if icon else 0) + gap

    if icon is not None:
        surface.blit(icon, (ix, y + (font.get_height() - icon.get_height()) // 2))
    surface.blit(text_surf, (tx, y))
    return text_surf.get_width() + (icon.get_width() if icon else 0) + gap


def icon_exists(name):
    return os.path.exists(os.path.join(ICON_DIR, f'{name}.png'))
