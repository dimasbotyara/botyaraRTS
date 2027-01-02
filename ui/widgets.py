"""
botyaraRTS - ui/widgets.py

A small visual system shared by all front-end screens.  The widgets intentionally
avoid image assets: tactical panels, bevels and glows are drawn in pygame so the
same interface stays crisp at every supported resolution.
"""
import pygame
from settings import *
from ui.icons import get_icon


# Command-console palette.  Kept here (rather than scattered through screens) so
# every screen reads as one product instead of a collection of unrelated dialogs.
INK = (7, 12, 20)
PANEL = (13, 23, 35)
PANEL_RAISED = (20, 35, 52)
LINE = (62, 96, 124)
MUTED = (128, 151, 170)
CYAN = (53, 210, 255)
BLUE = (43, 123, 220)
MINT = (73, 235, 167)
AMBER = (255, 190, 76)
RED = (245, 91, 104)


def brighten(color, amount=30):
    return (
        min(255, color[0] + amount),
        min(255, color[1] + amount),
        min(255, color[2] + amount),
    )


def darken(color, amount=30):
    return (
        max(0, color[0] - amount),
        max(0, color[1] - amount),
        max(0, color[2] - amount),
    )


def _rounded_rect(surface, color, rect, radius=10, width=0):
    """pygame's rect accepts Rect and tuple; this keeps drawing helpers concise."""
    pygame.draw.rect(surface, color, pygame.Rect(rect), width=width,
                     border_radius=max(0, radius))


