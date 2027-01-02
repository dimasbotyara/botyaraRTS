#!/usr/bin/env python3
"""Сборка botyaraRTS в standalone-исполняемый файл через PyInstaller.

Использование:
    python tools/build.py [--onefile] [--name botyaraRTS]

Результат: dist/<name>/ (one-dir) или dist/<name> (onefile).
Все ресурсы (assets/fonts, assets/sounds, assets/branding) включаются
в сборку через --add-data; в рантайме их находит settings.resource_path().
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Ресурсы, которые едут в сборку: (источник, назначение внутри бандла)
RESOURCES = [
    (os.path.join(ROOT, 'assets', 'fonts'), 'assets/fonts'),
    (os.path.join(ROOT, 'assets', 'sounds'), 'assets/sounds'),
    (os.path.join(ROOT, 'assets', 'branding'), 'assets/branding'),
    (os.path.join(ROOT, 'assets', 'icons'), 'assets/icons'),
]

# Пакеты игры (PyInstaller должен их увидеть как hidden imports,
# т.к. часть импортов — динамические/вложенные)
HIDDEN_IMPORTS = [
    'ai', 'ai.brain', 'ai.commander', 'ai.config', 'ai.macro',
    'ai.strategies', 'ai.surrender',
    'core', 'core.camera', 'core.game', 'core.fog_of_war',
    'core.minimap', 'core.pathfinding', 'core.spatial_hash', 'core.tilemap',
    'entities', 'entities.aircraft', 'entities.building', 'entities.entity',
    'entities.infantry', 'entities.special_units', 'entities.unit',
    'entities.vehicles', 'entities.worker', 'entities.buildings',
    'network', 'network.client', 'network.commands', 'network.protocol',
    'network.server', 'network.session',
    'rendering', 'rendering.aircraft_renderer', 'rendering.building_renderer',
    'rendering.colors', 'rendering.detail', 'rendering.infantry_renderer',
    'rendering.projectile_renderer', 'rendering.render_manager',
    'rendering.special_renderer', 'rendering.terrain_renderer',
    'rendering.unit_renderer', 'rendering.utils', 'rendering.vehicle_renderer',
    'systems', 'systems.combat', 'systems.commands', 'systems.economy',
    'systems.selection', 'systems.stances', 'systems.upgrades',
    'ui', 'ui.chat', 'ui.font_utils', 'ui.hud', 'ui.ping_system',
    'ui.upgrade_picker', 'ui.widgets',
    'localization', 'settings',
]


def build_args(onefile=False, name='botyaraRTS'):
    sep = ';' if sys.platform.startswith('win') else ':'
    args = [
        '--noconfirm',
        '--clean',
        '--name', name,
        '--windowed' if sys.platform != 'linux' else '--noconsole',
    ]
    if onefile:
        args.append('--onefile')
    else:
        args.append('--onedir')
    for src, dst in RESOURCES:
        if os.path.isdir(src):
            args += ['--add-data', f'{src}{sep}{dst}']
    # Иконка: .ico — только Windows, .icns — только macOS; на Linux игнорируется
    if sys.platform.startswith('win'):
        icon = os.path.join(ROOT, 'assets', 'branding', 'icon.ico')
        if os.path.exists(icon):
            args += ['--icon', icon]
    elif sys.platform == 'darwin':
        icon = os.path.join(ROOT, 'assets', 'branding', 'icon.icns')
        if os.path.exists(icon):
            args += ['--icon', icon]
    for mod in HIDDEN_IMPORTS:
        args += ['--hidden-import', mod]
    args.append(os.path.join(ROOT, 'main.py'))
    return args


def main():
    onefile = '--onefile' in sys.argv
    name = 'botyaraRTS'
    if '--name' in sys.argv:
        name = sys.argv[sys.argv.index('--name') + 1]
    try:
        import PyInstaller.__main__ as pyi
    except ImportError:
        sys.exit('PyInstaller не установлен: pip install -r requirements-dev.txt')
    print('PyInstaller args:', ' '.join(build_args(onefile, name)))
    pyi.run(build_args(onefile, name) + ['--distpath', os.path.join(ROOT, 'dist'),
                                         '--workpath', os.path.join(ROOT, 'build')])


if __name__ == '__main__':
    main()
