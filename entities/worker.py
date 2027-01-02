"""
botyaraRTS - entities/worker.py
Рабочий: добыча ресурсов, строительство.
"""
import math
from entities.unit import Unit
from core.pathfinding import find_path
from settings import *


def _building_footprint_bounds(building):
    """Тайловые границы футпринта здания: (tx0, ty0, tx1, ty1)."""
    x0 = building.x - building.width // 2
    y0 = building.y - building.height // 2
    tx0 = int(x0 // TILE_SIZE)
    ty0 = int(y0 // TILE_SIZE)
    tx1 = int((x0 + building.width - 1) // TILE_SIZE)
    ty1 = int((y0 + building.height - 1) // TILE_SIZE)
    return tx0, ty0, tx1, ty1


def building_perimeter_tiles(building):
    """Клетки кольца вплотную вокруг футпринта здания."""
    tx0, ty0, tx1, ty1 = _building_footprint_bounds(building)
    return [(tx, ty)
            for tx in range(tx0 - 1, tx1 + 2)
            for ty in range(ty0 - 1, ty1 + 2)
            if not (tx0 <= tx <= tx1 and ty0 <= ty <= ty1)]


def find_build_stand_point(worker, building, tilemap, game_state=None,
                           require_path=False):
    """Точка, откуда рабочий строит здание: клетка по периметру.

    Раньше рабочий шёл в ЦЕНТР здания. Для 2x2/3x3 центр — тайл самого
    здания (blocked после регистрации), A* подменял цель ближайшим
    проходимым тайлом (северо-западным углом), и рабочий вечно
    дёргался между углом и центром, не доходя до порога <2 тайлов —
    здания 3x3 вообще не строились, кроме «магических» точек.
    Теперь цель — ближайшая достижимая клетка по периметру футпринта:
    она всегда проходима и A* ведёт к ней точно.
    """
    candidates = []
    for tx, ty in building_perimeter_tiles(building):
        if not tilemap.is_walkable(tx, ty):
            continue
        wx = tx * TILE_SIZE + TILE_SIZE // 2
        wy = ty * TILE_SIZE + TILE_SIZE // 2
        # Клетка не должна лежать внутри футпринта другого здания
        # (призраки ещё не в blocked_tiles — проверяем прямоугольники)
        if game_state is not None and hasattr(game_state, 'buildings'):
            occupied = False
            for other in game_state.buildings:
                if other is building or not other.alive:
                    continue
                if (other.x - other.width // 2 <= wx < other.x + other.width // 2
                        and other.y - other.height // 2 <= wy < other.y + other.height // 2):
                    occupied = True
                    break
            if occupied:
                continue
        candidates.append((wx, wy))

    if not candidates:
        return None

    candidates.sort(key=lambda p: (p[0] - worker.x) ** 2 + (p[1] - worker.y) ** 2)

    if require_path:
        start_tx, start_ty = worker.get_tile_pos()
        if not tilemap.is_walkable(start_tx, start_ty):
            # Рабочий сам стоит на непроходимой клетке (например, внутри
            # только что материализованного футпринта) — ближайшая
            # периметр-клетка лучше, чем отказ: _move_along_path выведет
            return candidates[0]
        # find_path сам подменяет недостижимую цель ближайшей проходимой,
        # поэтому проверяем, что путь дошёл именно до клетки-кандидата
        for wx, wy in candidates:
            path = find_path(tilemap, start_tx, start_ty,
                             int(wx // TILE_SIZE), int(wy // TILE_SIZE))
            if path and path[-1] == (int(wx // TILE_SIZE), int(wy // TILE_SIZE)):
                return (wx, wy)
        return None

    # Обычный режим: A* по ходу движения сам найдёт путь к ближайшей
    # периметр-клетке; для недостижимых целей Unit._move_along_path
    # теперь честно возвращает True в конечной проходимой точке.
    return candidates[0]


class Worker(Unit):
    """Рабочий юнит — основа экономики."""

    def __init__(self, x, y, player_id=0):
        super().__init__(x, y, player_id)

        self.name = "Worker"
        self.color = (180, 160, 100)
        self.unit_type = 'infantry'

        # Статы
        self.max_hp = 60
        self.hp = 60
        self.speed = 70
        self.attack_damage = 5
        self.attack_range = 32
        self.attack_cooldown = 1.5
        self.armor_type = 'light'
        self.damage_type = 'normal'
        self.vision_range = 5

        # Стоимость
        self.cost_titan = 50
        self.cost_plasma = 0
        self.build_time = 12.0
        self.supply_cost = 1

        # Добыча
        self.harvest_state = 'IDLE'  # IDLE, GOING_TO_RESOURCE, HARVESTING, RETURNING
        self.carrying_resource = None  # 'titan' или 'plasma'
        self.carrying_amount = 0
        self.max_carry = WORKER_HARVEST_AMOUNT
        self.harvest_timer = 0
        self.harvest_target = None  # (tile_x, tile_y) ресурса
        self.return_target = None   # (world_x, world_y) точки сдачи у HQ/склада
        self.return_building = None  # само здание сдачи (для маркера пути)

        # Строительство
        self.building_state = 'IDLE'  # IDLE, GOING_TO_BUILD, BUILDING
        self.build_target = None  # объект здания в процессе стройки
        self.build_speed = WORKER_BUILD_SPEED
        # Кэшированная точка стройки по периметру (мировые корды + id цели)
        self._build_stand_point = None
        self._build_stand_id = None

        # Пассивка: Задруга (Ganging Up)
        self.gang_bonus = 0  # рассчитывается динамически

    def update(self, dt, game_state):
        """Обновление рабочего."""
        if not self.alive:
            super().update(dt, game_state)
            return

        # Обновляем бонус «задруги»
        self._update_gang_bonus(game_state)

        # Если мы в режиме добычи
        # В этих режимах super().update() не вызывается (FSM юнита не нужен),
        # поэтому эффекты и регенерацию тикаем явно — иначе горение, замедление,
        # реген и щит у работников «замирали» на время добычи/стройки.
        if self.harvest_state != 'IDLE':
            self._regen_shield(dt)
            self._tick_effects(dt, game_state)
            if self.alive:
                self._update_harvest(dt, game_state)
            return

        # Если мы в режиме строительства
        if self.building_state != 'IDLE':
            self._regen_shield(dt)
            self._tick_effects(dt, game_state)
            if self.alive:
                self._update_building(dt, game_state)
            return

        # Страховка: рабочий стал IDLE с непустой Shift-очередью
        # (стройка завершилась, ресурс выработан...) — выполняем
        # следующий приказ, а не стоим с забытой очередью
        if self.state == 'IDLE' and getattr(self, 'command_queue', None):
            self._execute_next_queued_command()

        # Иначе — обычное поведение юнита
        super().update(dt, game_state)

    def _update_gang_bonus(self, game_state):
        """Пассивка: +5% скорость за каждого рабочего рядом (до +30%)."""
        if not hasattr(game_state, 'spatial_hash'):
            return

        nearby = game_state.spatial_hash.query_radius(self.x, self.y, 96)
        worker_count = sum(
            1 for e in nearby
            if isinstance(e, Worker) and e.alive and e.player_id == self.player_id
            and e.id != self.id
        )
        self.gang_bonus = min(0.30, worker_count * 0.05)

    def _find_nearest_drop_off(self, game_state):
        """Найти ближайшее здание для сдачи ресурсов.

        Возвращает точку по периметру здания, а не его центр: центр —
        тайл самого здания (blocked), A* подменяет его ближайшей
        проходимой клеткой, и маркер пути указывал в левый верхний
        угол штаба вместо самого штаба. Заодно запоминает здание
        (return_building) — под ним рисуется зелёный круг назначения.
        """
        if not hasattr(game_state, 'buildings'):
            return None

        nearest = None
        min_dist = float('inf')

        for building in game_state.buildings:
            if building.player_id != self.player_id:
                continue
            if not building.alive or not building.is_completed:
                continue
            if not building.accepts_resources:
                continue

            dist = self.distance_to(building)
            if dist < min_dist:
                min_dist = dist
                nearest = building

        if nearest:
            self.return_building = nearest
            tilemap = getattr(game_state, 'tilemap', None)
            if tilemap is not None:
                stand = find_build_stand_point(self, nearest, tilemap,
                                               game_state)
                if stand is not None:
                    return stand
            return (nearest.x, nearest.y)
        return None

    def stop_work(self):
        """Отменить любые трудовые задачи (добыча, стройка)."""
        self.harvest_state = 'IDLE'
        self.harvest_target = None
        self.return_target = None
        self.return_building = None
        self.building_state = 'IDLE'
        self.build_target = None
        self._build_stand_point = None
        self._build_stand_id = None
        self._nav_path = []
        self._nav_index = 0
        self._nav_target = None
        # Чистим и обычный маршрут: иначе маркер пути после стройки/
        # добычи рисовал устаревший путь старого приказа (по местам,
        # где рабочий вообще не был)
        self.path = []
        self.path_index = 0
        self.move_target = None

    def _finish_work(self):
        """Работа завершена или невозможна: стоп + следующий приказ
        из Shift-очереди.

        Раньше по завершении стройки вызывался голый stop_work() —
        очередь Shift-приказов не выполнялась никогда, и рабочий
        просто вставал (приказ «строить второе здание» терялся).
        """
        self.stop_work()
        self._execute_next_queued_command()

    def move_to_point(self, world_x, world_y, tilemap, attack_move=False, shift=False):
        if shift and (self.harvest_state != 'IDLE' or self.building_state != 'IDLE' or self.state != 'IDLE'):
            if not hasattr(self, 'command_queue'):
                self.command_queue = []
            self.command_queue.append(('move', (world_x, world_y, tilemap, attack_move)))
            return True
        self.stop_work()
        return super().move_to_point(world_x, world_y, tilemap, attack_move=attack_move, shift=shift)

    def attack_target_entity(self, target, shift=False):
        if shift and (self.harvest_state != 'IDLE' or self.building_state != 'IDLE' or self.state != 'IDLE'):
            if not hasattr(self, 'command_queue'):
                self.command_queue = []
            self.command_queue.append(('attack', (target,)))
            return
        self.stop_work()
        super().attack_target_entity(target, shift=shift)

    def stop(self):
        self.stop_work()
        super().stop()

    def command_harvest(self, tile_x, tile_y, shift=False):
        """Приказ идти добывать ресурс."""
        if shift and (self.harvest_state != 'IDLE' or self.building_state != 'IDLE' or self.state != 'IDLE'):
            if not hasattr(self, 'command_queue'):
                self.command_queue = []
            self.command_queue.append(('harvest', (tile_x, tile_y)))
            return

        self.stop_work()
        self.harvest_target = (tile_x, tile_y)
        self.harvest_state = 'GOING_TO_RESOURCE'
        self.state = 'IDLE'
        self.attack_target = None

    def command_resume_build(self, building, shift=False):
        """Приказ продолжить стройку недостроенного здания."""
        if shift and (self.harvest_state != 'IDLE' or self.building_state != 'IDLE' or self.state != 'IDLE'):
            if not hasattr(self, 'command_queue'):
                self.command_queue = []
            self.command_queue.append(('resume_build', (building,)))
            return
            
        self.stop_work()
        self.build_target = building
        self.building_state = 'GOING_TO_BUILD'
        self.state = 'IDLE'
        self.attack_target = None
        
    def command_build(self, building, shift=False):
        """Приказ идти строить здание."""
        if shift and (self.harvest_state != 'IDLE' or self.building_state != 'IDLE' or self.state != 'IDLE'):
            if not hasattr(self, 'command_queue'):
                self.command_queue = []
            self.command_queue.append(('build', (building, getattr(building, 'tile_x', 0), getattr(building, 'tile_y', 0))))
            return

        self.stop_work()
        self.build_target = building
        self.building_state = 'GOING_TO_BUILD'
        self.state = 'IDLE'
        self.attack_target = None

    def _update_harvest(self, dt, game_state):
        """Цикл добычи ресурсов."""
        speed_mult = 1.0 + self.gang_bonus

        if self.harvest_state == 'GOING_TO_RESOURCE':
            if not self.harvest_target:
                self._finish_work()
                return

            tx, ty = self.harvest_target
            target_x = tx * TILE_SIZE + TILE_SIZE // 2
            target_y = ty * TILE_SIZE + TILE_SIZE // 2

            # Идём по A* (раньше рабочий шёл по прямой сквозь стены,
            # воду и чужие базы к любому месторождению)
            arrived = self._move_along_path(
                target_x, target_y, dt * speed_mult, game_state.tilemap)
            if arrived:
                # Определяем тип ресурса
                tile = game_state.tilemap.get_tile(tx, ty)
                from core.tilemap import TILE_TITAN_ORE, TILE_PLASMA_GEYSER
                if tile == TILE_TITAN_ORE:
                    self.carrying_resource = 'titan'
                elif tile == TILE_PLASMA_GEYSER:
                    self.carrying_resource = 'plasma'
                else:
                    self._finish_work()
                    return
                self.harvest_state = 'HARVESTING'
                self.harvest_timer = 0

        elif self.harvest_state == 'HARVESTING':
            self.harvest_timer += dt * speed_mult
            if self.harvest_timer >= WORKER_HARVEST_TIME:
                self.carrying_amount = self.max_carry
                self.harvest_state = 'RETURNING'
                # Находим ближайший HQ
                self.return_target = self._find_nearest_drop_off(game_state)
                if not self.return_target:
                    self._finish_work()

        elif self.harvest_state == 'RETURNING':
            if not self.return_target:
                self._finish_work()
                return

            arrived = self._move_along_path(
                self.return_target[0], self.return_target[1],
                dt * speed_mult, game_state.tilemap)
            # Центр здания занят его же тайлами (blocked) — сдаём,
            # как только рабочий подошёл вплотную к зданию
            if not arrived and self.distance_to_point(
                    self.return_target[0], self.return_target[1]) < TILE_SIZE * 3:
                arrived = True
            if arrived:
                # Сдаём ресурсы
                if hasattr(game_state, 'players'):
                    player = game_state.players.get(self.player_id)
                    if player:
                        if self.carrying_resource == 'titan':
                            player.add_titan(self.carrying_amount)
                        elif self.carrying_resource == 'plasma':
                            # Улучшение Deep Drilling: +20% плазмы за рейс
                            bonus = player.get_upgrade_bonus('plasma_harvest', 1.0)
                            player.add_plasma(int(self.carrying_amount * bonus))

                self.carrying_amount = 0
                self.carrying_resource = None

                # Идём обратно к ресурсу если он всё ещё ресурс
                if self.harvest_target:
                    tx, ty = self.harvest_target
                    tile = game_state.tilemap.get_tile(tx, ty)
                    from core.tilemap import TILE_TITAN_ORE, TILE_PLASMA_GEYSER
                    if tile in (TILE_TITAN_ORE, TILE_PLASMA_GEYSER):
                        self.harvest_state = 'GOING_TO_RESOURCE'
                    else:
                        self._finish_work()
                else:
                    self._finish_work()

    def _update_building(self, dt, game_state):
        """Цикл строительства."""
        speed_mult = 1.0 + self.gang_bonus

        if self.building_state == 'GOING_TO_BUILD':
            if not self.build_target or not self.build_target.alive:
                self._finish_work()
                return
            if self.build_target.is_completed:
                self._finish_work()
                return

            # Идём в точку по периметру футпринта, а не в центр здания:
            # центр 2x2/3x3 — тайл самого здания, недостижим для A*
            tilemap = game_state.tilemap
            stand = self._build_stand_point
            if getattr(self, '_build_stand_id', None) != self.build_target.id \
                    or stand is None \
                    or not tilemap.is_walkable(int(stand[0] // TILE_SIZE),
                                               int(stand[1] // TILE_SIZE)):
                stand = find_build_stand_point(self, self.build_target,
                                               tilemap, game_state,
                                               require_path=True)
                self._build_stand_point = stand
                self._build_stand_id = self.build_target.id

            if stand is None:
                # Вокруг здания нет ни одной проходимой клетки —
                # рабочий не сможет строить (место проверяется ещё
                # при постановке, но футпринт мог перегородить сосед)
                self._finish_work()
                return

            arrived = self._move_along_path(
                stand[0], stand[1], dt * speed_mult, tilemap)
            if arrived or self.distance_to_point(stand[0], stand[1]) < TILE_SIZE // 2:
                # Рабочий реально дошёл до стройки — здание появляется
                # в мире (призрак материализуется) и начинается стройка
                materialize = getattr(self.build_target, 'materialize', None)
                if materialize is not None:
                    materialize(game_state)
                self.building_state = 'BUILDING'

        elif self.building_state == 'BUILDING':
            if not self.build_target or not self.build_target.alive:
                self._finish_work()
                return
            if self.build_target.is_completed:
                self._finish_work()
                return

            # Страховка: если фаза BUILDING началась без материализации
            # (например, прямой вызов), материализуем перед прогрессом
            if not getattr(self.build_target, 'is_physical', True):
                materialize = getattr(self.build_target, 'materialize', None)
                if materialize is not None:
                    materialize(game_state)

            if hasattr(self.build_target, 'construction_progress'):
                # Улучшение Industrialization: стройка быстрее на 30%
                bonus = 1.0
                player = getattr(game_state, 'players', {}).get(self.player_id)
                if player is not None:
                    bonus = player.get_upgrade_bonus('worker_build_speed', 1.0)
                self.build_target.construction_progress += (
                    dt * self.build_speed * speed_mult * bonus)
                if self.build_target.construction_progress >= self.build_target.build_time:
                    self.build_target.complete_construction()
                    self._finish_work()

    def render(self, surface, camera):
        """Отрисовка рабочего."""
        super().render(surface, camera)

        if not self.alive:
            return

        # Индикатор несомого ресурса
        if self.carrying_amount > 0:
            screen_rect = self.get_screen_rect(camera)
            resource_color = COLOR_TITAN_ORE if self.carrying_resource == 'titan' else COLOR_PLASMA_GEYSER
            dot_size = max(3, int(4 * camera.zoom))
            pygame.draw.circle(
                surface, resource_color,
                (screen_rect.centerx, screen_rect.top - 2),
                dot_size
            )