def draw_background(surface, time_value=0.0, grid=True):
    """Deep-space tactical backdrop used by menu, settings and match screens."""
    w, h = surface.get_size()
    # Vertical blue-black gradient gives the UI visual depth before any panel is
    # placed on top.  Lines are cheap and look better than a flat fill.
    for y in range(0, h, 3):
        p = y / max(1, h - 1)
        color = (5 + int(4 * p), 12 + int(8 * p), 22 + int(14 * p))
        pygame.draw.rect(surface, color, (0, y, w, min(3, h - y)))

    # Soft strategic glow in the upper-right quadrant.
    glow = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = int(w * .76), int(h * .22)
    for radius, alpha in ((min(w, h) // 2, 8), (min(w, h) // 3, 13),
                          (min(w, h) // 6, 18)):
        pygame.draw.circle(glow, (18, 143, 255, alpha), (cx, cy), radius)
    surface.blit(glow, (0, 0))

    if grid:
        grid_overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        spacing = 56
        offset = int(time_value * 7) % spacing
        for x in range(-spacing + offset, w + spacing, spacing):
            pygame.draw.line(grid_overlay, (74, 144, 190, 13), (x, 0), (x, h), 1)
        for y in range(-spacing + offset, h + spacing, spacing):
            pygame.draw.line(grid_overlay, (74, 144, 190, 11), (0, y), (w, y), 1)
        surface.blit(grid_overlay, (0, 0))


def draw_corner_frame(surface, rect, color=CYAN, corner=16, width=2,
                      alpha=190):
    """Draw four technical corner marks without boxing the content in heavily."""
    rect = pygame.Rect(rect)
    layer = pygame.Surface(rect.size, pygame.SRCALPHA)
    c = (*color, alpha)
    # top left
    pygame.draw.line(layer, c, (0, corner), (0, 0), width)
    pygame.draw.line(layer, c, (0, 0), (corner, 0), width)
    # top right
    pygame.draw.line(layer, c, (rect.width - corner, 0), (rect.width, 0), width)
    pygame.draw.line(layer, c, (rect.width, 0), (rect.width, corner), width)
    # bottom corners
    pygame.draw.line(layer, c, (0, rect.height - corner), (0, rect.height), width)
    pygame.draw.line(layer, c, (0, rect.height), (corner, rect.height), width)
    pygame.draw.line(layer, c, (rect.width - corner, rect.height), (rect.width, rect.height), width)
    pygame.draw.line(layer, c, (rect.width, rect.height - corner), (rect.width, rect.height), width)
    surface.blit(layer, rect.topleft)


def draw_panel(surface, rect, opacity=224, accent=CYAN, title=None,
               title_font=None, icon=None):
    """A layered command-console panel with a restrained cyan technical frame."""
    rect = pygame.Rect(rect)
    # Ambient shadow separates panels even on bright in-game backgrounds.
    shadow = pygame.Surface((rect.width + 14, rect.height + 16), pygame.SRCALPHA)
    _rounded_rect(shadow, (0, 0, 0, min(155, opacity)), (7, 8, rect.width, rect.height), 13)
    surface.blit(shadow, (rect.x - 7, rect.y - 8))

    body = pygame.Surface(rect.size, pygame.SRCALPHA)
    _rounded_rect(body, (*PANEL, opacity), body.get_rect(), 12)
    # Hairline on top and subtle inner wash make panels less flat.
    _rounded_rect(body, (*LINE, min(190, opacity)), body.get_rect(), 12, 1)
    pygame.draw.line(body, (*accent, min(145, opacity)), (14, 1),
                     (max(14, rect.width - 14), 1), 2)
    pygame.draw.line(body, (255, 255, 255, 13), (14, 4),
                     (max(14, rect.width - 14), 4), 1)
    surface.blit(body, rect.topleft)
    draw_corner_frame(surface, rect.inflate(-12, -12), accent, corner=11, width=1,
                      alpha=115)

    if title and title_font:
        tx = rect.x + 18
        if icon:
            title_icon = get_icon(icon, max(14, title_font.get_height() - 4), accent)
            if title_icon is not None:
                surface.blit(title_icon, (tx, rect.y + 15))
                tx += title_icon.get_width() + 8
        label = title_font.render(title, True, accent)
        surface.blit(label, (tx, rect.y + 12))
        pygame.draw.line(surface, (*LINE, 180), (rect.x + 18, rect.y + 43),
                         (rect.right - 18, rect.y + 43), 1)


def draw_section_label(surface, font, text, x, y, icon=None, color=CYAN,
                       rule_width=0):
    """Compact all-purpose panel heading with an optional leading icon and rule."""
    tx = x
    if icon:
        glyph = get_icon(icon, max(13, font.get_height() - 5), color)
        if glyph is not None:
            surface.blit(glyph, (tx, y + (font.get_height() - glyph.get_height()) // 2))
            tx += glyph.get_width() + 7
    label = font.render(text, True, color)
    surface.blit(label, (tx, y))
    if rule_width:
        start = tx + label.get_width() + 12
        pygame.draw.line(surface, (*color, 105), (start, y + font.get_height() // 2),
                         (x + rule_width, y + font.get_height() // 2), 1)


def draw_stat_pill(surface, rect, label, value, font, accent=CYAN, icon=None):
    """Small statistic capsule used for hero and briefing information."""
    rect = pygame.Rect(rect)
    chip = pygame.Surface(rect.size, pygame.SRCALPHA)
    _rounded_rect(chip, (17, 34, 50, 225), chip.get_rect(), 8)
    _rounded_rect(chip, (*accent, 125), chip.get_rect(), 8, 1)
    surface.blit(chip, rect.topleft)
    x = rect.x + 10
    if icon:
        glyph = get_icon(icon, 14, accent)
        if glyph is not None:
            surface.blit(glyph, (x, rect.centery - glyph.get_height() // 2))
            x += glyph.get_width() + 5
    prefix = font.render(label.upper(), True, MUTED)
    surface.blit(prefix, (x, rect.y + 5))
    val = font.render(str(value), True, COLOR_UI_TEXT)
    surface.blit(val, (x, rect.bottom - val.get_height() - 5))


class Button:
    """Tactile command button with primary, neutral, success and danger variants."""

    ACCENT = (24, 126, 218)
    NEUTRAL = (31, 51, 72)
    DANGER = (130, 47, 58)
    SUCCESS = (31, 124, 83)

    def __init__(self, rect, label, font, kind='neutral', callback=None,
                 border_radius=8, data=None, icon=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.kind = kind
        self.callback = callback
        self.border_radius = border_radius
        self.data = data
        self.icon = icon

    @property
    def base_color(self):
        return {
            'accent': self.ACCENT,
            'neutral': self.NEUTRAL,
            'danger': self.DANGER,
            'success': self.SUCCESS,
        }.get(self.kind, self.NEUTRAL)

    def draw(self, surface, mouse_pos, enabled=True, selected=False):
        rect = self.rect
        hovered = enabled and rect.collidepoint(mouse_pos)
        base = self.base_color if enabled else (35, 45, 55)
        fill = brighten(base, 22 if hovered else 0)
        if selected:
            fill = brighten(base, 34)

        # Full, soft glow only on interaction. It makes clickable targets obvious
        # without permanently flooding the screen with neon.
        if hovered or selected:
            glow = pygame.Surface((rect.width + 18, rect.height + 18), pygame.SRCALPHA)
            _rounded_rect(glow, (*brighten(base, 65), 30 if hovered else 20),
                          (5, 5, rect.width + 8, rect.height + 8),
                          self.border_radius + 4)
            surface.blit(glow, (rect.x - 9, rect.y - 9))

        body = pygame.Surface(rect.size, pygame.SRCALPHA)
        _rounded_rect(body, (*fill, 245 if enabled else 175), body.get_rect(), self.border_radius)
        # A top highlight and 3px left accent emulate a physical control surface.
        pygame.draw.line(body, (*brighten(base, 78), 210), (self.border_radius, 1),
                         (rect.width - self.border_radius, 1), 1)
        pygame.draw.rect(body, (*brighten(base, 65), 210), (0, 5, 3, max(0, rect.height - 10)),
                         border_radius=2)
        border = CYAN if selected else brighten(base, 58 if hovered else 28)
        _rounded_rect(body, (*border, 255 if enabled else 130), body.get_rect(), self.border_radius, 1)
        surface.blit(body, rect.topleft)

        text_color = COLOR_UI_TEXT if enabled else COLOR_UI_TEXT_DIM
        text = self.font.render(self.label, True, text_color)
        icon = get_icon(self.icon, max(14, min(rect.height - 14, text.get_height() + 2)), text_color) \
            if self.icon else None
        total_w = text.get_width() + (icon.get_width() + 8 if icon is not None else 0)
        x = rect.centerx - total_w // 2
        if icon is not None:
            surface.blit(icon, (x, rect.centery - icon.get_height() // 2))
            x += icon.get_width() + 8
        surface.blit(text, (x, rect.centery - text.get_height() // 2))

    def handle_click(self, pos):
        if self.rect.collidepoint(pos):
            if self.callback:
                self.callback()
            return True
        return False


def draw_chip_row(surface, font, x, y, labels, current_idx, mouse_pos,
                  height=30, min_width=60, pad=9, gap=7, icons=None):
    """Draw selectable tactical chips and return their rects for the caller's hit test."""
    rects = []
    cx = x
    for i, label in enumerate(labels):
        text = font.render(str(label), True, COLOR_UI_TEXT)
        glyph = None
        if icons and i < len(icons) and icons[i]:
            glyph = get_icon(icons[i], max(12, height - 12), COLOR_UI_TEXT)
        icon_w = glyph.get_width() + 5 if glyph is not None else 0
        width = max(min_width, text.get_width() + icon_w + pad * 2)
        rect = pygame.Rect(cx, y, width, height)
        rects.append(rect)
        active = i == current_idx
        hovered = rect.collidepoint(mouse_pos)
        base = (19, 112, 190) if active else (28, 46, 65)
        fill = brighten(base, 18) if hovered else base
        _rounded_rect(surface, fill, rect, 6)
        _rounded_rect(surface, CYAN if active else (72, 105, 132), rect, 6, 1)
        if active:
            pygame.draw.rect(surface, (111, 231, 255), (rect.x + 7, rect.bottom - 3,
                             max(1, rect.width - 14), 2), border_radius=1)
        tx = rect.x + pad
        if glyph is not None:
            surface.blit(glyph, (tx, rect.centery - glyph.get_height() // 2))
            tx += glyph.get_width() + 5
        surface.blit(text, (tx, rect.centery - text.get_height() // 2 - (1 if active else 0)))
        cx += width + gap
    return rects, None


def draw_spinner(surface, font, x, y, label_text, height=34, width=196):
    """Draw a compact '< value >' control and return its three interaction rects."""
    arrow_w = height
    left_rect = pygame.Rect(x, y, arrow_w, height)
    value_rect = pygame.Rect(x + arrow_w + 5, y, width - arrow_w * 2 - 10, height)
    right_rect = pygame.Rect(value_rect.right + 5, y, arrow_w, height)
    mouse_pos = pygame.mouse.get_pos()

    _rounded_rect(surface, (16, 31, 47), value_rect, 6)
    _rounded_rect(surface, (76, 111, 140), value_rect, 6, 1)
    for rect, icon_name in ((left_rect, 'chevron-left'), (right_rect, 'chevron-right')):
        hovered = rect.collidepoint(mouse_pos)
        _rounded_rect(surface, (20, 114, 193) if hovered else (29, 52, 73), rect, 6)
        _rounded_rect(surface, CYAN if hovered else (76, 111, 140), rect, 6, 1)
        icon = get_icon(icon_name, max(12, height - 14), COLOR_UI_TEXT)
        if icon is not None:
            surface.blit(icon, (rect.centerx - icon.get_width() // 2,
                                rect.centery - icon.get_height() // 2))
    text = font.render(str(label_text), True, COLOR_UI_TEXT)
    surface.blit(text, (value_rect.centerx - text.get_width() // 2,
                        value_rect.centery - text.get_height() // 2))
    return left_rect, right_rect, value_rect


def draw_header(surface, font, text, x, y, color=CYAN, icon=None):
    """Compatibility helper used by older screens."""
    draw_section_label(surface, font, text, x, y, icon=icon, color=color)
