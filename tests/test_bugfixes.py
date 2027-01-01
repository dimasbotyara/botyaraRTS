"""
botyaraRTS - tests/test_bugfixes.py
Регрессионные тесты на баги, найденные при глубоком аудите механик:
ID сущностей, блокировка тайлов зданий, supply очереди, статистика
смертей, локализация, выбор зданий по углам, настройки, A*/BFS.
"""
import os

import pytest

from core.tilemap import TileMap
from core.pathfinding import path_exists, find_path
from entities.worker import Worker


def _hq(gs, pid=0):
    return next(b for b in gs.buildings
                if b.__class__.__name__ == 'Headquarters' and b.player_id == pid)


# ---------- ID сущностей ----------

def test_entity_ids_assigned_by_gamestate(game_state):
    ids = [e.id for e in game_state.get_all_entities()]
    assert all(i > 0 for i in ids)
    assert len(set(ids)) == len(ids)


def test_temp_probe_entity_does_not_consume_id(game_state):
    """Временные сущности (HUD/превью цен) не должны сдвигать счётчик ID
    и ломать детерминизм lockstep."""
    before = game_state._next_entity_id
    probe = Worker(0, 0, 0)
    assert probe.id == 0  # не зарегистрирована в мире
    assert game_state._next_entity_id == before


# ---------- Тайлмап ----------

def test_negative_coords_not_buildable(small_tilemap):
    """Раньше is_buildable(-1, 0) возвращал True из-за wrap-around
    отрицательных индексов списка — здания строились «за краем карты»."""
    assert small_tilemap.is_buildable(-1, 0) is False
    assert small_tilemap.is_buildable(0, -1) is False
    assert small_tilemap.is_walkable(-1, 0) is False


def test_seed_zero_is_deterministic():
    """seed=0 раньше подменялся случайным (фальшивая проверка `or`)."""
    a = TileMap(48, 48, seed=0, spawn_count=2)
    b = TileMap(48, 48, seed=0, spawn_count=2)
    assert a.tiles == b.tiles
    assert a.spawn_points == b.spawn_points


# ---------- Блокировка тайлов зданий ----------

def test_building_tiles_blocked_and_freed(game_state):
    hq = _hq(game_state, 0)
    blocked = game_state.tilemap.blocked_tiles
    assert hq._blocked_tiles  # футпринт зарегистрирован
    for t in hq._blocked_tiles:
        assert t in blocked
    tx, ty = hq.get_tile_pos()
    assert game_state.tilemap.is_walkable(tx, ty) is False

    game_state.remove_entity(hq)
    for t in hq._blocked_tiles:
        assert t not in blocked


# ---------- Supply и очередь производства ----------

def test_supply_counts_queued_units(game_state):
    p0 = game_state.players[0]
    hq = _hq(game_state, 0)
    p0.recalculate_current_supply(game_state.units)
    before = p0.current_supply
    assert hq.queue_unit(Worker, game_state)
    # Пересчёт с очередью: queued-юнит занимает supply сразу —
    # лимит больше нельзя обойти очередями в нескольких зданиях
    p0.recalculate_current_supply(game_state.units, game_state.buildings)
    assert p0.current_supply == before + 1


def test_cancel_production_refunds_paid_cost(game_state):
    p0 = game_state.players[0]
    hq = _hq(game_state, 0)
    titan_before = p0.titan
    assert hq.queue_unit(Worker, game_state)
    paid = titan_before - p0.titan
    hq.cancel_production(0, game_state)
    assert p0.titan == titan_before
    assert paid > 0


# ---------- Статистика ----------

def test_death_stats_counted_once(game_state):
    p0 = game_state.players[0]
    worker = next(u for u in game_state.units if u.player_id == 0)
    assert p0.units_lost == 0
    worker.take_damage(10 ** 6, 'kinetic', attacker=None)
    # Повторный «летальный» урон по трупу не должен считать дважды
    worker.take_damage(10 ** 6, 'kinetic', attacker=None)
    assert p0.units_lost == 1


def test_units_produced_counted_on_spawn(game_state):
    p0 = game_state.players[0]
    hq = _hq(game_state, 0)
    assert hq.queue_unit(Worker, game_state)
    hq.production_queue[0]['elapsed'] = hq.production_queue[0]['build_time']
    before = p0.units_produced
    hq._update_production(0.001, game_state)
    assert p0.units_produced == before + 1


# ---------- Локализация ----------

def test_localization_default_fallback():
    from localization import t
    assert t('no.such.key', default='Fallback XYZ') == 'Fallback XYZ'
    assert t('no.such.key') == 'no.such.key'


