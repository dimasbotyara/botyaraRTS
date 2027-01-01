"""
botyaraRTS - tests/test_mechanics_fixes.py
Регрессионные тесты на пассивки, которые были объявлены, но не работали:
разгон Багги, ретрансляция Scout Drone, взрыв Бомбардировщика и
точка выхода юнита из здания (не внутри footprint и не на занятой клетке).
"""
import pytest

from settings import TILE_SIZE
from entities.unit import Unit
from entities.vehicles import Buggy, Tank
from entities.aircraft import ScoutDrone, Bomber, Fighter
from entities.infantry import Trooper
from entities.worker import Worker


def _hq(gs, pid=0):
    return next(b for b in gs.buildings
                if b.__class__.__name__ == 'Headquarters' and b.player_id == pid)


def _footprint(b):
    tx0, ty0 = int(b.x // TILE_SIZE), int(b.y // TILE_SIZE)
    return {(tx0 + dx, ty0 + dy) for dx in range(b.size_tiles) for dy in range(b.size_tiles)}


# ---------- Buggy: таранный разгон ----------

def test_buggy_momentum_builds_while_pursuing(game_state, monkeypatch):
    """Разгон копится и в погоне (PURSUIT), а не только в MOVE."""
    b = Buggy(600, 600, 0)
    game_state.add_entity(b)

    def fake_unit_update(self, dt, gs):  # едем прямо, FSM не трогаем
        self.x += 50 * dt

    monkeypatch.setattr(Unit, 'update', fake_unit_update)
    b.state = 'PURSUIT'
    for _ in range(20):
        b.update(0.1, game_state)
    assert b.momentum > 0


def test_buggy_momentum_resets_when_idle(game_state, monkeypatch):
    b = Buggy(600, 600, 0)
    game_state.add_entity(b)
    b.momentum = 1.5
    monkeypatch.setattr(Unit, 'update', lambda self, dt, gs: None)
    b.state = 'IDLE'
    b.update(0.1, game_state)
    assert b.momentum == 0.0


def test_buggy_charge_boosts_damage_and_is_spent(game_state):
    b = Buggy(600, 600, 0)
    game_state.add_entity(b)
    assert b._attack_mult() == pytest.approx(1.0)
    b.momentum = 2.0
    assert b._attack_mult() == pytest.approx(1.5)  # максимум +50%

    enemy = Tank(640, 600, 1)
    game_state.add_entity(enemy)
    b._perform_attack(enemy, game_state)
    assert b.momentum == 0.0  # разгон потрачен на удар


# ---------- Scout Drone: ретрансляция дальности ----------

def test_scout_drone_relay_extends_nearby_ally_range(game_state):
    unit = Trooper(3000, 3000, 0)
    drone = ScoutDrone(3050, 3000, 0)
    game_state.add_entity(unit)
    game_state.add_entity(drone)
    unit._relay_mult = unit._compute_relay_mult(game_state)
    assert unit._reach() == pytest.approx(unit.attack_range * 1.2)


def test_scout_drone_relay_ignores_far_and_enemy_drones(game_state):
    unit = Trooper(3000, 3000, 0)
    far_drone = ScoutDrone(3000 + 400, 3000, 0)  # дальше relay_range
    enemy_drone = ScoutDrone(3000 + 10, 3000, 1)  # враг
    game_state.add_entity(unit)
    game_state.add_entity(far_drone)
    game_state.add_entity(enemy_drone)
    assert unit._compute_relay_mult(game_state) == pytest.approx(1.0)


def test_scout_drone_relay_applies_in_update(game_state):
    unit = Trooper(3100, 3100, 0)
    drone = ScoutDrone(3100, 3120, 0)
    game_state.add_entity(unit)
    game_state.add_entity(drone)
    unit.update(0.01, game_state)
    assert unit._relay_mult == pytest.approx(1.2)
    drone.alive = False  # дрон погиб — бонус пропадает на следующем тике
    unit.update(0.01, game_state)
    assert unit._relay_mult == pytest.approx(1.0)


# ---------- Bomber: взрыв при падении ----------

def test_bomber_crash_damages_ground_enemies_only(game_state):
    bomber = Bomber(3500, 3500, 0)
    game_state.add_entity(bomber)

    enemy_tank = Tank(3520, 3500, 1)       # наземный враг рядом
    ally = Trooper(3480, 3500, 0)          # свой рядом
    enemy_air = Fighter(3510, 3500, 1)     # вражеская авиация рядом
    for e in (enemy_tank, ally, enemy_air):
        game_state.add_entity(e)

    tank_hp, ally_hp, air_hp = enemy_tank.hp, ally.hp, enemy_air.hp
    bomber.die()

    assert bomber.alive is False
    assert enemy_tank.hp < tank_hp       # наземный враг получил удар
    assert ally.hp == ally_hp            # свой не пострадал
    assert enemy_air.hp == air_hp        # авиация не задета


def test_bomber_crash_is_single_shot(game_state):
    """Повторный die() (уже мёртвый бомбардировщик) не взрывается второй раз."""
    bomber = Bomber(3700, 3700, 0)
    game_state.add_entity(bomber)
    tank = Tank(3720, 3700, 1)
    game_state.add_entity(tank)
    bomber.die()
    hp_after_first = tank.hp
    bomber.die()
    assert tank.hp == hp_after_first


# ---------- Точка выхода юнита из здания ----------

def test_headquarters_spawn_is_outside_footprint(game_state):
    hq = _hq(game_state, 0)
    tm = game_state.tilemap
    x, y = hq._find_spawn_point(game_state, False)
    tile = (int(x // TILE_SIZE), int(y // TILE_SIZE))
    assert tile not in _footprint(hq)
    assert tm.is_walkable(*tile)


def test_spawn_unit_does_not_appear_inside_building(game_state):
    hq = _hq(game_state, 0)
    before = set(id(u) for u in game_state.units)
    hq._spawn_unit(Worker, game_state)
    new = [u for u in game_state.units if id(u) not in before]
    assert len(new) == 1
    tile = (int(new[0].x // TILE_SIZE), int(new[0].y // TILE_SIZE))
    assert tile not in _footprint(hq)


def test_spawn_skips_blocked_and_occupied_tiles(game_state):
    hq = _hq(game_state, 0)
    tm = game_state.tilemap
    tx0, ty0 = int(hq.x // TILE_SIZE), int(hq.y // TILE_SIZE)
    preferred = (tx0 + hq.size_tiles, ty0 + hq.size_tiles // 2)  # восточный край
    tm.blocked_tiles.add(preferred)
    x, y = hq._find_spawn_point(game_state, False)
    tile = (int(x // TILE_SIZE), int(y // TILE_SIZE))
    assert tile != preferred
    assert tile not in _footprint(hq)
    assert tm.is_walkable(*tile)


def test_flying_spawn_ignores_terrain(game_state):
    hq = _hq(game_state, 0)
    x, y = hq._find_spawn_point(game_state, True)
    tile = (int(x // TILE_SIZE), int(y // TILE_SIZE))
    assert tile not in _footprint(hq)
    tm = game_state.tilemap
    assert 0 <= tile[0] < tm.width and 0 <= tile[1] < tm.height
