"""
botyaraRTS - main.py
Точка входа. Инициализация pygame, запуск игры.
"""
import pygame
import sys
import os

# Добавляем корневую папку в path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from settings import *
from settings import __version__, resource_path
from core.game import Game


def get_display_info():
    """Получить разрешение монитора."""
    pygame.init()
    info = pygame.display.Info()
    return info.current_w, info.current_h


def set_window_icon():
    """Иконка окна из assets/branding/icon.png."""
    try:
        icon_path = resource_path('assets', 'branding', 'icon_512.png')
        if os.path.exists(icon_path):
            icon = pygame.image.load(icon_path)
            pygame.display.set_icon(
                pygame.transform.smoothscale(icon, (32, 32)))
    except Exception:
        pass  # Иконка — не критична


def check_resources():
    """Проверка, что все ресурсы находятся (в исходниках и в frozen-сборке).

    Используется CI перед публикацией артефакта релиза.
    """
    required = [
        'assets/fonts/Roboto-Regular.ttf',
        'assets/fonts/Roboto-Bold.ttf',
        'assets/branding/icon_512.png',
        'assets/branding/icon_64.png',
        'assets/sounds/ui_click.wav',
        'assets/sounds/music_victory.wav',
    ]
    ok = True
    for rel in required:
        path = resource_path(*rel.split('/'))
        found = os.path.exists(path)
        print(f'{"OK " if found else "MISS"} {rel} -> {path}')
        ok = ok and found
    sounds_dir = resource_path('assets', 'sounds')
    n_sounds = len([f for f in os.listdir(sounds_dir)
                    if f.endswith(('.wav', '.ogg'))]) if os.path.isdir(sounds_dir) else 0
    print(f'sounds in bundle: {n_sounds}')
    ok = ok and n_sounds > 0

    # Иконки UI (assets/icons) — проверяем наличие папки и реальную загрузку одной
    icons_dir = resource_path('assets', 'icons')
    n_icons = len([f for f in os.listdir(icons_dir)
                   if f.endswith('.png')]) if os.path.isdir(icons_dir) else 0
    print(f'icons in bundle: {n_icons}')
    ok = ok and n_icons > 0
    try:
        from ui.icons import get_icon
        icon = get_icon('play', 32)
        print(f'ICON OK play 32x32: {icon.get_size() if icon else None}')
        ok = ok and icon is not None
    except Exception as e:
        print(f'ICON FAILED: {e}')
        ok = False

    # Реальная загрузка шрифта через pygame (проверяет и путь, и сам файл)
    try:
        pygame.font.init()
        for name in ('Roboto-Regular.ttf', 'Roboto-Bold.ttf'):
            font = pygame.font.Font(resource_path('assets', 'fonts', name), 16)
            print(f'FONT OK {name} height={font.get_height()}')
    except Exception as e:
        print(f'FONT FAILED: {e}')
        ok = False

    # Реальная загрузка звука (SDL_AUDIODRIVER=dummy в CI)
    try:
        pygame.mixer.init()
        snd = pygame.mixer.Sound(resource_path('assets', 'sounds', 'ui_click.wav'))
        print(f'SOUND OK ui_click.wav length={snd.get_length():.2f}s')
    except Exception as e:
        print(f'SOUND FAILED: {e}')
        ok = False

    print(f'{GAME_TITLE} {__version__}: resources {"OK" if ok else "FAILED"}')
    return 0 if ok else 1


def main():
    if '--version' in sys.argv or '-V' in sys.argv:
        print(f'{GAME_TITLE} {__version__}')
        return 0
    if '--check-resources' in sys.argv:
        return check_resources()
    pygame.init()
    pygame.mixer.init()

    # Получаем разрешение монитора
    monitor_w, monitor_h = get_display_info()

    # Применяем настройки
    settings = game_settings
    if settings.get('fullscreen'):
        screen_w, screen_h = monitor_w, monitor_h
        screen = pygame.display.set_mode((screen_w, screen_h), pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF)
    else:
        screen_w = min(settings.get('screen_width'), monitor_w)
        screen_h = min(settings.get('screen_height'), monitor_h)
        screen = pygame.display.set_mode((screen_w, screen_h), pygame.RESIZABLE)

    pygame.display.set_caption(GAME_TITLE)
    set_window_icon()

    # Создаём и запускаем игру
    game = Game(screen, screen_w, screen_h)
    game.run()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    sys.exit(main())
