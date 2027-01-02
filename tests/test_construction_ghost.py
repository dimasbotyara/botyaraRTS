"""
botyaraRTS - tests/test_construction_ghost.py
Регрессии по жалобам игроков:
- рабочие не могли строить 3x3 (шли в недостижимый центр футпринта);
- здание появлялось мгновенно с 0% и блокировало путь/давало обзор;
- бот ставил только турели (билд-ордер пропускал все здания);
- чёрная сетка при зуме; сетка только при строительстве;
- иконки на кнопках HUD.
"""
import pygame
import pytest

from core.tilemap import TILE_SIZE
from entities.building import Factory, Barracks, Turret, SupplyDepot
from entities.worker import Worker
from systems.commands import place_building_at


def _find_spot(gs, size, pid=0):
    sx, sy = gs.tilemap.spawn_points[pid]
    for r in range(3, 30):
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if max(abs(dx), abs(dy)) != r:
                    continue
                tx, ty = sx + dx, sy + dy
                if not gs.tilemap.is_buildable(tx, ty, size):
                    continue
                rect = pygame.Rect(tx * TILE_SIZE, ty * TILE_SIZE,
                                   size * TILE_SIZE, size * TILE_SIZE)
                if any(rect.colliderect(pygame.Rect(
                        b.x - b.width // 2, b.y - b.height // 2,
                        b.width, b.height)) for b in gs.buildings if b.alive):
                    continue
                return tx, ty
    raise AssertionError('место для здания не найдено')


def _simulate(gs, seconds):
    dt = 1 / 30
    for _ in range(int(seconds / dt)):
        gs.spatial_hash.clear()
        for e in gs.get_all_entities():
            if e.alive:
                gs.spatial_hash.insert(e)
        for u in gs.units[:]:
            if u.alive:
                u.update(dt, gs)
        for b in gs.buildings[:]:
            if b.alive:
                b.update(dt, gs)
        for player in gs.players.values():
            player.recalculate_supply(gs.buildings)
            player.recalculate_current_supply(gs.units, gs.buildings)


@pytest.mark.parametrize('cls', [Factory, Barracks, Turret],
                         ids=['factory-3x3', 'barracks-2x2', 'turret-1x1'])
def test_worker_builds_every_size_and_ghost_is_not_physical(game_state, cls):
    gs = game_state
    gs.players[0].titan = 100000
    gs.players[0].plasma = 100000
    tx, ty = _find_spot(gs, cls(0, 0).size_tiles)
    blocked_before = set(gs.tilemap.blocked_tiles)

    b = place_building_at(gs, 0, cls, tx, ty)
    assert b is not None
    # Призрак: в списке зданий есть, но физически его ещё нет
    assert b in gs.buildings
    assert b.is_physical is False and b.materialized is False
    assert b.tile_x == tx and b.tile_y == ty
    # Тайлы не заблокированы, урона призрак не получает
    assert set(gs.tilemap.blocked_tiles) == blocked_before
    hp_before = b.hp
    assert b.take_damage(10000) == 0 and b.hp == hp_before
    # Рабочий назначен
    assert any(isinstance(u, Worker) and u.build_target is b
               for u in gs.units)

    # Рабочий доходит по периметру, материализует и достраивает
    _simulate(gs, cls(0, 0).build_time + 120)
    assert b.is_completed and b.is_physical and b.materialized
    for t in gs._building_footprint_tiles(b):
        assert t in gs.tilemap.blocked_tiles


def test_build_on_occupied_spot_still_works(game_state):
    """Раньше клик по точке, где стоят юниты, молча отказывал."""
    gs = game_state
    gs.players[0].titan = 100000
    gs.players[0].plasma = 100000
    tx, ty = _find_spot(gs, Factory(0, 0).size_tiles)
    worker = next(u for u in gs.units
                  if isinstance(u, Worker) and u.player_id == 0)
    worker.x = tx * TILE_SIZE + TILE_SIZE * 2
    worker.y = ty * TILE_SIZE + TILE_SIZE * 2
    worker.stop_work()

    b = place_building_at(gs, 0, Factory, tx, ty)
    assert b is not None
    _simulate(gs, Factory(0, 0).build_time + 120)
    assert b.is_completed


def test_unit_inside_footprint_is_pushed_out_on_materialize(game_state):
    from entities.infantry import Trooper

    gs = game_state
    gs.players[0].titan = 100000
    gs.players[0].plasma = 100000
    tx, ty = _find_spot(gs, Factory(0, 0).size_tiles)
    b = place_building_at(gs, 0, Factory, tx, ty)
    assert b is not None

    trooper = Trooper(tx * TILE_SIZE + 48, ty * TILE_SIZE + 48, 1)
    gs.add_entity(trooper)

    for _ in range(60 * 60):
        _simulate(gs, 1.0)
        if b.is_physical:
            break
    assert b.is_physical
    assert gs.tilemap.is_walkable(*trooper.get_tile_pos())


