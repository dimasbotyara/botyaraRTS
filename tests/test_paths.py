"""
botyaraRTS - tests/test_paths.py
Пути: конфиги в папке ОС (не в корне проекта), ресурсы находятся и в сборке.
"""
import importlib
import os
import sys

import pytest

import settings
from settings import (
    ASSETS_DIR, CONFIG_DIR, SAVE_DIR, __version__, resource_path,
)


def test_version_is_semver():
    parts = __version__.split('.')
    assert len(parts) == 3 and all(p.isdigit() for p in parts)


def test_config_dir_not_in_project_root():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assert os.path.commonpath([CONFIG_DIR, root]) != root, \
        f'CONFIG_DIR {CONFIG_DIR} внутри корня проекта {root}'


def test_save_dir_not_in_project_root():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assert os.path.commonpath([SAVE_DIR, root]) != root


def test_config_dir_env_override(tmp_path, monkeypatch):
    monkeypatch.setenv('BOTYARA_CONFIG_DIR', str(tmp_path / 'cfg'))
    monkeypatch.setenv('BOTYARA_DATA_DIR', str(tmp_path / 'dat'))
    importlib.reload(settings)
    try:
        assert settings.CONFIG_DIR == str(tmp_path / 'cfg')
        assert settings.SAVE_DIR == str(tmp_path / 'dat' / 'saves')
    finally:
        monkeypatch.delenv('BOTYARA_CONFIG_DIR')
        monkeypatch.delenv('BOTYARA_DATA_DIR')
        importlib.reload(settings)


def test_resource_path_finds_fonts():
    for name in ('Roboto-Regular.ttf', 'Roboto-Bold.ttf'):
        path = resource_path('assets', 'fonts', name)
        assert os.path.exists(path), f'Шрифт не найден: {path}'


def test_assets_dir_has_sounds_and_branding():
    assert os.path.isdir(os.path.join(ASSETS_DIR, 'sounds'))
    assert os.path.isdir(os.path.join(ASSETS_DIR, 'branding'))
    assert os.path.exists(os.path.join(ASSETS_DIR, 'branding', 'icon_512.png'))


def test_resource_path_frozen_uses_meipass(tmp_path, monkeypatch):
    fake_bundle = tmp_path / 'bundle'
    (fake_bundle / 'assets' / 'fonts').mkdir(parents=True)
    (fake_bundle / 'assets' / 'fonts' / 'x.ttf').write_bytes(b'x')
    monkeypatch.setattr(sys, '_MEIPASS', str(fake_bundle), raising=False)
    assert resource_path('assets', 'fonts', 'x.ttf') == \
        str(fake_bundle / 'assets' / 'fonts' / 'x.ttf')


def test_settings_roundtrip_in_tmp(tmp_path, monkeypatch):
    """Settings.save/load работают с папкой конфигов вне проекта."""
    cfg = tmp_path / 'cfg'
    monkeypatch.setenv('BOTYARA_CONFIG_DIR', str(cfg))
    importlib.reload(settings)
    try:
        s = settings.Settings()
        assert s.settings_file.startswith(str(cfg))
        s.set('player_name', 'Tester')
        s.save()
        assert os.path.exists(s.settings_file)
        s2 = settings.Settings()
        assert s2.get('player_name') == 'Tester'
    finally:
        monkeypatch.delenv('BOTYARA_CONFIG_DIR')
        importlib.reload(settings)


def test_legacy_settings_migration(tmp_path, monkeypatch):
    """Старый data/settings.json копируется в папку ОС, если новой папки нет."""
    legacy_dir = tmp_path / 'project' / 'data'
    legacy_dir.mkdir(parents=True)
    (legacy_dir / 'settings.json').write_text('{"player_name": "Legacy"}')
    new_file = tmp_path / 'cfg' / 'settings.json'
    monkeypatch.setattr(settings, '_project_root', lambda: str(tmp_path / 'project'))
    settings._migrate_legacy_settings(str(new_file))
    assert new_file.exists()
    assert 'Legacy' in new_file.read_text()
    # Повторный вызов не затирает существующий файл
    new_file.write_text('{"player_name": "New"}')
    settings._migrate_legacy_settings(str(new_file))
    assert 'New' in new_file.read_text()
