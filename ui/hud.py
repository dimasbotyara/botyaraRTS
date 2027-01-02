"""
botyaraRTS - ui/hud.py
Основной HUD: ресурсы, панель управления, информация о выделенных юнитах.
"""
import pygame
from settings import *
from entities.building import ALL_BUILDINGS
from localization import t, t_unit, t_building
from ui.font_utils import SmartFont
from ui.icons import get_icon
from ui.widgets import draw_panel, draw_section_label, CYAN, MINT, AMBER, MUTED

# Иконки кнопок строительства/производства (assets/icons/*.png).
# Раньше на кнопках были только обрезанное название и цена — иконок не было.
BUILDING_ICONS = {
    'Headquarters': 'crown',
    'Supply Depot': 'warehouse',
    'Refinery': 'recycle',
    'Plasma Extractor': 'zap',
    'Trading Post': 'banknote',
    'Barracks': 'swords',
    'Factory': 'factory',
    'Starport': 'rocket',
    'Spec Ops Lab': 'crosshair',
    'Turret': 'target',
    'SAM Site': 'radar',
    'Wall': 'shield',
    'Artillery Bunker': 'bomb',
    'Shield Generator': 'shield-plus',
    'Armory': 'sword',
    'Engineering Bay': 'wrench',
}

UNIT_ICONS = {
    'Worker': 'hard-hat',
    'Scout': 'eye',
    'Trooper': 'crosshair',
    'Sniper': 'target',
    'Rocket Soldier': 'rocket',
    'Medic': 'heart',
    'Exo Soldier': 'shield',
    'Buggy': 'gauge',
    'Battle Tank': 'shield',
    'Flamethrower': 'zap',
    'Siege Artillery': 'crosshair',
    'Mobile AA': 'radar',
    'Mech Walker': 'bot',
    'Scout Drone': 'eye',
    'Attack Helicopter': 'navigation',
    'Fighter': 'rocket',
    'Bomber': 'bomb',
    'Transport': 'package',
    'Saboteur': 'eye-off',
    'Psi Operative': 'brain',
    'Mine Layer': 'bomb',
    'Punisher': 'skull',
}


def building_icon_name(temp):
    """Имя иконки здания по временному экземпляру (fallback — категория)."""
    if temp.name in BUILDING_ICONS:
        return BUILDING_ICONS[temp.name]
    return {
        'economy': 'home',
        'production': 'factory',
        'research': 'flask-conical',
        'defense': 'shield',
    }.get(getattr(temp, 'category', ''), 'layout')


def unit_icon_name(temp):
    """Имя иконки юнита по временному экземпляру (fallback — тип юнита)."""
    if temp.name in UNIT_ICONS:
        return UNIT_ICONS[temp.name]
    return {
        'infantry': 'crosshair',
        'vehicle': 'cog',
        'aircraft': 'navigation',
        'special': 'sparkles',
    }.get(getattr(temp, 'unit_type', ''), 'sparkles')