def test_no_worker_no_building_no_spend(game_state):
    gs = game_state
    gs.players[0].titan = 1000
    tx, ty = _find_spot(gs, 1)
    for u in list(gs.units):
        if u.player_id == 0:
            gs.remove_entity(u)
    n_before = len(gs.buildings)
    assert place_building_at(gs, 0, Turret, tx, ty) is None
    assert len(gs.buildings) == n_before
    assert gs.players[0].titan == 1000


def test_bot_build_order_actually_builds(game_state):
    """Регрессия «бот ставит только турели»: guard hasattr(cls,'size_tiles')
    на классе всегда был False, и билд-ордер пропускал все здания."""
    from ai.brain import AIBrain

    gs = game_state
    gs.players[0].titan = 100000
    gs.players[0].plasma = 100000
    brain = AIBrain(0, difficulty='standard', strategy='balanced')
    brain._init_from_game_state(gs)
    n_before = len([b for b in gs.buildings if b.player_id == 0])

    brain.macro.update(gs)

    new_buildings = [b for b in gs.buildings if b.player_id == 0][n_before:]
    assert new_buildings, 'билд-ордер ничего не построил'
    first = brain.strategy_cfg['build_order'][0]
    assert isinstance(new_buildings[0], first)


def test_bot_defense_needs_a_worker(game_state):
    from ai.brain import AIBrain

    gs = game_state
    gs.players[0].titan = 100000
    brain = AIBrain(0, difficulty='standard', strategy='defense')
    brain._init_from_game_state(gs)
    for u in list(gs.units):
        if u.player_id == 0:
            gs.remove_entity(u)
    n_before = len(gs.buildings)
    brain.macro.manage_defense_buildings(gs)
    assert len(gs.buildings) == n_before


def test_grid_only_in_build_mode(game_state):
    from core.game import Game

    gs = game_state
    calls = []
    gs.render_manager.render_grid = lambda s, c: calls.append(1)

    game = object.__new__(Game)
    game.screen = pygame.display.get_surface()
    game.game_state = gs
    game.screen_w, game.screen_h = 800, 600
    game.clock = pygame.time.Clock()
    game._desync_detected = False

    gs.command_system.build_mode = False
    game._render_game()
    assert calls == []

    gs.command_system.build_mode = True
    gs.command_system.build_class = Factory
    gs.command_system.build_preview_pos = (30, 30)
    gs.command_system.build_valid = True
    game._render_game()
    assert calls == [1]


def test_no_black_seams_at_fractional_zoom(small_tilemap):
    from core.camera import Camera
    from rendering.terrain_renderer import TerrainRenderer
    from settings import COLOR_BG

    cam = Camera(800, 600)
    cam.zoom = 0.83
    cam.target_zoom = 0.83
    cam.x, cam.y = 123.4, 234.5
    cam.set_map_bounds(small_tilemap.width * TILE_SIZE,
                       small_tilemap.height * TILE_SIZE,
                       small_tilemap.width, small_tilemap.height)
    surf = pygame.Surface((800, 600))
    surf.fill(COLOR_BG)
    TerrainRenderer(small_tilemap).render(surf, cam)
    bg_pixels = sum(1 for y in range(0, 600, 2) for x in range(0, 800, 2)
                    if surf.get_at((x, y)) == COLOR_BG)
    assert bg_pixels == 0


def test_hud_buttons_have_existing_icons(game_state):
    from ui.hud import HUD, BUILDING_ICONS, UNIT_ICONS, building_icon_name, unit_icon_name
    from ui.icons import icon_exists
    from entities.building import ALL_BUILDINGS

    for icon in list(BUILDING_ICONS.values()) + list(UNIT_ICONS.values()):
        assert icon_exists(icon), icon

    # Каждое здание из вкладок и каждый производимый юнит имеют иконку
    for classes in ALL_BUILDINGS.values():
        for cls in classes:
            assert icon_exists(building_icon_name(cls(0, 0)))
            probe = cls(0, 0)
            if probe.can_produce:
                for unit_cls in probe.get_producible_units():
                    assert icon_exists(unit_icon_name(unit_cls(0, 0)))

    gs = game_state
    hud = gs.hud
    surf = pygame.Surface((800, 600))
    hud._render_build_tabs(surf, gs, hud.panel_y)
    assert hud.action_buttons
    assert all(btn.get('icon') and icon_exists(btn['icon'])
               for btn in hud.action_buttons)


def test_upgrade_icons_exist():
    from systems.upgrades import ALL_UPGRADES
    from ui.icons import icon_exists

    for upgrade in ALL_UPGRADES:
        assert icon_exists(upgrade.icon), upgrade.id
