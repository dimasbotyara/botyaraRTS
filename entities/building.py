"""
botyaraRTS - entities/building.py
Базовый класс здания и все типы зданий.
"""
import pygame
import math
from entities.entity import Entity
from settings import *
from ui.icons import get_icon


class Building(Entity):
    """Базовый класс для всех зданий."""

    def __init__(self, x, y, player_id=0, size_tiles=2):
        super().__init__(x, y, player_id)
        self.is_building = True
        self.size_tiles = size_tiles
        self.width = size_tiles * TILE_SIZE
        self.height = size_tiles * TILE_SIZE
        self.radius = self.width // 2

        # Строительство
        self.is_completed = False
        self.construction_progress = 0
        self.build_time = 30.0  # секунд
        # Физическое присутствие в мире. Здания, созданные напрямую или
        # готовые на старте, — физические; «призрак» стройплощадки до
        # прихода рабочего (см. systems.commands.place_building_at) —
        # нет: он не блокирует тайлы, не даёт обзор и не получает урона.
        self.is_physical = True
        self.materialized = True
        self.tile_x = None
        self.tile_y = None
        self._blocked_tiles = []

        # Стоимость
        self.cost_titan = 100
        self.cost_plasma = 0

        # Supply (лимит населения)
        self.supply_provided = 0

        # Таймер Plasma Extractor (пассивная добыча у гейзера)
        self._extractor_timer = 0.0
        # Щит от Absolute Shield уже применён (для чистого снятия бонуса)
        self._abs_shield_applied = False

        # Производство юнитов. Очередь — словари с оплаченной ценой:
        # {'unit_class', 'build_time', 'elapsed', 'titan_cost',
        #  'plasma_cost', 'supply_cost'} — чтобы отмена возвращала именно
        # заплаченное (со скидкой Air Supremacy), а пересчёт supply
        # видел занятый лимит сразу, без создания временных юнитов.
        self.can_produce = False
        self.production_queue = []
        self.rally_point = None  # (world_x, world_y)
        self.max_queue = 5

        # Принимает ресурсы (HQ, склад)
        self.accepts_resources = False

        # Апгрейды
        self.upgrades = {}  # {'upgrade_name': level}
        self.available_upgrades = []

        # Оборона
        self.attack_damage = 0
        self.attack_range = 0
        self.attack_cooldown = 0
        self.attack_timer = 0
        self.attack_target = None

        # Визуал
        self.armor_type = 'structure'

        # Категория (для UI)
        self.category = 'economy'  # economy, production, research, defense

    def die(self, killer=None):
        """Смерть здания: статистика (в Entity) + Kamikaze Drones."""
        super().die(killer)
        gs = getattr(self, '_last_game_state', None)
        if gs is None or not hasattr(gs, 'players') \
                or not hasattr(gs, 'add_entity'):
            return
        player = gs.players.get(self.player_id)
        if player is not None and player.upgrade_bonuses.get('kamikaze_drones'):
            from entities.aircraft import ScoutDrone
            for i in range(3):
                drone = ScoutDrone(self.x + (i - 1) * TILE_SIZE,
                                   self.y + (i - 1) * TILE_SIZE,
                                   self.player_id)
                gs.add_entity(drone)

    def update(self, dt, game_state):
        """Обновление здания."""
        if not getattr(self, 'is_physical', True):
            # Стройплощадка-призрак: ничего не производит, не атакует
            # и не регенерирует щит, пока рабочий не материализует её.
            self._last_game_state = game_state
            return

        # Absolute Shield применяем ДО регена щита в Entity.update
        if self.name in ('Headquarters', 'Turret'):
            player = getattr(game_state, 'players', {}).get(self.player_id)
            has_abs = player is not None and bool(
                player.upgrade_bonuses.get('absolute_shield'))
            if has_abs:
                self.max_shield = 1000
                self.shield_regen = max(self.shield_regen, 1000.0 / 60.0)
                self._abs_shield_applied = True
            elif self._abs_shield_applied:
                self.max_shield = 0
                self.shield = 0
                self.shield_regen = 0.0
                self._abs_shield_applied = False

        super().update(dt, game_state)
        if not self.alive:
            return

        if not self.is_completed:
            return

        # Shield Generator: поле 192px даёт союзникам рядом щит до 100
        # (раньше щит был только у самого генератора, радиус не работал)
        if self.name == 'Shield Generator' and hasattr(game_state, 'spatial_hash'):
            for e in game_state.spatial_hash.query_radius(
                    self.x, self.y, getattr(self, 'shield_radius', 192)):
                if e is self or not e.alive or e.player_id != self.player_id:
                    continue
                # Только текущий щит: max_shield не трогаем, иначе бонус
                # становился бы постоянным после выхода из поля генератора
                if e.shield < 100:
                    e.shield = min(100, e.shield + 10 * dt)

        # Plasma Extractor: пассивная плазма, если стоит у гейзера
        if self.name == 'Plasma Extractor':
            self._extractor_timer += dt
            if self._extractor_timer >= 10.0:
                self._extractor_timer = 0.0
                tm = getattr(game_state, 'tilemap', None)
                player = getattr(game_state, 'players', {}).get(self.player_id)
                if tm is not None and player is not None:
                    btx, bty = tm.world_to_tile(self.x, self.y)
                    near = any((gx - btx) ** 2 + (gy - bty) ** 2 <= 16
                               for gx, gy in tm.plasma_geysers)
                    if near:
                        player.add_plasma(8)

        # Обновляем очередь производства
        if self.production_queue:
            self._update_production(dt, game_state)

        # Автоматическая атака (для турелей)
        if self.attack_damage > 0:
            self._update_auto_attack(dt, game_state)

    def _update_production(self, dt, game_state):
        """Обновление очереди производства."""
        if not self.production_queue:
            return

        item = self.production_queue[0]
        if isinstance(item, dict):
            unit_class, build_time = item['unit_class'], item['build_time']
            elapsed = item['elapsed']
        else:  # легаси-кортеж
            unit_class, build_time, elapsed = item

        # Улучшение Mobilization: казармы работают быстрее
        mult = 1.0
        player = getattr(game_state, 'players', {}).get(self.player_id)
        if player is not None and self.name == 'Barracks':
            mult = player.get_upgrade_bonus('barracks_speed', 1.0)
        elapsed += dt * mult
        if isinstance(item, dict):
            item['elapsed'] = elapsed
        else:
            self.production_queue[0] = (unit_class, build_time, elapsed)

        if elapsed >= build_time:
            self._spawn_unit(unit_class, game_state)
            # Улучшение Cloning: шанс второго юнита бесплатно
            clone_chance = player.upgrade_bonuses.get('clone_chance') \
                if player is not None else None
            rng = getattr(game_state, 'rng', None)
            if clone_chance and rng is not None and rng.random() < clone_chance:
                self._spawn_unit(unit_class, game_state)
            self.production_queue.pop(0)

    def _spawn_unit(self, unit_class, game_state):
        """Выпустить готового юнита."""
        # Точка спавна — свободная клетка рядом со зданием (не внутри footprint,
        # не на стене/воде/другом здании и не на занятой наземными юнитами клетке)
        is_flying = getattr(unit_class(0, 0), 'is_flying', False)  # probe: ID не тратится
        spawn_x, spawn_y = self._find_spawn_point(game_state, is_flying)

        unit = unit_class(spawn_x, spawn_y, self.player_id)

        # Улучшения владельца применяются к вновь произведённым юнитам
        player = getattr(game_state, 'players', {}).get(self.player_id)
        if player is not None:
            if unit.unit_type == 'infantry':
                unit.speed = unit.speed * player.get_upgrade_bonus(
                    'infantry_speed', 1.0)
                hp_mult = player.get_upgrade_bonus('infantry_hp', 1.0)
                if hp_mult != 1.0:
                    unit.max_hp = int(unit.max_hp * hp_mult)
                    unit.hp = unit.max_hp
            elif unit.unit_type == 'vehicle':
                unit.attack_range = int(unit.attack_range * player.get_upgrade_bonus(
                    'vehicle_range', 1.0))
            if getattr(unit, 'is_flying', False):
                unit.speed = unit.speed * player.get_upgrade_bonus(
                    'air_speed', 1.0)
            overclock = player.upgrade_bonuses.get('overclock_speed')
            if overclock and getattr(unit, 'attack_cooldown', 0) > 0:
                unit.attack_cooldown = unit.attack_cooldown / overclock
            player.units_produced += 1

        if hasattr(game_state, 'add_entity'):
            game_state.add_entity(unit)

        # Отправляем к rally point (если на ресурсе — рабочий сразу начинает добычу)
        if self.rally_point:
            rx, ry = self.rally_point
            tile_x = int(rx // TILE_SIZE)
            tile_y = int(ry // TILE_SIZE)
            tile = game_state.tilemap.get_tile(tile_x, tile_y)

            from core.tilemap import TILE_TITAN_ORE, TILE_PLASMA_GEYSER
            from entities.worker import Worker

            if tile in (TILE_TITAN_ORE, TILE_PLASMA_GEYSER) and isinstance(unit, Worker):
                unit.command_harvest(tile_x, tile_y)
            else:
                unit.move_to_point(rx, ry, game_state.tilemap)

    def _find_spawn_point(self, game_state, is_flying, max_ring=8):
        """Детерминированный поиск клетки для выхода юнита из здания.

        Раньше точка была self.x + width//2 + TILE: для 3-клеточных зданий
        (Штаб, Завод) она лежала ВНУТРИ footprint, и юнит рождался в стене здания.
        Клетки перебираются кольцами вокруг footprint (ближайшие первыми), внутри кольца —
        по близости к точке сбора (rally) или к восточному краю.
        """
        tm = getattr(game_state, 'tilemap', None)
        if tm is None:
            return self.x + self.width // 2 + TILE_SIZE, self.y

        size = self.size_tiles
        tx0 = int(self.x // TILE_SIZE)
        ty0 = int(self.y // TILE_SIZE)
        fx1, fy1 = tx0 + size - 1, ty0 + size - 1

        if self.rally_point:
            gx, gy = int(self.rally_point[0] // TILE_SIZE), int(self.rally_point[1] // TILE_SIZE)
        else:
            gx, gy = fx1 + 1, ty0 + size // 2  # восточный край, как раньше

        sh = getattr(game_state, 'spatial_hash', None)

        def ring_of(x, y):
            dx = max(tx0 - x, 0, x - fx1)
            dy = max(ty0 - y, 0, y - fy1)
            return max(dx, dy)

        candidates = []
        for y in range(ty0 - max_ring, fy1 + max_ring + 1):
            for x in range(tx0 - max_ring, fx1 + max_ring + 1):
                ring = ring_of(x, y)
                if ring == 0:  # сам footprint
                    continue
                d2 = (x - gx) ** 2 + (y - gy) ** 2
                candidates.append((ring, d2, y, x))
        candidates.sort()

        def occupied(cx, cy):
            if sh is None:
                return False
            for e in sh.query_radius(cx, cy, TILE_SIZE // 2):
                if e.alive and e.is_unit and not e.is_flying:
                    return True
            return False

        def valid(x, y):
            if not (0 <= x < tm.width and 0 <= y < tm.height):
                return False
            if is_flying:
                return True  # авиация летает над любой клеткой в пределах карты
            if not tm.is_walkable(x, y):
                return False
            return not occupied(x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2)

        for _ring, _d2, y, x in candidates:
            if valid(x, y):
                return x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2

        # Некуда выйти (здание заперто) — ставим на восточный край, юнит раздвинется сам
        x = min(max(gx, 0), max(tm.width - 1, 0))
        y = min(max(gy, 0), max(tm.height - 1, 0))
        return x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2

    def _update_auto_attack(self, dt, game_state):
        """Автоматическая стрельба (турели)."""
        if self.attack_timer > 0:
            self.attack_timer -= dt
            return

        if not hasattr(game_state, 'spatial_hash'):
            return

        # Ищем врага
        def is_target(e):
            return e.alive and e.is_enemy(self) \
                and getattr(e, 'is_physical', True) \
                and not (e.is_cloaked and not self.is_detector)

        target = game_state.spatial_hash.query_nearest(
            self.x, self.y, self.attack_range, filter_fn=is_target
        )

        if target:
            target.take_damage(self.attack_damage, 'normal', attacker=self)
            self.attack_timer = self.attack_cooldown
            if hasattr(game_state, 'add_projectile'):
                game_state.add_projectile(self.x, self.y, target.x, target.y,
                                          PLAYER_COLORS[self.player_id % len(PLAYER_COLORS)])

    def queue_unit(self, unit_class, game_state):
        """Добавить юнита в очередь производства."""
        if not self.can_produce or not self.is_completed:
            return False
        if len(self.production_queue) >= self.max_queue:
            return False

        # Проверяем ресурсы
        player = game_state.players.get(self.player_id)
        if not player:
            return False

        temp_unit = unit_class(0, 0)
        titan_cost = temp_unit.cost_titan
        plasma_cost = temp_unit.cost_plasma
        # Улучшение Air Supremacy: авиация дешевле (и отмена вернёт
        # именно заплаченное — цена лежит в записи очереди)
        if getattr(temp_unit, 'is_flying', False):
            air_mult = player.upgrade_bonuses.get('air_cost')
            if air_mult:
                titan_cost = int(titan_cost * air_mult)
                plasma_cost = int(plasma_cost * air_mult)

        if player.titan < titan_cost or player.plasma < plasma_cost:
            return False
        if player.current_supply + temp_unit.supply_cost > player.max_supply:
            return False

        # Списываем ресурсы
        player.titan -= titan_cost
        player.plasma -= plasma_cost
        player.current_supply += temp_unit.supply_cost

        self.production_queue.append({
            'unit_class': unit_class,
            'build_time': temp_unit.build_time,
            'elapsed': 0,
            'titan_cost': titan_cost,
            'plasma_cost': plasma_cost,
            'supply_cost': temp_unit.supply_cost,
        })
        return True

    def cancel_production(self, index=None, game_state=None):
        """Отменить производство с возвратом ресурсов (если есть game_state)."""
        if not self.production_queue:
            return

        idx = index if index is not None else len(self.production_queue) - 1
        if 0 <= idx < len(self.production_queue):
            item = self.production_queue.pop(idx)
            if game_state is not None:
                player = game_state.players.get(self.player_id)
                if player:
                    if isinstance(item, dict):
                        player.titan += item.get('titan_cost', 0)
                        player.plasma += item.get('plasma_cost', 0)
                        supply_cost = item.get('supply_cost', 0)
                    else:  # легаси-кортеж
                        temp = item[0](0, 0)
                        player.titan += temp.cost_titan
                        player.plasma += temp.cost_plasma
                        supply_cost = temp.supply_cost
                    player.current_supply = max(
                        0, player.current_supply - supply_cost)

    def materialize(self, game_state=None):
        """Материализовать стройплощадку: здание появляется в мире.

        Вызывается рабочим, когда он дошёл до точки стройки. С этого
        момента футпринт блокирует тайлы, здание видно/атакуется и
        начинает получать прогресс стройки. Юниты, случайно оказавшиеся
        внутри футпринта, выталкиваются на ближайшую свободную клетку
        по периметру (иначе A* не сможет вывести их из заблокированных
        тайлов).
        """
        if getattr(self, 'is_physical', True) and getattr(self, 'materialized', True):
            return True

        self.is_physical = True
        self.materialized = True
        if self.construction_progress <= 0:
            self.hp = max(1, int(self.max_hp * 0.1))

        gs = game_state or getattr(self, '_last_game_state', None)
        if gs is None:
            return True

        if self.tile_x is None:
            self.tile_x = int((self.x - self.width // 2) // TILE_SIZE)
        if self.tile_y is None:
            self.tile_y = int((self.y - self.height // 2) // TILE_SIZE)

        if hasattr(gs, '_register_building_tiles'):
            gs._register_building_tiles(self)

        tilemap = getattr(gs, 'tilemap', None)
        if tilemap is None or not hasattr(gs, 'units'):
            return True

        if hasattr(gs, '_building_footprint_tiles'):
            footprint = set(gs._building_footprint_tiles(self))
        else:
            footprint = {(self.tile_x + dx, self.tile_y + dy)
                         for dx in range(self.size_tiles)
                         for dy in range(self.size_tiles)}
        if not footprint:
            return True
        tx0 = min(t[0] for t in footprint)
        ty0 = min(t[1] for t in footprint)
        tx1 = max(t[0] for t in footprint)
        ty1 = max(t[1] for t in footprint)
        perimeter = [(tx, ty)
                     for tx in range(tx0 - 1, tx1 + 2)
                     for ty in range(ty0 - 1, ty1 + 2)
                     if not (tx0 <= tx <= tx1 and ty0 <= ty <= ty1)]

        left = self.x - self.width // 2
        top = self.y - self.height // 2
        for unit in list(gs.units):
            if not unit.alive or getattr(unit, 'is_flying', False):
                continue
            if not (left <= unit.x < left + self.width
                    and top <= unit.y < top + self.height):
                continue
            candidates = sorted(
                perimeter,
                key=lambda t: ((t[0] * TILE_SIZE + TILE_SIZE // 2 - unit.x) ** 2
                               + (t[1] * TILE_SIZE + TILE_SIZE // 2 - unit.y) ** 2))
            for tx, ty in candidates:
                if tilemap.is_walkable(tx, ty):
                    unit.x = tx * TILE_SIZE + TILE_SIZE // 2
                    unit.y = ty * TILE_SIZE + TILE_SIZE // 2
                    unit._nav_path = []
                    unit._nav_target = None
                    if getattr(unit, 'state', None) == 'MOVE':
                        unit.path = []
                        unit.state = 'IDLE'
                    break
        return True

    def complete_construction(self):
        """Завершить строительство."""
        self.materialize(getattr(self, '_last_game_state', None))
        self.is_completed = True
        self.hp = self.max_hp

    def set_rally_point(self, world_x, world_y):
        """Установить точку сбора."""
        self.rally_point = (world_x, world_y)

    def render(self, surface, camera):
        """Отрисовка здания."""
        if not self.visible:
            return

        screen_rect = self.get_screen_rect(camera)

        if screen_rect.right < 0 or screen_rect.left > camera.screen_w or \
           screen_rect.bottom < 0 or screen_rect.top > camera.screen_h:
            return

        player_color = PLAYER_COLORS[self.player_id % len(PLAYER_COLORS)]

        if not getattr(self, 'is_physical', True):
            # Призрак стройплощадки: зелёная полупрозрачная проекция
            # будущего здания (основной рендер — BuildingRenderer,
            # этот fallback нужен для прямых вызовов render()).
            ghost = pygame.Surface((screen_rect.width, screen_rect.height),
                                   pygame.SRCALPHA)
            ghost.fill((40, 220, 90, 70))
            pygame.draw.rect(ghost, (*self.color, 120),
                             pygame.Rect(3, 3, max(1, screen_rect.width - 6),
                                         max(1, screen_rect.height - 6)))
            pygame.draw.rect(ghost, (110, 255, 150),
                             ghost.get_rect(), 2)
            surface.blit(ghost, screen_rect.topleft)
        elif not self.is_completed:
            # Недостроенное здание — полупрозрачное с прогрессом
            progress = self.construction_progress / self.build_time if self.build_time > 0 else 0
            built_height = int(screen_rect.height * progress)
            # Каркас
            pygame.draw.rect(surface, (60, 60, 60), screen_rect, 2)
            # Прогресс заполнения
            if built_height > 0:
                fill_rect = pygame.Rect(
                    screen_rect.x,
                    screen_rect.bottom - built_height,
                    screen_rect.width,
                    built_height
                )
                dim_color = tuple(c // 2 for c in player_color)
                pygame.draw.rect(surface, dim_color, fill_rect)
            # Процент
            font = pygame.font.Font(None, max(14, int(16 * camera.zoom)))
            text = font.render(f"{int(progress * 100)}%", True, COLOR_UI_TEXT)
            surface.blit(text, (screen_rect.centerx - text.get_width() // 2,
                                screen_rect.centery - text.get_height() // 2))
        else:
            # Готовое здание
            pygame.draw.rect(surface, player_color, screen_rect)
            inner = screen_rect.inflate(-4, -4)
            pygame.draw.rect(surface, self.color, inner)

            # Иконка категории на готовом здании
            icon_map = {
                'economy': 'home',
                'production': 'swords',
                'research': 'flask-conical',
                'defense': 'shield',
            }
            cat_icon = get_icon(icon_map.get(self.category, 'layout'),
                                max(8, int(10 * camera.zoom)), (230, 235, 240))
            if cat_icon is not None:
                surface.blit(cat_icon, (screen_rect.centerx - cat_icon.get_width() // 2,
                                        screen_rect.bottom - cat_icon.get_height() - 2))

        # Рамка выделения
        if self.selected:
            sel_rect = screen_rect.inflate(6, 6)
            pygame.draw.rect(surface, COLOR_SELECTION_BOX, sel_rect, 2)

            # Rally point
            if self.rally_point and self.can_produce:
                rpx, rpy = camera.world_to_screen(*self.rally_point)
                pygame.draw.line(surface, (0, 255, 0),
                                 (screen_rect.centerx, screen_rect.centery),
                                 (int(rpx), int(rpy)), 1)
                pygame.draw.circle(surface, (0, 255, 0), (int(rpx), int(rpy)), 4, 1)

    def render_production_bar(self, surface, camera):
        """Отрисовка полоски производства."""
        if not self.production_queue or not self.is_completed:
            return

        screen_rect = self.get_screen_rect(camera)
        bar_width = screen_rect.width
        bar_height = max(3, int(4 * camera.zoom))
        bar_x = screen_rect.x
        bar_y = screen_rect.bottom + 2

        # Фон
        pygame.draw.rect(surface, (30, 30, 60), (bar_x, bar_y, bar_width, bar_height))

        # Прогресс
        _item = self.production_queue[0]
        if isinstance(_item, dict):
            build_time, elapsed = _item['build_time'], _item['elapsed']
        else:
            _cls, build_time, elapsed = _item
        progress = elapsed / build_time if build_time > 0 else 0
        prog_width = int(bar_width * progress)
        if prog_width > 0:
            pygame.draw.rect(surface, COLOR_UI_ACCENT, (bar_x, bar_y, prog_width, bar_height))


# =============================================================================
# Конкретные здания
# =============================================================================

class Headquarters(Building):
    """Главный командный центр."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=3)
        self.name = "Headquarters"
        self.color = (80, 90, 110)
        self.category = 'economy'

        self.max_hp = 1500
        self.hp = 1500
        self.vision_range = 18
        self.build_time = 60
        self.cost_titan = 400

        self.accepts_resources = True
        self.can_produce = True
        self.supply_provided = 15

        self.available_upgrades = ['orbital_scan', 'bunker_turret']

    def get_producible_units(self):
        from entities.worker import Worker
        return [Worker]


class SupplyDepot(Building):
    """Жилой блок — увеличивает лимит населения."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Supply Depot"
        self.color = (100, 110, 90)
        self.category = 'economy'

        self.max_hp = 400
        self.hp = 400
        self.vision_range = 3
        self.build_time = 20
        self.cost_titan = 100

        self.supply_provided = 10


class Refinery(Building):
    """Склад ресурсов для дальних месторождений."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Refinery"
        self.color = (130, 120, 80)
        self.category = 'economy'

        self.max_hp = 500
        self.hp = 500
        self.vision_range = 4
        self.build_time = 25
        self.cost_titan = 150

        self.accepts_resources = True


class PlasmaExtractor(Building):
    """Экстрактор плазмы — строится на гейзере."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Plasma Extractor"
        self.color = (60, 120, 180)
        self.category = 'economy'

        self.max_hp = 600
        self.hp = 600
        self.vision_range = 3
        self.build_time = 30
        self.cost_titan = 200


class TradingPost(Building):
    """Торговый пост — обмен ресурсов."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Trading Post"
        self.color = (150, 130, 70)
        self.category = 'economy'

        self.max_hp = 350
        self.hp = 350
        self.vision_range = 3
        self.build_time = 20
        self.cost_titan = 150

        self.exchange_rate = 3  # 3 титана = 1 плазма


class Barracks(Building):
    """Казармы — пехота."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Barracks"
        self.color = (140, 110, 90)
        self.category = 'production'

        self.max_hp = 800
        self.hp = 800
        self.vision_range = 5
        self.build_time = 35
        self.cost_titan = 200

        self.can_produce = True

    def get_producible_units(self):
        from entities.infantry import Scout, Trooper, Sniper, RocketSoldier, Medic, ExoSoldier
        return [Scout, Trooper, Sniper, RocketSoldier, Medic, ExoSoldier]


class Factory(Building):
    """Завод — наземная техника."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=3)
        self.name = "Factory"
        self.color = (110, 110, 100)
        self.category = 'production'

        self.max_hp = 1200
        self.hp = 1200
        self.vision_range = 5
        self.build_time = 45
        self.cost_titan = 300
        self.cost_plasma = 50

        self.can_produce = True

    def get_producible_units(self):
        from entities.vehicles import Buggy, Tank, Flamethrower, SiegeTank, MobileAA, MechWalker
        return [Buggy, Tank, Flamethrower, SiegeTank, MobileAA, MechWalker]


class Starport(Building):
    """Космопорт — авиация."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=3)
        self.name = "Starport"
        self.color = (100, 120, 150)
        self.category = 'production'

        self.max_hp = 1000
        self.hp = 1000
        self.vision_range = 6
        self.build_time = 50
        self.cost_titan = 350
        self.cost_plasma = 100

        self.can_produce = True

    def get_producible_units(self):
        from entities.aircraft import ScoutDrone, AttackHelicopter, Fighter, Bomber, Transport
        return [ScoutDrone, AttackHelicopter, Fighter, Bomber, Transport]


class SpecOpsLab(Building):
    """Лаборатория спецопераций."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Spec Ops Lab"
        self.color = (90, 70, 120)
        self.category = 'production'

        self.max_hp = 700
        self.hp = 700
        self.vision_range = 5
        self.build_time = 40
        self.cost_titan = 250
        self.cost_plasma = 100

        self.can_produce = True

    def get_producible_units(self):
        from entities.special_units import Saboteur, PsiUnit, MineDrone, SuperUnit
        return [Saboteur, PsiUnit, MineDrone, SuperUnit]


class Turret(Building):
    """Сторожевая вышка — базовая защита."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=1)
        self.name = "Turret"
        self.color = (140, 140, 120)
        self.category = 'defense'

        self.max_hp = 300
        self.hp = 300
        self.vision_range = 7
        self.build_time = 15
        self.cost_titan = 100

        self.attack_damage = 15
        self.attack_range = 192
        self.attack_cooldown = 1.0


class SAMSite(Building):
    """ПВО — только по воздуху."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=1)
        self.name = "SAM Site"
        self.color = (120, 150, 170)
        self.category = 'defense'

        self.max_hp = 250
        self.hp = 250
        self.vision_range = 9
        self.build_time = 20
        self.cost_titan = 120

        self.attack_damage = 30
        self.attack_range = 256
        self.attack_cooldown = 1.5
        self.is_detector = True

    def _update_auto_attack(self, dt, game_state):
        """Только по воздушным целям."""
        if self.attack_timer > 0:
            self.attack_timer -= dt
            return

        if not hasattr(game_state, 'spatial_hash'):
            return

        def is_air_target(e):
            return e.alive and e.is_flying and e.is_enemy(self) \
                and getattr(e, 'is_physical', True)

        target = game_state.spatial_hash.query_nearest(
            self.x, self.y, self.attack_range, filter_fn=is_air_target
        )

        if target:
            target.take_damage(self.attack_damage, 'explosive', attacker=self)
            self.attack_timer = self.attack_cooldown


class Wall(Building):
    """Стена / Баррикада."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=1)
        self.name = "Wall"
        self.color = (100, 100, 100)
        self.category = 'defense'

        self.max_hp = 500
        self.hp = 500
        self.vision_range = 1
        self.build_time = 5
        self.cost_titan = 25


class ArtilleryBunker(Building):
    """Артиллерийский бункер — дальнобойная защита."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Artillery Bunker"
        self.color = (110, 90, 80)
        self.category = 'defense'

        self.max_hp = 600
        self.hp = 600
        self.vision_range = 5
        self.build_time = 35
        self.cost_titan = 250
        self.cost_plasma = 50

        self.attack_damage = 40
        self.attack_range = 384
        self.attack_cooldown = 3.0


class ShieldGenerator(Building):
    """Генератор силового поля."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Shield Generator"
        self.color = (70, 100, 180)
        self.category = 'defense'

        self.max_hp = 500
        self.hp = 500
        self.max_shield = 1000
        self.shield = 1000
        self.shield_regen = 10.0
        self.vision_range = 4
        self.build_time = 40
        self.cost_titan = 200
        self.cost_plasma = 100

        self.shield_radius = 192  # пикселей


class Armory(Building):
    """Арсенал — апгрейды урона и брони пехоты."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Armory"
        self.color = (150, 130, 100)
        self.category = 'research'

        self.max_hp = 600
        self.hp = 600
        self.vision_range = 3
        self.build_time = 30
        self.cost_titan = 200
        self.cost_plasma = 50


class EngineeringBay(Building):
    """Кузница техники — апгрейды для техники."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id, size_tiles=2)
        self.name = "Engineering Bay"
        self.color = (130, 140, 110)
        self.category = 'research'

        self.max_hp = 600
        self.hp = 600
        self.vision_range = 3
        self.build_time = 30
        self.cost_titan = 200
        self.cost_plasma = 75


# Словарь всех зданий для удобства
ALL_BUILDINGS = {
    'economy': [Headquarters, SupplyDepot, Refinery, PlasmaExtractor, TradingPost],
    'production': [Barracks, Factory, Starport, SpecOpsLab],
    'research': [Armory, EngineeringBay],
    'defense': [Turret, SAMSite, Wall, ArtilleryBunker, ShieldGenerator],
}