class HUD:
    """Игровой интерфейс."""

    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h

        # Панель управления (нижняя центральная консоль)
        self.panel_height = 178
        # Leave a deliberate 20px air gap beside the minimap.  The rest of the
        # bottom edge becomes a wide command console rather than a floating box.
        self.panel_width = (screen_w - 250) if screen_w >= 900 else max(350, screen_w - 30)
        self.panel_x = 230 if screen_w >= 900 else (screen_w - self.panel_width) // 2
        self.panel_y = screen_h - self.panel_height - 10
        self.panel_rect = pygame.Rect(
            self.panel_x, self.panel_y,
            self.panel_width, self.panel_height
        )

        # Вкладки строительства
        self.build_tabs = [t('hud.tab_base'), t('hud.tab_defense'), t('hud.tab_advanced'), t('hud.tab_units')]
        self.build_tab_keys = ['economy', 'production', 'research', 'defense']
        self.current_tab = 0
        self.tab_rects = []

        # Кнопки юнитов в панели
        self.action_buttons = []
        self.button_size = 52
        self.button_margin = 6

        # Шрифты
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        self._init_fonts()

        # Верхняя telemetry band
        self.resource_bar_height = 66

        # Слоты улучшений
        self.upgrade_slot_size = 40

    def _init_fonts(self):
        self.font_large = SmartFont(24, bold=True)
        self.font_medium = SmartFont(18, bold=True)
        self.font_small = SmartFont(14)

    def is_point_on_panel(self, x, y):
        """Проверить, находится ли точка на панели UI."""
        if self.panel_rect.collidepoint(x, y):
            return True
        if y < self.resource_bar_height:
            return True
        return False

    def render(self, surface, game_state, selected_entities):
        """Отрисовка HUD."""
        self._render_resource_bar(surface, game_state)
        self._render_bottom_panel(surface, game_state, selected_entities)
        self._render_upgrade_slots(surface, game_state)

    def _render_resource_bar(self, surface, game_state):
        """Top-left telemetry cards: readable at a glance, never a text ribbon."""
        player = game_state.players.get(game_state.local_player_id)
        if not player:
            return

        def resource_card(rect, icon_name, label, amount, accent):
            card = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(card, (10, 23, 35, 220), card.get_rect(), border_radius=8)
            pygame.draw.rect(card, (*accent, 155), card.get_rect(), 1, border_radius=8)
            pygame.draw.rect(card, (*accent, 210), (0, 9, 3, max(1, rect.height - 18)), border_radius=2)
            surface.blit(card, rect.topleft)
            glyph = get_icon(icon_name, 19, accent)
            tx = rect.x + 13
            if glyph is not None:
                surface.blit(glyph, (tx, rect.y + 11))
                tx += glyph.get_width() + 7
            caption = self.font_small.render(label.upper(), True, MUTED)
            value = self.font_medium.render(str(amount), True, COLOR_UI_TEXT)
            surface.blit(caption, (tx, rect.y + 7))
            surface.blit(value, (tx, rect.y + 24))

        x = 14
        card_w, card_h = 132, 49
        resource_card(pygame.Rect(x, 10, card_w, card_h), 'pickaxe',
                      t('hud.resource_titan'), int(player.titan), COLOR_TITAN_ORE)
        x += card_w + 8
        resource_card(pygame.Rect(x, 10, card_w, card_h), 'zap',
                      t('hud.resource_plasma'), int(player.plasma), COLOR_PLASMA_GEYSER)
        x += card_w + 8
        supply_color = MINT if player.current_supply < player.max_supply else COLOR_UI_DANGER
        resource_card(pygame.Rect(x, 10, 146, card_h), 'users',
                      t('hud.resource_supply'),
                      f"{player.current_supply} / {player.max_supply}", supply_color)

        # Status chip on the right keeps the timer visible without competing with
        # the command cards; FPS remains available as a secondary diagnostic.
        game_time = int(game_state.game_time)
        timer_rect = pygame.Rect(self.screen_w - 155, 10, 141, 49)
        timer = pygame.Surface(timer_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(timer, (10, 23, 35, 220), timer.get_rect(), border_radius=8)
        pygame.draw.rect(timer, (*CYAN, 155), timer.get_rect(), 1, border_radius=8)
        surface.blit(timer, timer_rect.topleft)
        clock_icon = get_icon('clock', 18, CYAN)
        if clock_icon is not None:
            surface.blit(clock_icon, (timer_rect.x + 13, timer_rect.y + 16))
        minutes, seconds = divmod(game_time, 60)
        timer_text = self.font_medium.render(f"{minutes:02d}:{seconds:02d}", True, COLOR_UI_TEXT)
        surface.blit(timer_text, (timer_rect.x + 40, timer_rect.y + 8))
        fps = self.font_small.render(t('hud.fps', fps=int(game_state.clock.get_fps())), True, MUTED)
        surface.blit(fps, (timer_rect.x + 40, timer_rect.y + 28))

    def _render_bottom_panel(self, surface, game_state, selected_entities):
        """Wide tactical console with a dedicated selection readout and action bay."""
        opacity = int(255 * game_settings.get('ui_opacity'))
        draw_panel(surface, self.panel_rect, opacity=max(160, opacity), accent=CYAN)
        panel_y = self.panel_y + 15
        self.tab_rects = []
        self.action_buttons = []

        draw_section_label(surface, self.font_small, t('hud.command_console'),
                           self.panel_x + 18, panel_y, icon='terminal', color=CYAN,
                           rule_width=self.panel_width - 36)
        divider_x = self.panel_x + min(238, int(self.panel_width * .28))
        pygame.draw.line(surface, (67, 107, 134), (divider_x, panel_y + 34),
                         (divider_x, self.panel_rect.bottom - 16), 1)

        if not selected_entities:
            self._render_empty_console(surface, panel_y, divider_x)
        elif len(selected_entities) == 1:
            self._render_single_info(surface, selected_entities[0], panel_y + 40, game_state)
        else:
            self._render_group_info(surface, selected_entities, panel_y + 40)

    def _render_empty_console(self, surface, panel_y, divider_x):
        icon = get_icon('mouse-pointer', 28, MUTED)
        if icon is not None:
            surface.blit(icon, (self.panel_x + 23, panel_y + 49))
        title = self.font_medium.render(t('hud.no_selection'), True, COLOR_UI_TEXT)
        hint_one = self.font_small.render(t('hud.no_selection_hint_line1'), True, MUTED)
        hint_two = self.font_small.render(t('hud.no_selection_hint_line2'), True, MUTED)
        surface.blit(title, (self.panel_x + 60, panel_y + 46))
        surface.blit(hint_one, (self.panel_x + 60, panel_y + 71))
        surface.blit(hint_two, (self.panel_x + 60, panel_y + 88))

        # Always-visible control reminders replace a large area of dead UI while
        # avoiding clickable pseudo-controls.
        tips = [
            ('mouse-pointer', t('hud.tip_select'), CYAN),
            ('crosshair', t('hud.tip_attack'), AMBER),
            ('message-square', t('hud.tip_chat'), MINT),
        ]
        available = self.panel_rect.right - divider_x - 24
        width = max(110, (available - 16) // 3)
        for i, (icon_name, text, accent) in enumerate(tips):
            rect = pygame.Rect(divider_x + 17 + i * (width + 8), panel_y + 47,
                               width, 54)
            bg = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(bg, (16, 34, 49, 190), bg.get_rect(), border_radius=7)
            pygame.draw.rect(bg, (*accent, 130), bg.get_rect(), 1, border_radius=7)
            surface.blit(bg, rect.topleft)
            glyph = get_icon(icon_name, 17, accent)
            if glyph is not None:
                surface.blit(glyph, (rect.x + 10, rect.y + 10))
            tip = self.font_small.render(text, True, COLOR_UI_TEXT)
            surface.blit(tip, (rect.x + 10, rect.y + 30))

    @staticmethod
    def _row_icon_y(icon, text_surf, text_y=6):
        """Y для иконки, выровненной по центру строки текста."""
        return text_y + (text_surf.get_height() - icon.get_height()) // 2

    def _draw_action_button(self, surface, rect, temp, icon_name, can_afford):
        """Compact production/build card with cost, icon and a crisp affordability state."""
        hovered = rect.collidepoint(pygame.mouse.get_pos()) and can_afford
        accent = temp.color if can_afford else (83, 91, 99)
        base = (26, 43, 57) if can_afford else (32, 37, 42)
        card = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(card, (*base, 242), card.get_rect(), border_radius=7)
        pygame.draw.rect(card, (*accent, 235 if hovered else 150), card.get_rect(), 1, border_radius=7)
        pygame.draw.rect(card, (*accent, 190), (0, 6, 3, rect.height - 12), border_radius=2)
        if hovered:
            pygame.draw.rect(card, (*accent, 32), (3, 3, rect.width - 6, rect.height - 6), border_radius=5)
        surface.blit(card, rect.topleft)

        display_name = t_building(temp.name) if getattr(temp, 'is_building', False) else t_unit(temp.name)
        # Cards are deliberately icon-first.  Shorten labels by measured width,
        # not by a magic character count, so Cyrillic stays inside its target.
        short_name = display_name
        name_text = self.font_small.render(short_name, True,
                                           COLOR_UI_TEXT if can_afford else MUTED)
        while name_text.get_width() > rect.width - 6 and len(short_name) > 2:
            short_name = short_name[:-1]
            name_text = self.font_small.render(short_name + '…', True,
                                               COLOR_UI_TEXT if can_afford else MUTED)
        surface.blit(name_text, (rect.centerx - name_text.get_width() // 2, rect.y + 4))

        icon = get_icon(icon_name, 21, COLOR_UI_TEXT if can_afford else MUTED)
        if icon is not None:
            surface.blit(icon, (rect.centerx - icon.get_width() // 2, rect.y + 21))

        cost_text = self.font_small.render(str(temp.cost_titan), True,
                                           COLOR_TITAN_ORE if can_afford else MUTED)
        cost_icon = get_icon('pickaxe', 10, COLOR_TITAN_ORE if can_afford else MUTED)
        cx = rect.centerx - (cost_text.get_width() + (cost_icon.get_width() + 2 if cost_icon else 0)) // 2
        if cost_icon is not None:
            surface.blit(cost_icon, (cx, rect.bottom - 15))
            cx += cost_icon.get_width() + 2
        surface.blit(cost_text, (cx, rect.bottom - 16))

    def _render_build_tabs(self, surface, game_state, panel_y, start_x=None):
        """Build categories and cards in the right-side action bay."""
        if start_x is None:
            start_x = self.panel_x + min(260, int(self.panel_width * .30))
        self.tab_rects = []
        tab_x = start_x
        available = self.panel_rect.right - start_x - 18
        tab_width = max(72, min(108, (available - 12) // 4))
        tab_height = 27
        category_icons = {
            'economy': 'home', 'production': 'swords',
            'research': 'flask-conical', 'defense': 'shield',
        }

        for i, tab_name in enumerate(self.build_tabs):
            rect = pygame.Rect(tab_x + i * (tab_width + 4), panel_y, tab_width, tab_height)
            self.tab_rects.append(rect)
            active = i == self.current_tab
            bg = (18, 111, 187) if active else (25, 43, 59)
            pygame.draw.rect(surface, bg, rect, border_radius=6)
            pygame.draw.rect(surface, CYAN if active else (65, 98, 123), rect, 1, border_radius=6)
            cat = self.build_tab_keys[i]
            tab_icon = get_icon(category_icons.get(cat, 'layout'), 12,
                                COLOR_UI_TEXT if active else MUTED)
            text = self.font_small.render(tab_name, True, COLOR_UI_TEXT if active else MUTED)
            tw = text.get_width() + (tab_icon.get_width() + 4 if tab_icon else 0)
            tx = rect.centerx - tw // 2
            if tab_icon is not None:
                surface.blit(tab_icon, (tx, rect.centery - tab_icon.get_height() // 2))
                tx += tab_icon.get_width() + 4
            surface.blit(text, (tx, rect.centery - text.get_height() // 2))

        self.action_buttons = []
        buildings = ALL_BUILDINGS.get(self.build_tab_keys[self.current_tab], [])
        btn_y, btn_x = panel_y + 37, start_x
        player = game_state.players.get(game_state.local_player_id)
        for i, building_class in enumerate(buildings):
            temp = building_class(0, 0)
            rect = pygame.Rect(btn_x + i * (self.button_size + self.button_margin),
                               btn_y, self.button_size, self.button_size)
            if rect.right > self.panel_rect.right - 14:
                break
            can_afford = True
            if player:
                cost_mult = player.get_upgrade_bonus('building_cost', 1.0)
                can_afford = player.can_afford(int(temp.cost_titan * cost_mult),
                                                int(temp.cost_plasma * cost_mult))
            icon_name = building_icon_name(temp)
            self._draw_action_button(surface, rect, temp, icon_name, can_afford)
            self.action_buttons.append({'rect': rect, 'building_class': building_class,
                                        'icon': icon_name, 'enabled': can_afford})

    def _render_single_info(self, surface, entity, panel_y, game_state):
        """Selection readout left, contextual actions right."""
        info_x = self.panel_x + 18
        actions_x = self.panel_x + min(260, int(self.panel_width * .30))
        display_name = t_unit(entity.name) if entity.is_unit else t_building(entity.name)
        icon_name = unit_icon_name(entity) if entity.is_unit else building_icon_name(entity)
        emblem = pygame.Rect(info_x, panel_y + 2, 42, 42)
        pygame.draw.rect(surface, (20, 47, 64), emblem, border_radius=8)
        pygame.draw.rect(surface, (*entity.color, 190), emblem, 1, border_radius=8)
        glyph = get_icon(icon_name, 22, entity.color)
        if glyph is not None:
            surface.blit(glyph, (emblem.centerx - glyph.get_width() // 2,
                                 emblem.centery - glyph.get_height() // 2))
        name_text = self.font_medium.render(display_name, True, COLOR_UI_TEXT)
        surface.blit(name_text, (info_x + 52, panel_y + 2))

        # Visual health and shield telemetry is faster to parse than two text rows.
        meter_x = info_x + 52
        meter_w = max(122, actions_x - meter_x - 25)
        meter_y = panel_y + 28
        hp_ratio = max(0.0, min(1.0, entity.hp / entity.max_hp if entity.max_hp else 0))
        pygame.draw.rect(surface, (55, 23, 29), (meter_x, meter_y, meter_w, 7), border_radius=3)
        pygame.draw.rect(surface, COLOR_HP_BAR_FULL, (meter_x, meter_y, int(meter_w * hp_ratio), 7), border_radius=3)
        hp = self.font_small.render(f"{int(entity.hp)} / {int(entity.max_hp)}", True, MUTED)
        surface.blit(hp, (meter_x, meter_y + 9))
        if entity.max_shield > 0:
            shield_ratio = max(0.0, min(1.0, entity.shield / entity.max_shield))
            sy = meter_y + 27
            pygame.draw.rect(surface, (16, 35, 58), (meter_x, sy, meter_w, 5), border_radius=2)
            pygame.draw.rect(surface, COLOR_SHIELD_BAR, (meter_x, sy, int(meter_w * shield_ratio), 5), border_radius=2)

        draw_section_label(surface, self.font_small, t('hud.action_bay'), actions_x,
                           panel_y - 26, icon='panels-top-left', color=CYAN,
                           rule_width=self.panel_rect.right - actions_x - 18)

        if entity.is_building and not entity.is_completed:
            status_y = panel_y + 53
            if not getattr(entity, 'is_physical', True):
                status = self.font_small.render(t('hud.awaiting_worker'), True, MINT)
            else:
                pct = int(100 * entity.construction_progress / entity.build_time) if entity.build_time else 0
                status = self.font_small.render(f"{t('hud.under_construction')} {pct}%", True, AMBER)
            surface.blit(status, (info_x, status_y))

        if getattr(entity, 'can_build', False) or getattr(entity, 'name', '') == 'Worker':
            self._render_build_tabs(surface, game_state, panel_y, start_x=actions_x)
            return

        if entity.is_unit:
            stats = self.font_small.render(
                t('hud.dmg_rng_spd', dmg=entity.attack_damage, rng=entity.attack_range,
                  spd=int(entity.speed)), True, MUTED)
            stance = self.font_small.render(
                t('hud.stance', stance=t(f'stance.{entity.stance}')), True, MUTED)
            surface.blit(stats, (actions_x, panel_y + 7))
            surface.blit(stance, (actions_x, panel_y + 30))

        if entity.is_building and entity.can_produce and entity.is_completed:
            self.action_buttons = []
            btn_x, btn_y = actions_x, panel_y + 1
            for i, unit_class in enumerate(entity.get_producible_units() if hasattr(entity, 'get_producible_units') else []):
                temp = unit_class(0, 0)
                rect = pygame.Rect(btn_x + i * (self.button_size + self.button_margin), btn_y,
                                   self.button_size, self.button_size)
                if rect.right > self.panel_rect.right - 14:
                    break
                player = game_state.players.get(game_state.local_player_id)
                can_afford = True
                if player:
                    can_afford = player.can_afford(temp.cost_titan, temp.cost_plasma) and                         player.current_supply + temp.supply_cost <= player.max_supply
                icon_name = unit_icon_name(temp)
                self._draw_action_button(surface, rect, temp, icon_name, can_afford)
                self.action_buttons.append({'rect': rect, 'unit_class': unit_class,
                                            'building': entity, 'icon': icon_name,
                                            'enabled': can_afford})

            queue_y = btn_y + self.button_size + 10
            for i, item in enumerate(entity.production_queue[:10]):
                temp = item['unit_class'](0, 0)
                qr = pygame.Rect(btn_x + i * 34, queue_y, 30, 30)
                progress = item['elapsed'] / item['build_time'] if item['build_time'] else 0
                pygame.draw.rect(surface, (19, 38, 54), qr, border_radius=5)
                pygame.draw.rect(surface, COLOR_UI_ACCENT,
                                 (qr.x + 2, qr.bottom - 3, int((qr.width - 4) * progress), 2),
                                 border_radius=1)
                pygame.draw.rect(surface, (73, 104, 129), qr, 1, border_radius=5)
                q_icon = get_icon(unit_icon_name(temp), 15, COLOR_UI_TEXT)
                if q_icon is not None:
                    surface.blit(q_icon, (qr.centerx - q_icon.get_width() // 2,
                                          qr.centery - q_icon.get_height() // 2))

    def _render_group_info(self, surface, entities, panel_y):
        """Group selection shown as a compact roster plus an orders reminder."""
        type_counts = {}
        for entity in entities:
            data = type_counts.setdefault(entity.name, {'count': 0, 'color': entity.color,
                'icon': unit_icon_name(entity) if entity.is_unit else building_icon_name(entity)})
            data['count'] += 1

        info_x = self.panel_x + 18
        actions_x = self.panel_x + min(260, int(self.panel_width * .30))
        header = self.font_medium.render(t('hud.selected', count=len(entities)), True, COLOR_UI_TEXT)
        surface.blit(header, (info_x, panel_y + 1))
        y = panel_y + 29
        for name, data in list(type_counts.items())[:5]:
            glyph = get_icon(data['icon'], 13, data['color'])
            if glyph is not None:
                surface.blit(glyph, (info_x, y + 2))
            label = self.font_small.render(f"{name}  × {data['count']}", True, MUTED)
            surface.blit(label, (info_x + 19, y))
            y += 18

        draw_section_label(surface, self.font_small, t('hud.orders'), actions_x,
                           panel_y - 26, icon='route', color=CYAN,
                           rule_width=self.panel_rect.right - actions_x - 18)
        cards = [
            ('move', t('hud.order_move'), CYAN),
            ('crosshair', t('hud.order_attack'), AMBER),
            ('shield', t('hud.order_stance'), MINT),
        ]
        space = self.panel_rect.right - actions_x - 18
        width = max(104, (space - 14) // 3)
        for i, (icon_name, label, accent) in enumerate(cards):
            rect = pygame.Rect(actions_x + i * (width + 7), panel_y + 4, width, 52)
            pygame.draw.rect(surface, (17, 35, 50), rect, border_radius=7)
            pygame.draw.rect(surface, (*accent, 145), rect, 1, border_radius=7)
            glyph = get_icon(icon_name, 17, accent)
            if glyph is not None:
                surface.blit(glyph, (rect.x + 10, rect.y + 10))
            text = self.font_small.render(label, True, COLOR_UI_TEXT)
            surface.blit(text, (rect.x + 10, rect.y + 30))

    def _render_upgrade_slots(self, surface, game_state):
        """Слоты активных улучшений."""
        player = game_state.players.get(game_state.local_player_id)
        if not player:
            return

        slot_x = self.screen_w - 171 - (UPGRADE_SLOTS * (self.upgrade_slot_size + 5))
        slot_y = 10

        for i in range(UPGRADE_SLOTS):
            rect = pygame.Rect(slot_x + i * (self.upgrade_slot_size + 5),
                               slot_y, self.upgrade_slot_size, self.upgrade_slot_size)

            if i < len(player.active_upgrades):
                upgrade = player.active_upgrades[i]
                pygame.draw.rect(surface, upgrade.icon_color, rect, border_radius=4)
                pygame.draw.rect(surface, COLOR_UI_PANEL_BORDER, rect, 1, border_radius=4)

                up_icon = get_icon(getattr(upgrade, 'icon', 'sparkles'), 20, (20, 20, 20))
                if up_icon is not None:
                    surface.blit(up_icon, (rect.centerx - up_icon.get_width() // 2,
                                           rect.centery - up_icon.get_height() // 2))
                else:
                    text = self.font_small.render(upgrade.name[:4], True, (0, 0, 0))
                    surface.blit(text, (rect.x + 2, rect.y + 2))
            else:
                pygame.draw.rect(surface, (30, 35, 40), rect, border_radius=4)
                pygame.draw.rect(surface, COLOR_UI_PANEL_BORDER, rect, 1, border_radius=4)
                # Пустой слот — иконка «ждём улучшения»
                empty_icon = get_icon('sparkles', 16, COLOR_UI_TEXT_DIM)
                if empty_icon is not None:
                    surface.blit(empty_icon, (rect.centerx - empty_icon.get_width() // 2,
                                               rect.centery - empty_icon.get_height() // 2))

    def handle_click(self, pos, game_state, command_system):
        """Обработка клика по HUD."""
        x, y = pos

        # Вкладки строительства
        for i, rect in enumerate(self.tab_rects):
            if rect.collidepoint(x, y):
                self.current_tab = i
                return True

        # Кнопки действий
        for btn in self.action_buttons:
            if btn['rect'].collidepoint(x, y) and btn['enabled']:
                if 'building_class' in btn:
                    command_system.enter_build_mode(btn['building_class'])
                    return True
                elif 'unit_class' in btn and 'building' in btn:
                    game_state.issue_command({
                        'cmd': 'produce', 'building_id': btn['building'].id,
                        'unit': btn['unit_class'].__name__,
                    })
                    return True

        return False

    def resize(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.panel_width = (screen_w - 250) if screen_w >= 900 else max(350, screen_w - 30)
        self.panel_x = 230 if screen_w >= 900 else (screen_w - self.panel_width) // 2
        self.panel_y = screen_h - self.panel_height - 10
        self.panel_rect = pygame.Rect(
            self.panel_x, self.panel_y,
            self.panel_width, self.panel_height
        )
