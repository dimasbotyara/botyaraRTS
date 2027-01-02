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
        self.panel_height = 200
        self.panel_width = max(520, min(680, screen_w - 440)) if screen_w >= 900 else max(350, screen_w - 240)
        self.panel_x = (screen_w - self.panel_width) // 2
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

        # Верхняя панель ресурсов
        self.resource_bar_height = 32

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
        """Верхняя панель ресурсов."""
        player = game_state.players.get(game_state.local_player_id)
        if not player:
            return

        bar = pygame.Surface((self.screen_w, self.resource_bar_height), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 180))
        surface.blit(bar, (0, 0))

        x = 20
        icon_size = 18

        # Титан
        titan_icon = get_icon('pickaxe', icon_size, COLOR_TITAN_ORE)
        titan_text = self.font_medium.render(
            t('hud.titan', amount=int(player.titan)), True, COLOR_TITAN_ORE
        )
        if titan_icon is not None:
            surface.blit(titan_icon, (x, self._row_icon_y(titan_icon, titan_text)))
            x += titan_icon.get_width() + 6
        surface.blit(titan_text, (x, 6))
        x += titan_text.get_width() + 24

        # Плазма
        plasma_icon = get_icon('zap', icon_size, COLOR_PLASMA_GEYSER)
        plasma_text = self.font_medium.render(
            t('hud.plasma', amount=int(player.plasma)), True, COLOR_PLASMA_GEYSER
        )
        if plasma_icon is not None:
            surface.blit(plasma_icon, (x, self._row_icon_y(plasma_icon, plasma_text)))
            x += plasma_icon.get_width() + 6
        surface.blit(plasma_text, (x, 6))
        x += plasma_text.get_width() + 24

        # Supply
        supply_color = COLOR_UI_TEXT if player.current_supply < player.max_supply else COLOR_UI_DANGER
        supply_icon = get_icon('users', icon_size, supply_color)
        supply_text = self.font_medium.render(
            f"{player.current_supply} / {player.max_supply} ({player.supply_cap})",
            True, supply_color
        )
        if supply_icon is not None:
            surface.blit(supply_icon, (x, self._row_icon_y(supply_icon, supply_text)))
            x += supply_icon.get_width() + 6
        surface.blit(supply_text, (x, 6))
        x += supply_text.get_width() + 24

        # Время игры
        game_time = int(game_state.game_time)
        minutes = game_time // 60
        seconds = game_time % 60
        time_icon = get_icon('clock', icon_size, COLOR_UI_TEXT_DIM)
        time_text = self.font_medium.render(
            f"{minutes:02d}:{seconds:02d}", True, COLOR_UI_TEXT_DIM
        )
        tw = time_text.get_width()
        if time_icon is not None:
            surface.blit(time_icon, (self.screen_w - tw - 20 - time_icon.get_width() - 6,
                                     self._row_icon_y(time_icon, time_text)))
        surface.blit(time_text, (self.screen_w - tw - 20, 6))

        # FPS
        fps_text = self.font_small.render(
            t('hud.fps', fps=int(game_state.clock.get_fps())), True, COLOR_UI_TEXT_DIM
        )
        surface.blit(fps_text, (self.screen_w - fps_text.get_width() - 20, 20))

    def _render_bottom_panel(self, surface, game_state, selected_entities):
        """Нижняя панель управления (красивая центрированная карточка)."""
        opacity = int(255 * game_settings.get('ui_opacity'))
        panel_bg = pygame.Surface((self.panel_width, self.panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_bg, (20, 25, 30, opacity), (0, 0, self.panel_width, self.panel_height), border_radius=12)
        pygame.draw.rect(panel_bg, COLOR_UI_PANEL_BORDER, (0, 0, self.panel_width, self.panel_height), 2, border_radius=12)
        surface.blit(panel_bg, (self.panel_x, self.panel_y))

        panel_y = self.panel_y + 12

        if not selected_entities:
            self.action_buttons = []
            self.tab_rects = []
            text = self.font_medium.render(t('hud.no_selection'), True, COLOR_UI_TEXT_DIM)
            surface.blit(text, (self.panel_x + self.panel_width // 2 - text.get_width() // 2, panel_y + 30))
        elif len(selected_entities) == 1:
            # Информация об одном юните/здании
            self._render_single_info(surface, selected_entities[0], panel_y, game_state)
        else:
            # Группа юнитов
            self._render_group_info(surface, selected_entities, panel_y)

    @staticmethod
    def _row_icon_y(icon, text_surf, text_y=6):
        """Y для иконки, выровненной по центру строки текста."""
        return text_y + (text_surf.get_height() - icon.get_height()) // 2

    def _draw_action_button(self, surface, rect, temp, icon_name, can_afford):
        """Кнопка здания/юнита: иконка по центру, имя сверху, цена снизу."""
        bg_color = temp.color if can_afford else (60, 60, 60)
        pygame.draw.rect(surface, bg_color, rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_UI_PANEL_BORDER, rect, 1, border_radius=6)

        display_name = t_building(temp.name) if getattr(temp, 'is_building', False) \
            else t_unit(temp.name)
        name_text = self.font_small.render(display_name[:7], True, COLOR_UI_TEXT)
        surface.blit(name_text, (rect.centerx - name_text.get_width() // 2, rect.y + 2))

        icon_color = COLOR_UI_TEXT if can_afford else (150, 150, 150)
        icon = get_icon(icon_name, 22, icon_color)
        if icon is not None:
            # Свободная зона между подписью сверху и ценой снизу
            top = rect.y + 2 + name_text.get_height()
            bottom = rect.bottom - 16
            mid = (top + bottom) // 2
            surface.blit(icon, (rect.centerx - icon.get_width() // 2,
                                mid - icon.get_height() // 2))

        # Цена: маленькая иконка титана + число в правом нижнем углу
        cost_text = self.font_small.render(f"{temp.cost_titan}", True, COLOR_TITAN_ORE)
        cost_icon = get_icon('pickaxe', 11, COLOR_TITAN_ORE)
        cx = rect.right - cost_text.get_width() - 4
        if cost_icon is not None:
            cx -= cost_icon.get_width() + 2
            surface.blit(cost_icon, (cx, rect.bottom - 15))
            cx += cost_icon.get_width() + 2
        surface.blit(cost_text, (cx, rect.bottom - 16))

    def _render_build_tabs(self, surface, game_state, panel_y, start_x=None):
        """Вкладки строительства."""
        if start_x is None:
            start_x = self.panel_x + 15
        self.tab_rects = []
        tab_x = start_x
        tab_width = 100
        tab_height = 26

        # Иконки категорий вкладок
        category_icons = {
            'economy': 'home',
            'production': 'swords',
            'research': 'flask-conical',
            'defense': 'shield',
        }

        for i, tab_name in enumerate(self.build_tabs):
            rect = pygame.Rect(tab_x + i * (tab_width + 4), panel_y, tab_width, tab_height)
            self.tab_rects.append(rect)

            active = (i == self.current_tab)
            color = COLOR_UI_ACCENT if active else COLOR_UI_PANEL
            pygame.draw.rect(surface, color, rect, border_radius=6)
            pygame.draw.rect(surface, COLOR_UI_PANEL_BORDER, rect, 1, border_radius=6)

            # Иконка категории + название
            cat = self.build_tab_keys[i] if i < len(self.build_tab_keys) else ''
            tab_icon = get_icon(category_icons.get(cat, 'layout'), 12,
                                COLOR_UI_TEXT if active else COLOR_UI_TEXT_DIM)
            text = self.font_small.render(tab_name, True, COLOR_UI_TEXT)
            tx = rect.x + 4
            if tab_icon is not None:
                surface.blit(tab_icon, (tx, rect.y + (tab_height - tab_icon.get_height()) // 2))
                tx += tab_icon.get_width() + 4
            surface.blit(text, (tx, rect.y + 5))

        # Кнопки зданий текущей вкладки
        self.action_buttons = []
        category = self.build_tab_keys[self.current_tab]
        buildings = ALL_BUILDINGS.get(category, [])

        btn_y = panel_y + 36
        btn_x = start_x

        player = game_state.players.get(game_state.local_player_id)

        for i, building_class in enumerate(buildings):
            temp = building_class(0, 0)
            rect = pygame.Rect(btn_x + i * (self.button_size + self.button_margin),
                               btn_y, self.button_size, self.button_size)

            can_afford = True
            if player:
                cost_mult = player.get_upgrade_bonus('building_cost', 1.0)
                can_afford = player.can_afford(
                    int(temp.cost_titan * cost_mult),
                    int(temp.cost_plasma * cost_mult)
                )

            icon_name = building_icon_name(temp)
            self._draw_action_button(surface, rect, temp, icon_name, can_afford)

            self.action_buttons.append({
                'rect': rect,
                'building_class': building_class,
                'icon': icon_name,
                'enabled': can_afford,
            })

    def _render_single_info(self, surface, entity, panel_y, game_state):
        """Информация об одном выделенном объекте."""
        x = self.panel_x + 15

        # Имя
        display_name = t_unit(entity.name) if entity.is_unit else t_building(entity.name)
        name_text = self.font_large.render(display_name, True, COLOR_UI_TEXT)
        surface.blit(name_text, (x, panel_y))

        # HP
        hp_text = self.font_medium.render(
            t('hud.hp', current=int(entity.hp), max=entity.max_hp), True, COLOR_HP_BAR_FULL
        )
        surface.blit(hp_text, (x, panel_y + 28))

        # Щит
        if entity.max_shield > 0:
            shield_text = self.font_medium.render(
                t('hud.shield', current=int(entity.shield), max=entity.max_shield), True, COLOR_SHIELD_BAR
            )
            surface.blit(shield_text, (x, panel_y + 48))

        # Статус стройки: призрак ждёт рабочего, дальше — проценты
        if entity.is_building and not entity.is_completed:
            if not getattr(entity, 'is_physical', True):
                status_key, status_color = 'hud.awaiting_worker', (110, 255, 150)
            else:
                pct = int(100 * entity.construction_progress / entity.build_time) \
                    if entity.build_time > 0 else 0
                status_text = self.font_small.render(
                    f"{t('hud.under_construction')} {pct}%", True, COLOR_UI_WARNING)
                surface.blit(status_text, (x, panel_y + 68))
                status_key = None
            if status_key:
                status_text = self.font_small.render(t(status_key), True, status_color)
                surface.blit(status_text, (x, panel_y + 68))

        # Для рабочего — отображаем кнопки строительства на панели справа
        if getattr(entity, 'can_build', False) or getattr(entity, 'name', '') == 'Worker':
            self._render_build_tabs(surface, game_state, panel_y, start_x=self.panel_x + 180)
            return

        # Для остальных юнитов — статы
        if entity.is_unit:
            stats_x = self.panel_x + 240
            dmg_text = self.font_small.render(
                t('hud.dmg_rng_spd', dmg=entity.attack_damage, rng=entity.attack_range, spd=int(entity.speed)),
                True, COLOR_UI_TEXT_DIM
            )
            surface.blit(dmg_text, (stats_x, panel_y + 5))

            stance_text = self.font_small.render(
                t('hud.stance', stance=t(f'stance.{entity.stance}')), True, COLOR_UI_TEXT_DIM
            )
            surface.blit(stance_text, (stats_x, panel_y + 25))

        # Для зданий — очередь производства
        if entity.is_building and entity.can_produce and entity.is_completed:
            self.action_buttons = []
            btn_x = self.panel_x + 240
            btn_y = panel_y + 5

            if hasattr(entity, 'get_producible_units'):
                for i, unit_class in enumerate(entity.get_producible_units()):
                    temp = unit_class(0, 0)
                    rect = pygame.Rect(
                        btn_x + i * (self.button_size + self.button_margin),
                        btn_y, self.button_size, self.button_size
                    )

                    player = game_state.players.get(game_state.local_player_id)
                    can_afford = True
                    if player:
                        can_afford = player.can_afford(temp.cost_titan, temp.cost_plasma)
                        can_afford = can_afford and (
                            player.current_supply + temp.supply_cost <= player.max_supply
                        )

                    icon_name = unit_icon_name(temp)
                    self._draw_action_button(surface, rect, temp, icon_name, can_afford)

                    self.action_buttons.append({
                        'rect': rect,
                        'unit_class': unit_class,
                        'building': entity,
                        'icon': icon_name,
                        'enabled': can_afford,
                    })

            # Показываем очередь производства
            queue_y = btn_y + self.button_size + 12
            queue_x = self.panel_x + 240
            for i, item in enumerate(entity.production_queue):
                unit_class = item['unit_class']
                build_time = item['build_time']
                elapsed = item['elapsed']
                temp = unit_class(0, 0)
                qr = pygame.Rect(queue_x + i * 32, queue_y, 28, 28)
                progress = elapsed / build_time if build_time > 0 else 0
                pygame.draw.rect(surface, (40, 40, 60), qr, border_radius=4)
                fill_h = int(28 * progress)
                if fill_h > 0:
                    pygame.draw.rect(surface, COLOR_UI_ACCENT,
                                     (qr.x, qr.bottom - fill_h, 28, fill_h), border_radius=4)
                pygame.draw.rect(surface, COLOR_UI_PANEL_BORDER, qr, 1, border_radius=4)
                # Иконка производимого юнита поверх прогресса
                q_icon = get_icon(unit_icon_name(temp), 15, COLOR_UI_TEXT)
                if q_icon is not None:
                    surface.blit(q_icon, (qr.centerx - q_icon.get_width() // 2,
                                          qr.centery - q_icon.get_height() // 2))

    def _render_group_info(self, surface, entities, panel_y):
        """Информация о группе юнитов."""
        type_counts = {}
        for entity in entities:
            name = entity.name
            if name not in type_counts:
                type_counts[name] = {
                    'count': 0,
                    'color': entity.color,
                    'icon': unit_icon_name(entity) if entity.is_unit
                    else building_icon_name(entity),
                }
            type_counts[name]['count'] += 1

        x = self.panel_x + 15
        y = panel_y

        header = self.font_medium.render(
            t('hud.selected', count=len(entities)), True, COLOR_UI_TEXT
        )
        surface.blit(header, (x, y))
        y += 24

        for name, data in type_counts.items():
            text = self.font_small.render(
                f"{name}: {data['count']}", True, COLOR_UI_TEXT_DIM
            )
            type_icon = get_icon(data.get('icon', 'layout'), 12, COLOR_UI_TEXT_DIM)
            if type_icon is not None:
                surface.blit(type_icon, (x, y + (text.get_height() - type_icon.get_height()) // 2))
            else:
                pygame.draw.rect(surface, data['color'], (x, y + 2, 10, 10))
            surface.blit(text, (x + 16, y))
            y += 18
            if y > self.panel_y + self.panel_height - 20:
                break

    def _render_upgrade_slots(self, surface, game_state):
        """Слоты активных улучшений."""
        player = game_state.players.get(game_state.local_player_id)
        if not player:
            return

        slot_x = self.screen_w - (UPGRADE_SLOTS * (self.upgrade_slot_size + 5)) - 10
        slot_y = self.resource_bar_height + 5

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
        self.panel_width = max(520, min(680, screen_w - 440)) if screen_w >= 900 else max(350, screen_w - 240)
        self.panel_x = (screen_w - self.panel_width) // 2
        self.panel_y = screen_h - self.panel_height - 10
        self.panel_rect = pygame.Rect(
            self.panel_x, self.panel_y,
            self.panel_width, self.panel_height
        )
