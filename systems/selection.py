"""
botyaraRTS - systems/selection.py
Система выделения юнитов: рамка, клик, двойной клик, группы.
"""
import pygame
import time
from settings import *

def is_shift_held(keys=None):
    """Проверить, зажат ли Shift (через моды клавиатуры или массив клавиш)."""
    try:
        if pygame.key.get_mods() & pygame.KMOD_SHIFT:
            return True
    except Exception:
        pass
    if keys:
        try:
            return bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])
        except (IndexError, KeyError, TypeError):
            pass
    return False


class SelectionSystem:
    """Управление выделением юнитов и зданий."""

    def __init__(self):
        # Текущий выбор
        self.selected_entities = []

        # Рамка выделения
        self.is_dragging = False
        self.drag_start = None  # (screen_x, screen_y)
        self.drag_current = None
        self.min_drag_distance = 5

        # Двойной клик
        self.last_click_time = 0
        self.last_click_pos = None
        self.double_click_speed = 0.3

        # Режим Attack-Move (A-клик)
        self.attack_move_mode = False

        # Группы (Ctrl+1..9)
        self.groups = {}  # {1: [entity, ...], 2: [...], ...}
        self.last_group_press = {}  # {номер: время} для двойного нажатия

    def handle_mouse_down(self, pos, button, camera, game_state):
        """Обработка нажатия мыши."""
        if button == 3 and self.attack_move_mode:
            self.attack_move_mode = False
            return

        if button == 1:  # ЛКМ
            # Проверяем миникарту
            if hasattr(game_state, 'minimap') and game_state.minimap.is_point_on_minimap(*pos):
                return

            # Проверяем UI панель
            if hasattr(game_state, 'hud') and game_state.hud.is_point_on_panel(*pos):
                return

            self.is_dragging = True
            self.drag_start = pos
            self.drag_current = pos

    def handle_mouse_up(self, pos, button, camera, game_state, keys):
        """Обработка отпускания мыши."""
        if button == 1:  # ЛКМ
            if self.is_dragging:
                if self.drag_start and self._get_drag_distance() > self.min_drag_distance:
                    # Выделение рамкой
                    self._select_in_rect(camera, game_state, keys)
                else:
                    # Клик
                    self._handle_click(pos, camera, game_state, keys)

                self.is_dragging = False
                self.drag_start = None
                self.drag_current = None

        elif button == 3:  # ПКМ
            self.attack_move_mode = False
            self._handle_right_click(pos, camera, game_state, keys)

    def handle_mouse_move(self, pos):
        """Обновление позиции при перетаскивании."""
        if self.is_dragging:
            self.drag_current = pos

    def _get_drag_distance(self):
        """Расстояние перетаскивания."""
        if not self.drag_start or not self.drag_current:
            return 0
        dx = self.drag_current[0] - self.drag_start[0]
        dy = self.drag_current[1] - self.drag_start[1]
        return (dx * dx + dy * dy) ** 0.5

    def _handle_click(self, pos, camera, game_state, keys):
        """Обработка одиночного клика."""
        # Обработка клика в режиме Attack-Move (A-клик / Deny / Force Attack)
        if self.attack_move_mode:
            self.attack_move_mode = False
            world_x, world_y = camera.screen_to_world(*pos)
            target_entity = self._find_entity_at(world_x, world_y, game_state)

            own_units = [e for e in self.selected_entities
                         if e.is_unit and e.player_id == game_state.local_player_id]
            if not own_units:
                return
            unit_ids = [u.id for u in own_units]

            if target_entity:
                # Атака конкретной цели (вражеской ИЛИ СОЮЗНОЙ — Deny/Friendly Fire)
                game_state.issue_command({
                    'cmd': 'attack', 'unit_ids': unit_ids,
                    'target_id': target_entity.id,
                })
            else:
                # Attack-Move к точке на земле
                game_state.issue_command({
                    'cmd': 'move', 'unit_ids': unit_ids,
                    'x': world_x, 'y': world_y, 'attack_move': True,
                })
            return
        world_x, world_y = camera.screen_to_world(*pos)

        # Проверяем двойной клик
        current_time = time.time()
        is_double_click = False
        if self.last_click_pos:
            dx = pos[0] - self.last_click_pos[0]
            dy = pos[1] - self.last_click_pos[1]
            if (dx * dx + dy * dy) < 400 and \
               (current_time - self.last_click_time) < self.double_click_speed:
                is_double_click = True

        self.last_click_time = current_time
        self.last_click_pos = pos

        # Ищем объект под курсором
        clicked_entity = self._find_entity_at(world_x, world_y, game_state)

        if is_double_click and clicked_entity and clicked_entity.is_unit:
            # Двойной клик — выделить всех одинаковых юнитов на экране
            self._select_all_same_type(clicked_entity, camera, game_state)
            return

        # Shift — добавить/убрать из выделения
        shift_held = is_shift_held(keys)

        if clicked_entity:
            if shift_held:
                if clicked_entity in self.selected_entities:
                    self._deselect(clicked_entity)
                else:
                    # При зажатом Shift добавляем своего юнита в текущую группу
                    if clicked_entity.player_id == game_state.local_player_id:
                        # Если были выделены здания, очищаем их перед добавлением юнита
                        buildings_in_sel = [e for e in self.selected_entities if e.is_building]
                        for b in buildings_in_sel:
                            self._deselect(b)
                        self._add_to_selection(clicked_entity)
                    else:
                        self._select_single(clicked_entity)
            else:
                self._select_single(clicked_entity)
        else:
            if not shift_held:
                self.clear_selection()

    def _handle_right_click(self, pos, camera, game_state, keys):
        """ПКМ — контекстная команда."""
        if not self.selected_entities:
            return

        shift_held = is_shift_held(keys)
        world_x, world_y = camera.screen_to_world(*pos)
        target_entity = self._find_entity_at(world_x, world_y, game_state)

        # Проверяем только свои юниты и здания
        own_units = [e for e in self.selected_entities
                     if e.is_unit and e.player_id == game_state.local_player_id]
        own_buildings = [e for e in self.selected_entities
                         if e.is_building and e.player_id == game_state.local_player_id]

        # Rally point для зданий ставится ВСЕГДА при ПКМ по миру/минералам
        rally_ids = [b.id for b in own_buildings if b.can_produce]
        if rally_ids:
            game_state.issue_command({
                'cmd': 'rally', 'unit_ids': rally_ids,
                'x': world_x, 'y': world_y,
            })

        if target_entity:
            if target_entity.player_id != game_state.local_player_id:
                # Вражеский объект — атака
                if own_units:
                    game_state.issue_command({
                        'cmd': 'attack', 'unit_ids': [u.id for u in own_units],
                        'target_id': target_entity.id, 'shift': shift_held,
                    })
            else:
                # Свой объект — недостроенное здание: рабочие достраивают
                if target_entity.is_building and not target_entity.is_completed:
                    from entities.worker import Worker
                    worker_ids = [u.id for u in own_units if isinstance(u, Worker)]
                    if worker_ids:
                        game_state.issue_command({
                            'cmd': 'resume_build', 'unit_ids': worker_ids,
                            'target_id': target_entity.id, 'shift': shift_held,
                        })
        else:
            # Клик по земле или ресурсу
            tile_x = int(world_x // TILE_SIZE)
            tile_y = int(world_y // TILE_SIZE)
            tile = game_state.tilemap.get_tile(tile_x, tile_y)

            from core.tilemap import TILE_TITAN_ORE, TILE_PLASMA_GEYSER
            from entities.worker import Worker

            if tile in (TILE_TITAN_ORE, TILE_PLASMA_GEYSER):
                worker_ids = [u.id for u in own_units if isinstance(u, Worker)]
                other_ids = [u.id for u in own_units if not isinstance(u, Worker)]
                if worker_ids:
                    game_state.issue_command({
                        'cmd': 'harvest', 'unit_ids': worker_ids,
                        'tx': tile_x, 'ty': tile_y, 'shift': shift_held,
                    })
                if other_ids:
                    game_state.issue_command({
                        'cmd': 'move', 'unit_ids': other_ids,
                        'x': world_x, 'y': world_y, 'shift': shift_held,
                    })
            else:
                # Приказ движения
                if own_units:
                    game_state.issue_command({
                        'cmd': 'move', 'unit_ids': [u.id for u in own_units],
                        'x': world_x, 'y': world_y, 'shift': shift_held,
                    })
                    if hasattr(game_state, 'ping_system'):
                        game_state.ping_system.add_ping(world_x, world_y, 'move')

    def _select_in_rect(self, camera, game_state, keys):
        """Выделение рамкой."""
        if not self.drag_start or not self.drag_current:
            return

        # Экранные координаты рамки
        x1 = min(self.drag_start[0], self.drag_current[0])
        y1 = min(self.drag_start[1], self.drag_current[1])
        x2 = max(self.drag_start[0], self.drag_current[0])
        y2 = max(self.drag_start[1], self.drag_current[1])

        # Мировые координаты
        wx1, wy1 = camera.screen_to_world(x1, y1)
        wx2, wy2 = camera.screen_to_world(x2, y2)

        world_rect = pygame.Rect(wx1, wy1, wx2 - wx1, wy2 - wy1)

        shift_held = is_shift_held(keys)

        if not shift_held:
            self.clear_selection()

        # Ищем юнитов в рамке (только своих)
        if hasattr(game_state, 'spatial_hash'):
            entities = game_state.spatial_hash.query_rect(world_rect)
            for entity in entities:
                if entity.alive and entity.player_id == game_state.local_player_id:
                    if entity.is_unit:
                        self._add_to_selection(entity)

        # Если нет юнитов — выделяем здания
        if not self.selected_entities:
            if hasattr(game_state, 'spatial_hash'):
                entities = game_state.spatial_hash.query_rect(world_rect)
                for entity in entities:
                    if entity.alive and entity.is_building and \
                       entity.player_id == game_state.local_player_id:
                        self._add_to_selection(entity)

    def _select_all_same_type(self, reference, camera, game_state):
        """Выделить всех юнитов того же типа на экране."""
        self.clear_selection()
        visible_rect = camera.get_visible_rect()

        if hasattr(game_state, 'spatial_hash'):
            entities = game_state.spatial_hash.query_rect(visible_rect)
            for entity in entities:
                if entity.alive and entity.__class__ == reference.__class__ and \
                   entity.player_id == game_state.local_player_id:
                    self._add_to_selection(entity)

    def _find_entity_at(self, world_x, world_y, game_state):
        """Найти объект в точке."""
        if not hasattr(game_state, 'spatial_hash'):
            return None

        # Кандидаты в радиусе: клик по углу большого здания (HQ 3×3 тайла)
        # находится дальше radius+8 от его центра (~67px против 56px) —
        # раньше такие клики просто не выделяли здание.
        candidates = game_state.spatial_hash.query_radius(
            world_x, world_y, TILE_SIZE * 3)
        best = None
        best_dist = None
        for entity in candidates:
            if not entity.alive:
                continue
            if getattr(entity, 'is_building', False):
                # Попадание по прямоугольному футпринту (+8px запас)
                x0 = entity.x - entity.width // 2 - 8
                y0 = entity.y - entity.height // 2 - 8
                if x0 <= world_x <= x0 + entity.width + 16 and \
                        y0 <= world_y <= y0 + entity.height + 16:
                    dist = entity.distance_to_point(world_x, world_y)
                    if best_dist is None or dist < best_dist:
                        best, best_dist = entity, dist
            elif entity.distance_to_point(world_x, world_y) < entity.radius + 8:
                dist = entity.distance_to_point(world_x, world_y)
                if best_dist is None or dist < best_dist:
                    best, best_dist = entity, dist
        return best

    def _select_single(self, entity):
        """Выделить один объект."""
        self.clear_selection()
        self._add_to_selection(entity)

    def _add_to_selection(self, entity):
        """Добавить в выделение."""
        if entity not in self.selected_entities:
            entity.selected = True
            self.selected_entities.append(entity)

    def _deselect(self, entity):
        """Убрать из выделения."""
        entity.selected = False
        if entity in self.selected_entities:
            self.selected_entities.remove(entity)

    def clear_selection(self):
        """Очистить всё выделение."""
        for entity in self.selected_entities:
            entity.selected = False
        self.selected_entities.clear()

    def handle_group_key(self, number, keys):
        """Обработка горячих клавиш групп (Ctrl+1..9, 1..9)."""
        ctrl = keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]
        current_time = time.time()

        if ctrl:
            # Ctrl+N — сохранить группу
            if self.selected_entities:
                self.groups[number] = list(self.selected_entities)
        else:
            # N — вызвать группу
            if number in self.groups:
                # Убираем мёртвых
                self.groups[number] = [e for e in self.groups[number] if e.alive]

                if self.groups[number]:
                    self.clear_selection()
                    for entity in self.groups[number]:
                        self._add_to_selection(entity)

                    # Двойное нажатие — центрировать камеру
                    last_press = self.last_group_press.get(number, 0)
                    if current_time - last_press < 0.4:
                        return self._get_group_center(number)

                    self.last_group_press[number] = current_time

        return None

    def _get_group_center(self, number):
        """Центр группы для камеры."""
        group = self.groups.get(number, [])
        if not group:
            return None
        cx = sum(e.x for e in group) / len(group)
        cy = sum(e.y for e in group) / len(group)
        return (cx, cy)

    def render_selection_box(self, surface):
        """Отрисовка рамки выделения."""
        if not self.is_dragging or not self.drag_start or not self.drag_current:
            return
        if self._get_drag_distance() < self.min_drag_distance:
            return

        x1, y1 = self.drag_start
        x2, y2 = self.drag_current
        rect = pygame.Rect(
            min(x1, x2), min(y1, y2),
            abs(x2 - x1), abs(y2 - y1)
        )

        # Полупрозрачная заливка
        fill_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        fill_surface.fill((0, 255, 100, 30))
        surface.blit(fill_surface, rect.topleft)

        # Рамка
        pygame.draw.rect(surface, COLOR_SELECTION_BOX, rect, 1)

    def update(self):
        """Очистка мёртвых из выделения."""
        self.selected_entities = [e for e in self.selected_entities if e.alive]
