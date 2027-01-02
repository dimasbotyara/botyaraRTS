"""Регрессии: Shift-очередь строительства, очистка маршрута, зелёный круг."""
from types import SimpleNamespace

from entities.worker import Worker
from entities.unit import Unit


def _fake_building(x=400.0, y=400.0):
    return SimpleNamespace(
        x=x, y=y, alive=True, is_completed=False, id=id(object()),
        build_time=10.0, construction_progress=0.0, tile_x=0, tile_y=0,
        is_physical=True, radius=32, width=64, height=64,
    )


def test_shift_build_waits_for_current_build_then_continues(game_state):
    w = next(u for u in game_state.units
             if isinstance(u, Worker) and u.player_id == 0)
    a, b = _fake_building(100, 100), _fake_building(200, 200)

    w.command_build(a)
    w.command_build(b, shift=True)
    # Приказ на B не заменяет строительство A — он уходит в очередь
    assert w.build_target is a
    assert [c[0] for c in w.command_queue] == ['build']

    # Стройка A завершилась: рабочий переходит к B, а не встаёт
    a.is_completed = True
    w._finish_work()
    assert w.build_target is b
    assert w.building_state == 'GOING_TO_BUILD'
    assert len(w.command_queue) == 0


def test_stop_work_clears_stale_route(game_state):
    w = next(u for u in game_state.units
             if isinstance(u, Worker) and u.player_id == 0)
    w.path = [(1, 1), (2, 2)]
    w.path_index = 0
    w.move_target = (50.0, 50.0)
    w._nav_path = [(3, 3)]
    w._nav_index = 0
    w.stop_work()
    assert w.path == [] and w.move_target is None and w._nav_path == []


def test_unit_move_target_cleared_on_arrival(game_state):
    from entities.infantry import Trooper
    u = Trooper(300, 300, 0)
    u.path = []
    u.path_index = 0
    u.move_target = (10.0, 10.0)
    u.state = 'MOVE'
    u._state_move(0.016, game_state)
    assert u.move_target is None
    assert u.state == 'IDLE'