def test_localization_no_duplicate_keys():
    path = os.path.join(os.path.dirname(__file__), '..', 'localization.py')
    src = open(path, encoding='utf-8').read()
    assert src.count("'unit.Scout':") == 1
    assert src.count("'building.AirDefense':") == 1


# ---------- Выбор зданий ----------

def test_click_building_corner_selects_it(game_state):
    """Клик по углу HQ (3×3 тайла) раньше не выделял здание:
    радиус клика считался от центра (56px < ~67px до угла)."""
    from systems.selection import SelectionSystem
    hq = _hq(game_state, 0)
    sel = SelectionSystem()
    corner_x = hq.x - hq.width // 2 + 4
    corner_y = hq.y - hq.height // 2 + 4
    found = sel._find_entity_at(corner_x, corner_y, game_state)
    assert found is hq


# ---------- Небоевые юниты ----------

def test_noncombat_unit_does_not_pursue(game_state):
    """Медик с уроном 0 раньше уходил в PURSUIT и вечно дёргался
    на недостижимой дистанции атаки. Теперь приказ атаки = «подойти»."""
    from entities.infantry import Medic
    hq = _hq(game_state, 0)
    medic = Medic(hq.x + 32, hq.y, 0)
    game_state.add_entity(medic)
    enemy = next(u for u in game_state.units if u.player_id == 1)
    medic.attack_target_entity(enemy)
    assert medic.attack_target is None
    assert medic.state == 'MOVE'
    for _ in range(30):
        medic.update(1 / 30, game_state)
    assert medic.state != 'PURSUIT'


# ---------- Огнемёт: дожигание ----------

def test_flamethrower_applies_burn(game_state):
    """Afterburn проверял hasattr(entity,'burn_timer') — атрибута не было
    ни у кого, пассивка никогда не работала."""
    from entities.vehicles import Flamethrower
    from entities.infantry import Trooper
    hq = _hq(game_state, 0)
    flame = Flamethrower(hq.x + 64, hq.y, 0)
    target = Trooper(hq.x + 80, hq.y, 1)
    game_state.add_entity(flame)
    game_state.add_entity(target)
    game_state.spatial_hash.clear()
    for e in game_state.get_all_entities():
        if e.alive:
            game_state.spatial_hash.insert(e)
    flame._perform_attack(target, game_state)
    assert target.burn_timer == pytest.approx(3.0)
    hp_after_hit = target.hp
    target.update(1.0, game_state)  # 1 секунда горения
    assert target.hp < hp_after_hit


# ---------- Регенерация юнитов (Field Hospital) ----------

def test_unit_regen_after_quiet_period(game_state):
    """Бонус unit_regen раньше нигде не читался. Реген: 2% HP/сек
    только если юнит 5+ секунд не получал урона."""
    from entities.infantry import Trooper
    t = Trooper(100, 100, 0)
    game_state.add_entity(t)
    game_state.players[0].upgrade_bonuses['unit_regen'] = True
    t.take_damage(30, 'kinetic', attacker=None)
    hp = t.hp
    t.update(1.0, game_state)  # тихо <5с — регена ещё нет
    assert t.hp == hp
    t.last_damage_time = game_state.game_time - 10
    t.update(2.0, game_state)
    assert t.hp > hp


# ---------- Наземное AoE не бьёт своих ----------

def test_aoe_does_not_hit_allies(game_state):
    from entities.vehicles import Tank
    from entities.infantry import Trooper
    hq = _hq(game_state, 0)
    tank = Tank(hq.x + 64, hq.y, 0)
    ally = Trooper(hq.x + 74, hq.y, 0)
    enemy = Trooper(hq.x + 84, hq.y, 1)
    for e in (tank, ally, enemy):
        game_state.add_entity(e)
    game_state.spatial_hash.clear()
    for e in game_state.get_all_entities():
        if e.alive:
            game_state.spatial_hash.insert(e)
    ally_hp = ally.hp
    tank._perform_attack(enemy, game_state)
    assert ally.hp == ally_hp


# ---------- Настройки: deepcopy дефолтов ----------

def test_settings_defaults_not_mutated_by_instance():
    from settings import Settings
    a = Settings()
    orig = a.values.get('keybindings', {}).get('camera_up')
    a.values['keybindings']['camera_up'] = -999999
    b = Settings()
    assert b.values.get('keybindings', {}).get('camera_up') == orig


# ---------- A* / BFS на большой карте ----------

