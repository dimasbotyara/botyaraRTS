"""
botyaraRTS - systems/commands.py
Обработка команд строительства и приказов.
"""
import pygame
from settings import *
from entities.building import *


def perimeter_tiles(tile_x, tile_y, size_tiles):
    """Клетки кольца вплотную вокруг квадрата size×size от (tile_x, tile_y)."""
    return [(tx, ty)
            for tx in range(tile_x - 1, tile_x + size_tiles + 1)
            for ty in range(tile_y - 1, tile_y + size_tiles + 1)
            if not (tile_x <= tx < tile_x + size_tiles
                    and tile_y <= ty < tile_y + size_tiles)]


def has_walkable_stand_tile(tilemap, tile_x, tile_y, size_tiles):
    """Есть ли хоть одна проходимая клетка по периметру пятна.

    Дешёвая проверка для превью/поиска места ботом: без неё здание
    может оказаться в котловане, куда рабочий физически не встанет.
    """
    return any(tilemap.is_walkable(tx, ty)
               for tx, ty in perimeter_tiles(tile_x, tile_y, size_tiles))


def _player_workers(game_state, player_id):
    from entities.worker import Worker
    return [u for u in game_state.units
            if isinstance(u, Worker) and u.player_id == player_id and u.alive]


def _choose_builder(game_state, player_id, building, require_reachable=True,
                    include_busy=False):
    """Выбрать рабочего, который реально дойдёт до стройки.

    Сначала — рабочие, не занятые другой стройкой (добычу/простой
    прерываем как раньше), ближайшие первыми; у каждого проверяем,
    что A* доводит его до клетки по периметру футпринта. Если такого
    нет, возвращаем ближайшего рабочего вообще (пусть пробует —
    препятствие могло быть временным) либо None, когда рабочих нет.
    """
    from entities.worker import find_build_stand_point

    workers = _player_workers(game_state, player_id)
    if not workers:
        return None

    free_pool = [w for w in workers if w.building_state == 'IDLE']
    # include_busy: Shift-постановка — ставим в очередь к ближайшему
    # рабочему, даже занятому стройкой (он доделает текущее и пойдёт дальше)
    if include_busy:
        pool = list(workers)
    else:
        pool = free_pool or workers
    pool.sort(key=lambda w: w.distance_to(building))

    if require_reachable:
        for w in pool:
            try:
                stand = find_build_stand_point(w, building, game_state.tilemap,
                                               game_state, require_path=True)
            except Exception:
                stand = None
            if stand is not None:
                return w
        return None
    return pool[0]


def assign_worker_to_build(building, game_state, player_id):
    """Отправить ближайшего подходящего рабочего достраивать здание.

    Если у здания уже есть живой строитель — ничего не делаем.
    Возвращает рабочего или None.
    """
    from entities.worker import Worker

    for u in game_state.units:
        if isinstance(u, Worker) and u.alive and u.player_id == player_id \
                and getattr(u, 'build_target', None) is building \
                and u.building_state != 'IDLE':
            return u

    worker = _choose_builder(game_state, player_id, building,
                             require_reachable=True)
    if worker is None:
        worker = _choose_builder(game_state, player_id, building,
                                 require_reachable=False)
    if worker is not None:
        worker.command_build(building)
    return worker


def place_building_at(game_state, player_id, building_class, tile_x, tile_y,
                      send_worker=True, shift=False):
    """Поставить здание в указанный тайл (общая логика для игрока и ИИ).

    Здание НЕ появляется в мире сразу: создаётся «призрак»
    стройплощадки (is_physical=False) — зелёная проекция будущего
    здания. Он не блокирует тайлы, не даёт обзор и неуязвим, пока
    выбранный рабочий реально не дойдёт до точки стройки по периметру
    и не материализует его (Building.materialize). Так 3x3-здания
    строятся из любой нормальной точки: рабочий идёт не в
    недостижимый центр футпринта, а к ближайшей клетке по периметру.

    Без живого рабочего (или если ни один рабочий не может дойти до
    стройки) здание не ставится и ресурсы не списываются — бот больше
    не «строит» турели из воздуха.
    Возвращает здание-призрак или None.
    """
    player = game_state.players.get(player_id)
    if not player:
        return None

    temp = building_class(0, 0)

    if not game_state.tilemap.is_buildable(tile_x, tile_y, temp.size_tiles):
        return None

    # Не даём строить поверх других зданий (включая призраки) — AABB
    # по футпринту. Юнитов не проверяем: пока призрак не материализован,
    # они свободно ходят по пятну, а при материализации сами
    # выталкиваются по периметр (раньше из-за этого проверка клик по
    # занятой рабочими точке базы молча отказывал — «магические места»).
    bx = tile_x * TILE_SIZE
    by = tile_y * TILE_SIZE
    bw = temp.size_tiles * TILE_SIZE
    for other in game_state.buildings:
        if not other.alive:
            continue
        ox = other.x - other.width // 2
        oy = other.y - other.height // 2
        if bx < ox + other.width and bx + bw > ox and \
           by < oy + other.height and by + bw > oy:
            return None

    # Бонус от улучшения
    cost_mult = player.get_upgrade_bonus('building_cost', 1.0)
    titan_cost = int(temp.cost_titan * cost_mult)
    plasma_cost = int(temp.cost_plasma * cost_mult)

    if not player.can_afford(titan_cost, plasma_cost):
        return None

    # Создаём здание-призрак (в мир оно ещё не вышло)
    world_x = tile_x * TILE_SIZE + (temp.size_tiles * TILE_SIZE) // 2
    world_y = tile_y * TILE_SIZE + (temp.size_tiles * TILE_SIZE) // 2

    building = building_class(world_x, world_y, player_id)
    building.tile_x = tile_x
    building.tile_y = tile_y
    building.is_physical = False
    building.materialized = False
    building.construction_progress = 0
    building.hp = max(1, int(building.max_hp * 0.1))

    # Рабочий обязателен: ищем до списания ресурсов и создания записи,
    # чтобы отказ ничего не стоил игроку/боту
    builder = None
    if send_worker:
        builder = _choose_builder(game_state, player_id, building,
                                  require_reachable=True,
                                  include_busy=shift)
        if builder is None:
            return None

    # Списываем ресурсы
    player.spend(titan_cost, plasma_cost)

    game_state.add_entity(building)

    if send_worker and builder is not None:
        # Shift: строитель занят — приказ встаёт в его очередь
        builder.command_build(building, shift=shift)
    elif send_worker:
        assign_worker_to_build(building, game_state, player_id)

    player.buildings_built += 1
    return building


