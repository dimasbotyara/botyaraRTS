# Changelog

Все заметные изменения botyaraRTS. Формат — [Keep a Changelog](https://keepachangelog.com/ru/1.0.0/),
версионирование — [SemVer](https://semver.org/lang/ru/).

## [Unreleased]

## [0.1.0] - 2026-12-14

### Добавлено
- Авто-релизы через CI: push git-тега `vX.Y.Z` собирает PyInstaller-исполняемые
  файлы для Linux/Windows/macOS и публикует GitHub Release с контрольными суммами.
- CI: тесты на Python 3.9–3.12, проверка отсутствия абсолютных путей,
  сверка версии `settings.py` ↔ `pyproject.toml`.
- `pyproject.toml` — метаданные проекта, `pip install -e .`, консольная команда `botyaraRTS`.
- `tools/build.py` — локальная сборка standalone-исполняемого файла.
- `platformdirs` — папки конфигов/данных ОС.

### Изменено
- Конфиги и сохранения переехали из `<проект>/data/` в папку конфигов ОС:
  `~/.config/botyaraRTS` (Linux), `%APPDATA%\botyaraRTS` (Windows),
  `~/Library/Application Support/botyaraRTS` (macOS).
  Старый `data/settings.json` автоматически мигрирует при первом запуске.
- Поиск ресурсов (`settings.resource_path`) работает и в PyInstaller-сборке
  (`sys._MEIPASS`), и из исходников.
- `main.py --version` — печать версии игры.

### Исправлено
- Шрифты Roboto теперь находятся через `ASSETS_DIR` из `settings.py`
  (раньше — ручной `dirname(__file__)`, ломавшийся в frozen-сборке).