def test_path_exists_on_large_map():
    """BFS раньше упирался в лимит 10000 посещённых тайлов и врал
    «пути нет» на открытых больших картах (128² = 16384 тайла)."""
    tm = TileMap(128, 128, seed=777, spawn_count=2)
    # Независимый оракул: обычный BFS от угла, ищем самый дальний
    # достижимый тайл по слоям
    from collections import deque
    # Первый проходимый тайл у угла карты — настоящий старт BFS
    start = next((x, y) for y in range(8) for x in range(8)
                 if tm.is_walkable(x, y))
    seen = {start: 0}
    q = deque([start])
    far = start
    while q:
        x, y = q.popleft()
        if seen[(x, y)] > seen.get(far, -1):
            far = (x, y)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in seen and tm.is_walkable(nx, ny):
                seen[(nx, ny)] = seen[(x, y)] + 1
                q.append((nx, ny))
    # Достижимая область большой карты заведомо больше старого лимита
    assert len(seen) > 10000
    assert path_exists(tm, start[0], start[1], far[0], far[1]) is True
    path = find_path(tm, start[0], start[1], far[0], far[1])
    assert path and len(path) > 50


# ---------- Очередь производства (dict-записи) ----------

def _queue_barracks(gs):
    from entities.building import Barracks
    from entities.infantry import Trooper
    b = Barracks(600, 600, 0)
    b.is_completed = True
    gs.add_entity(b)
    gs.players[0].titan = 5000
    gs.players[0].plasma = 5000
    assert b.queue_unit(Trooper, gs)
    return b


def test_production_bar_renders_with_queue(game_state):
    """Раньше распаковка dict как 3-кортежа падала в ValueError."""
    import pygame
    from rendering.building_renderer import BuildingRenderer
    from core.camera import Camera
    b = _queue_barracks(game_state)
    cam = Camera(800, 600)
    surf = pygame.Surface((800, 600))
    BuildingRenderer._render_production_bar(surf, b.get_screen_rect(cam), b, 1.0)


def test_hud_single_info_renders_with_queue(game_state):
    import pygame
    from ui.hud import HUD
    from core.camera import Camera
    b = _queue_barracks(game_state)
    hud = HUD(800, 600)
    surf = pygame.Surface((800, 600))
    hud._render_single_info(surf, b, 400, game_state)


# ---------- Горение/реген у работников во время добычи ----------

def test_harvesting_worker_still_ticks_effects(game_state):
    w = Worker(600, 600, 0)
    game_state.add_entity(w)
    w.max_hp = 100
    w.hp = 50
    w.harvest_state = 'GOING_TO_RESOURCE'
    w.burn_timer = 5.0
    w.burn_dps = 10.0
    w.shield_regen = 0.0
    w.max_shield = 0
    w.shield = 0
    w.update(0.5, game_state)
    assert w.hp < 50          # горение тикает во время добычи

    s = Worker(700, 700, 0)
    game_state.add_entity(s)
    s.max_shield = 50
    s.shield = 0
    s.shield_regen = 10.0
    s.harvest_state = 'GOING_TO_RESOURCE'
    s.update(0.5, game_state)
    assert s.shield > 0       # щит регенерируется во время добычи


# ---------- Щит-генератор не повышает max_shield союзникам ----------

def test_shield_generator_does_not_raise_max_shield(game_state):
    from entities.building import ShieldGenerator
    from entities.infantry import Trooper
    gen = ShieldGenerator(900, 900, 0)
    gen.is_completed = True
    game_state.add_entity(gen)
    ally = Trooper(900, 900, 0)
    game_state.add_entity(ally)
    before = ally.max_shield
    for _ in range(50):
        gen.update(0.1, game_state)
    assert ally.max_shield == before


# ---------- Бомбардировщик учитывает статистику потерь ----------

def test_bomber_death_counts_loss(game_state):
    from entities.aircraft import Bomber
    bomber = Bomber(700, 700, 0)
    game_state.add_entity(bomber)
    bomber._last_game_state = game_state
    bomber.die()
    assert bomber.alive is False
    assert getattr(bomber, '_death_stat_counted', False) is True


# ---------- Локализация отображаемых имён юнитов ----------

def test_unit_display_names_translate():
    from localization import t_unit, set_lang
    set_lang('ru')
    try:
        assert t_unit('Battle Tank') != 'Battle Tank'
        assert t_unit('Exo Soldier') != 'Exo Soldier'
        assert t_unit('Siege Artillery') != 'Siege Artillery'
        assert t_unit('Psi Operative') != 'Psi Operative'
        assert t_unit('Mine Layer') != 'Mine Layer'
    finally:
        set_lang('en')