def _send_worker_to_build(building, game_state, player_id):
    """Найти и отправить ближайшего свободного рабочего."""
    return assign_worker_to_build(building, game_state, player_id)


class CommandSystem:
    """Управление командами (строительство, приказы)."""

    def __init__(self):
        # Режим строительства
        self.build_mode = False
        self.build_class = None  # класс здания
        self.build_preview_pos = None  # (tile_x, tile_y)
        self.build_valid = False

    def enter_build_mode(self, building_class):
        """Войти в режим строительства."""
        self.build_mode = True
        self.build_class = building_class

    def cancel_build_mode(self):
        """Отменить режим строительства."""
        self.build_mode = False
        self.build_class = None
        self.build_preview_pos = None

    def update_build_preview(self, mouse_pos, camera, tilemap,
                             game_state=None, player_id=None):
        """Обновить превью здания под курсором."""
        if not self.build_mode or self.build_class is None:
            return

        world_x, world_y = camera.screen_to_world(*mouse_pos)
        tile_x = int(world_x // TILE_SIZE)
        tile_y = int(world_y // TILE_SIZE)

        self.build_preview_pos = (tile_x, tile_y)

        # Проверяем можно ли строить: ровная земля под всем пятном
        # И проходимая клетка по периметру (туда встанет рабочий)
        temp = self.build_class(0, 0)
        valid = tilemap.is_buildable(tile_x, tile_y, temp.size_tiles) \
            and has_walkable_stand_tile(tilemap, tile_x, tile_y, temp.size_tiles)

        # Без живого рабочего строить некому — честно показываем красное
        if valid and game_state is not None and player_id is not None:
            if not _player_workers(game_state, player_id):
                valid = False

        self.build_valid = valid

    def try_place_building(self, game_state, player_id):
        """Попытаться поставить здание (через команду — работает и по сети)."""
        if not self.build_mode or not self.build_preview_pos or not self.build_valid:
            return False

        tx, ty = self.build_preview_pos
        keys = pygame.key.get_pressed()
        shift_held = bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])

        game_state.issue_command({
            'cmd': 'build', 'building': self.build_class.__name__,
            'tx': tx, 'ty': ty, 'shift': shift_held,
        })

        # Не выходим из режима строительства если зажат Shift
        if not shift_held:
            self.cancel_build_mode()

        return True

    def render_build_preview(self, surface, camera, tilemap):
        """Отрисовка превью здания: силуэт будущего здания под курсором.

        Зелёный — место годится (рабочий дойдёт и построит), красный —
        нет. Отдельные непригодные тайлы пятна подсвечиваются красным.
        """
        if not self.build_mode or not self.build_preview_pos:
            return

        tx, ty = self.build_preview_pos
        temp = self.build_class(0, 0)
        size = temp.size_tiles
        zoom = camera.zoom

        sx, sy = camera.world_to_screen(tx * TILE_SIZE, ty * TILE_SIZE)
        w = max(1, int(size * TILE_SIZE * zoom))
        h = w

        valid = self.build_valid
        fill_color = (0, 220, 80, 75) if valid else (255, 45, 45, 70)
        border_color = (80, 255, 130) if valid else (255, 60, 60)

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill(fill_color)
        # Силуэт здания цветом самого здания — видно, что именно построится
        body = getattr(temp, 'color', (120, 120, 120))
        inset = max(2, int(4 * zoom))
        pygame.draw.rect(overlay, (*body, 150),
                         (inset, inset, max(1, w - 2 * inset), max(1, h - 2 * inset)))
        # Сетка тайлов внутри пятна
        tile_px = TILE_SIZE * zoom
        for i in range(1, size):
            off = int(i * tile_px)
            pygame.draw.line(overlay, (255, 255, 255, 70),
                             (off, 0), (off, h), 1)
            pygame.draw.line(overlay, (255, 255, 255, 70),
                             (0, off), (w, off), 1)
        # Красные кресты поверх непригодных тайлов
        if not valid:
            for dy in range(size):
                for dx in range(size):
                    if tilemap.is_buildable(tx + dx, ty + dy, 1):
                        continue
                    x0 = int(dx * tile_px)
                    y0 = int(dy * tile_px)
                    x1 = int((dx + 1) * tile_px)
                    y1 = int((dy + 1) * tile_px)
                    pygame.draw.line(overlay, (255, 80, 80, 200),
                                     (x0 + 2, y0 + 2), (x1 - 2, y1 - 2), 2)
                    pygame.draw.line(overlay, (255, 80, 80, 200),
                                     (x0 + 2, y1 - 2), (x1 - 2, y0 + 2), 2)

        surface.blit(overlay, (int(sx), int(sy)))
        pygame.draw.rect(surface, border_color, (int(sx), int(sy), w, h), 2)
