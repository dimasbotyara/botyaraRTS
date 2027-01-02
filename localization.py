"""
botyaraRTS - localization.py
Система локализации: Русский / English.
Все пользовательские строки собраны здесь.
"""
from settings import game_settings

# ===== ПЕРЕВОДЫ =====
TRANSLATIONS = {
    # ============================
    # MAIN MENU
    # ============================
    'menu.subtitle': {
        'en': 'A Sci-Fi Real-Time Strategy Game',
        'ru': 'Научно-фантастическая стратегия в реальном времени',
    },
    'menu.singleplayer': {
        'en': 'Singleplayer',
        'ru': 'Одиночная игра',
    },
    'menu.multiplayer': {
        'en': 'Multiplayer',
        'ru': 'Мультиплеер',
    },
    'menu.settings': {
        'en': 'Settings',
        'ru': 'Настройки',
    },
    'menu.quit': {
        'en': 'Quit',
        'ru': 'Выход',
    },
    'menu.kicker': {
        'en': 'TACTICAL COMMAND INTERFACE // 01',
        'ru': 'ТАКТИЧЕСКИЙ КОМАНДНЫЙ ИНТЕРФЕЙС // 01',
    },
    'menu.command_deck': {
        'en': 'COMMAND DECK',
        'ru': 'КОМАНДНЫЙ ПУЛЬТ',
    },
    'menu.command_hint': {
        'en': 'Select an operation to continue',
        'ru': 'Выберите операцию, чтобы продолжить',
    },
    'menu.briefing': {
        'en': 'OPERATIONS BRIEFING',
        'ru': 'ОПЕРАТИВНАЯ СВОДКА',
    },
    'menu.hero_title': {
        'en': 'COMMAND THE FRONTIER',
        'ru': 'КОМАНДУЙТЕ РУБЕЖОМ',
    },
    'menu.hero_copy': {
        'en': 'Build, adapt and outmaneuver across a living battlefield.',
        'ru': 'Стройте, адаптируйтесь и переигрывайте врага на живом поле боя.',
    },
    'menu.stat_ai': {'en': 'AI doctrines', 'ru': 'Доктрины ИИ'},
    'menu.stat_ai_value': {'en': '09 available', 'ru': '09 доступно'},
    'menu.stat_network': {'en': 'LAN link', 'ru': 'LAN-канал'},
    'menu.stat_network_value': {'en': 'Lockstep', 'ru': 'Lockstep'},
    'menu.stat_upgrade': {'en': 'Upgrades', 'ru': 'Улучшения'},
    'menu.stat_upgrade_value': {'en': 'Roguelite', 'ru': 'Рогалик'},
    'menu.quick_start': {
        'en': 'ENTER  ·  QUICK DEPLOY',
        'ru': 'ENTER  ·  БЫСТРЫЙ СТАРТ',
    },

    # ============================
    # CREATE MATCH SCREEN
    # ============================
    'create.title': {
        'en': 'Create Battle',
        'ru': 'Создание битвы',
    },
    'create.start': {
        'en': 'START BATTLE',
        'ru': 'НАЧАТЬ БИТВУ',
    },
    'create.opponents': {
        'en': 'Opponents (AI)',
        'ru': 'Противники (ИИ)',
    },
    'create.difficulty': {
        'en': 'AI Difficulty',
        'ru': 'Сложность ИИ',
    },
    'create.strategy': {
        'en': 'AI Strategy',
        'ru': 'Стратегия ИИ',
    },
    'create.map_size': {
        'en': 'Map Size',
        'ru': 'Размер карты',
    },
    'create.start_resources': {
        'en': 'Starting Resources',
        'ru': 'Стартовые ресурсы',
    },
    'create.resource_density': {
        'en': 'Resource Density',
        'ru': 'Плотность ресурсов',
    },
    'create.seed': {
        'en': 'Map Seed',
        'ru': 'Seed карты',
    },
    'create.seed_random': {
        'en': 'Random',
        'ru': 'Случайно',
    },
    'create.overline': {
        'en': 'MISSION LOADOUT // SOLO OPERATION',
        'ru': 'КОМПЛЕКТАЦИЯ МИССИИ // ОДИНОЧНАЯ ОПЕРАЦИЯ',
    },
    'create.mission': {
        'en': 'MISSION 01  ·  READY TO CONFIGURE',
        'ru': 'МИССИЯ 01  ·  ГОТОВА К НАСТРОЙКЕ',
    },
    'create.parameters': {
        'en': 'BATTLE PARAMETERS',
        'ru': 'ПАРАМЕТРЫ БИТВЫ',
    },
    'create.briefing': {
        'en': 'DEPLOYMENT BRIEFING',
        'ru': 'СВОДКА РАЗВЁРТЫВАНИЯ',
    },
    'create.preview': {
        'en': 'SECTOR PREVIEW',
        'ru': 'ПРЕДПРОСМОТР СЕКТОРА',
    },
    'create.briefing_copy': {
        'en': 'Procedural theatre, balanced spawns.',
        'ru': 'Процедурный театр, сбалансированные спавны.',
    },
    'create.summary_opponents': {'en': 'Hostile forces', 'ru': 'Вражеские силы'},
    'create.summary_map': {'en': 'Combat zone', 'ru': 'Зона боя'},
    'create.summary_economy': {'en': 'Supply cache', 'ru': 'Стартовый запас'},
    'create.ready_hint': {
        'en': 'LOADOUT VERIFIED  ·  {opponents} AI OPPONENT(S) ASSIGNED',
        'ru': 'КОМПЛЕКТАЦИЯ ПРОВЕРЕНА  ·  НАЗНАЧЕНО ИИ: {opponents}',
    },

    # Значения настроек матча
    'mapsize.small': {'en': 'Small', 'ru': 'Малая'},
    'mapsize.medium': {'en': 'Medium', 'ru': 'Средняя'},
    'mapsize.large': {'en': 'Large', 'ru': 'Большая'},
    'res.poor': {'en': 'Poor', 'ru': 'Скудно'},
    'res.normal': {'en': 'Normal', 'ru': 'Норма'},
    'res.rich': {'en': 'Rich', 'ru': 'Богато'},
    'res.mad': {'en': 'Abundant', 'ru': 'Море'},
    'density.sparse': {'en': 'Sparse', 'ru': 'Редко'},
    'density.normal': {'en': 'Normal', 'ru': 'Норма'},
    'density.rich': {'en': 'Rich', 'ru': 'Много'},

    # ============================
    # AI: СЛОЖНОСТИ И СТРАТЕГИИ
    # ============================
    'ai.diff.novice': {'en': 'Novice', 'ru': 'Новобранец'},
    'ai.diff.standard': {'en': 'Soldier', 'ru': 'Солдат'},
    'ai.diff.veteran': {'en': 'Veteran', 'ru': 'Ветеран'},
    'ai.diff.nightmare': {'en': 'Nightmare', 'ru': 'Кошмар'},
    'ai.strat.random': {'en': 'Random', 'ru': 'Случайно'},
    'ai.strat.balanced': {'en': 'Balanced', 'ru': 'Сбалансированный'},
    'ai.strat.rush': {'en': 'Early Rush', 'ru': 'Ранняя атака'},
    'ai.strat.defense': {'en': 'Fortress', 'ru': 'Оборона'},
    'ai.strat.air_only': {'en': 'Air Force', 'ru': 'Только авиация'},
    'ai.strat.eco': {'en': 'Economist', 'ru': 'Экономист'},
    'ai.strat.swarm': {'en': 'Swarm', 'ru': 'Рой'},
    'ai.strat.tech': {'en': 'Tech', 'ru': 'Технарь'},
    'ai.strat.siege': {'en': 'Siege Push', 'ru': 'Осада'},
    'ai.strat.harass': {'en': 'Saboteur', 'ru': 'Диверсии'},

    # ============================
    # МУЛЬТИПЛЕЕР И ЛОББИ
    # ============================
    'mp.title': {'en': 'Multiplayer', 'ru': 'Мультиплеер'},
    'mp.identity': {'en': 'COMMANDER IDENTITY', 'ru': 'ПРОФИЛЬ КОМАНДИРА'},
    'mp.connection': {'en': 'NETWORK UPLINK', 'ru': 'СЕТЕВОЕ ПОДКЛЮЧЕНИЕ'},
    'mp.name': {'en': 'Your name', 'ru': 'Ваше имя'},
    'mp.color': {'en': 'Color', 'ru': 'Цвет'},
    'mp.address': {'en': "Host address (IP:port)", 'ru': 'Адрес хоста (IP:порт)'},
    'mp.hint': {'en': 'Same port as the host · default 5555',
                'ru': 'Тот же порт, что у хоста · по умолчанию 5555'},
    'mp.host': {'en': 'Host Game', 'ru': 'Создать игру'},
    'mp.join': {'en': 'Join Game', 'ru': 'Подключиться'},
    'mp.conn_failed': {'en': 'Connection failed — check IP/port',
                       'ru': 'Не удалось подключиться — проверьте IP/порт'},
    'mp.connecting': {'en': 'Connecting...', 'ru': 'Подключение...'},
    'mp.reject_full': {'en': 'Lobby is full or match already started',
                       'ru': 'Лобби заполнено или матч уже начался'},
    'mp.reject': {'en': 'Connection rejected', 'ru': 'Подключение отклонено'},
    'mp.conn_lost': {'en': 'Connection lost', 'ru': 'Соединение потеряно'},
    'mp.peer_left': {'en': '{name} has left the match',
                     'ru': '{name} покинул матч'},
    'mp.paused_by': {'en': 'paused the game', 'ru': 'приостановил игру'},
    'mp.desync': {'en': 'Desync detected — states differ between players',
                  'ru': 'Рассинхрон — состояние игроков различается'},
    'lobby.title': {'en': 'Lobby', 'ru': 'Лобби'},
    'lobby.players': {'en': 'Players', 'ru': 'Игроки'},
    'lobby.ready': {'en': 'Ready', 'ru': 'Готов'},
    'lobby.not_ready': {'en': 'Not ready', 'ru': 'Не готов'},
    'lobby.leave': {'en': 'Leave', 'ru': 'Выйти'},
    'lobby.add_ai': {'en': '+ AI slot', 'ru': '+ Слот с ИИ'},
    'lobby.start': {'en': 'START', 'ru': 'СТАРТ'},
    'lobby.iam_ready': {'en': 'Ready', 'ru': 'Готов'},
    'lobby.iam_not_ready': {'en': 'Not ready', 'ru': 'Не готов'},
    'lobby.host_sets': {'en': 'Only the host can change settings',
                        'ru': 'Настройки меняет только хост'},
    'lobby.port_hint': {'en': 'Server on port {port} — tell friends your IP',
                        'ru': 'Сервер на порту {port} — сообщите друзьям ваш IP'},

    # ============================
    # СДАЧА БОТА
    # ============================
    'surrender.title': {
        'en': 'The enemy requests surrender!',
        'ru': 'Противник просит о сдаче!',
    },
    'surrender.hint': {
        'en': 'Their army is doomed. Accept victory or make them fight on.',
        'ru': 'Их армия обречена. Примите победу или заставьте их драться.',
    },
    'surrender.accept': {
        'en': 'Accept Victory',
        'ru': 'Принять победу',
    },
    'surrender.decline': {
        'en': 'Force Them to Fight',
        'ru': 'Заставить играть дальше',
    },
    'gameover.surrender': {
        'en': 'The enemy surrendered',
        'ru': 'Противник сдался',
    },

    # ============================
    # LOADING SCREEN
    # ============================
    'loading.quantum_core': {
        'en': 'Initializing Quantum Core...',
        'ru': 'Инициализация квантового ядра...',
    },
    'loading.terrain': {
        'en': 'Generating Terrain Grid...',
        'ru': 'Генерация ландшафта...',
    },
    'loading.ramps': {
        'en': 'Carving Ramps & Cliffs...',
        'ru': 'Формирование рамп и обрывов...',
    },
    'loading.spawn_zones': {
        'en': 'Preparing Base Locations...',
        'ru': 'Подготовка баз игроков...',
    },
    'loading.resources': {
        'en': 'Seeding Titan Deposits & Plasma Geysers...',
        'ru': 'Размещение залежей титана и гейзеров плазмы...',
    },
    'loading.connectivity': {
        'en': 'Verifying Path Connectivity...',
        'ru': 'Проверка проходимости карты...',
    },
    'loading.minimap': {
        'en': 'Rendering Tactical Minimap...',
        'ru': 'Рендер тактической миникарты...',
    },
    'loading.tile_details': {
        'en': 'Sculpting Terrain Details...',
        'ru': 'Прорисовка деталей ландшафта...',
    },
    'loading.deploy_units': {
        'en': 'Deploying Player Headquarters & Field Units...',
        'ru': 'Развертывание штаба и полевых юнитов...',
    },
    'loading.enemy_outpost': {
        'en': 'Establishing Enemy Outpost...',
        'ru': 'Размещение вражеского форпоста...',
    },
    'loading.ready': {
        'en': 'Battle Operations Ready!',
        'ru': 'Боевые операции готовы!',
    },

    # ============================
    # COUNTDOWN
    # ============================
    'countdown.battle_start': {
        'en': 'BATTLE START!',
        'ru': 'БИТВА НАЧИНАЕТСЯ!',
    },

    # ============================
    # PAUSE MENU
    # ============================
    'pause.title': {
        'en': 'PAUSED',
        'ru': 'ПАУЗА',
    },
    'pause.continue': {
        'en': 'Continue',
        'ru': 'Продолжить',
    },
    'pause.settings': {
        'en': 'Settings',
        'ru': 'Настройки',
    },
    'pause.main_menu': {
        'en': 'Main Menu',
        'ru': 'Главное меню',
    },
    'pause.quit': {
        'en': 'Quit',
        'ru': 'Выход',
    },

    # ============================
    # GAME OVER
    # ============================
    'gameover.victory': {
        'en': 'VICTORY!',
        'ru': 'ПОБЕДА!',
    },
    'gameover.defeat': {
        'en': 'DEFEAT',
        'ru': 'ПОРАЖЕНИЕ',
    },
    'gameover.time': {
        'en': 'Time: {mins}m {secs}s',
        'ru': 'Время: {mins}м {secs}с',
    },
    'gameover.titan_plasma': {
        'en': 'Titan: {titan} | Plasma: {plasma}',
        'ru': 'Титан: {titan} | Плазма: {plasma}',
    },
    'gameover.units_stats': {
        'en': 'Units: {produced} built | {lost} lost',
        'ru': 'Юниты: {produced} создано | {lost} потеряно',
    },
    'gameover.buildings_stats': {
        'en': 'Buildings: {built} built | {lost} lost',
        'ru': 'Здания: {built} построено | {lost} потеряно',
    },
    'gameover.click_hint': {
        'en': 'Click anywhere to return to menu',
        'ru': 'Нажмите в любом месте, чтобы вернуться в меню',
    },

    # ============================
    # SETTINGS
    # ============================
    'settings.title': {
        'en': 'Settings',
        'ru': 'Настройки',
    },
    'settings.back': {
        'en': 'Back',
        'ru': 'Назад',
    },
    'settings.header_display': {
        'en': 'Display',
        'ru': 'Экран',
    },
    'settings.fullscreen': {
        'en': 'Fullscreen',
        'ru': 'Полный экран',
    },
    'settings.vsync': {
        'en': 'V-Sync',
        'ru': 'Верт. синхронизация',
    },
    'settings.fps_limit': {
        'en': 'FPS Limit',
        'ru': 'Лимит FPS',
    },
    'settings.header_camera': {
        'en': 'Camera',
        'ru': 'Камера',
    },
    'settings.edge_scrolling': {
        'en': 'Edge Scrolling',
        'ru': 'Скролл по краю экрана',
    },
    'settings.invert_zoom': {
        'en': 'Invert Zoom',
        'ru': 'Инвертировать зум',
    },
    'settings.lock_mouse': {
        'en': 'Lock Mouse',
        'ru': 'Захват мыши',
    },
    'settings.header_interface': {
        'en': 'Interface',
        'ru': 'Интерфейс',
    },
    'settings.hp_bars': {
        'en': 'HP Bars',
        'ru': 'Полоски здоровья',
    },
    'settings.hp_always': {
        'en': 'always',
        'ru': 'всегда',
    },
    'settings.hp_damaged': {
        'en': 'damaged',
        'ru': 'при уроне',
    },
    'settings.hp_selected': {
        'en': 'selected',
        'ru': 'выбраны',
    },
    'settings.hp_alt': {
        'en': 'alt',
        'ru': 'alt',
    },
    'settings.grid_overlay': {
        'en': 'Grid Overlay',
        'ru': 'Сетка',
    },
    'settings.grid_never': {
        'en': 'never',
        'ru': 'нет',
    },
    'settings.grid_building': {
        'en': 'building',
        'ru': 'строить',
    },
    'settings.grid_always': {
        'en': 'always',
        'ru': 'всегда',
    },
    'settings.header_gameplay': {
        'en': 'Gameplay',
        'ru': 'Геймплей',
    },
    'settings.rmb_auto_repeat': {
        'en': 'RMB Auto-Repeat (Dota 2 style)',
        'ru': 'Автоповтор ПКМ (как в Dota 2)',
    },
    'settings.header_audio': {
        'en': 'Audio',
        'ru': 'Звук',
    },
    'settings.minimize_sound': {
        'en': 'Sound When Minimized',
        'ru': 'Звук при свёрнутом окне',
    },
    'settings.header_network': {
        'en': 'Network',
        'ru': 'Сеть',
    },
    'settings.net_stats': {
        'en': 'Show Net Stats',
        'ru': 'Показать сетевую статистику',
    },
    'settings.auto_pause_desync': {
        'en': 'Auto Pause Desync',
        'ru': 'Авто-пауза при рассинхронизации',
    },
    'settings.header_language': {
        'en': 'Language',
        'ru': 'Язык',
    },
    'settings.language': {
        'en': 'Language',
        'ru': 'Язык',
    },

    # ============================
    # HUD
    # ============================
    'hud.selected': {
        'en': 'Selected: {count} units',
        'ru': 'Выбрано: {count} юнитов',
    },
    'hud.stance': {
        'en': 'Stance: {stance}',
        'ru': 'Стойка: {stance}',
    },
    'hud.build_tab_economy': {
        'en': 'Economy',
        'ru': 'Экономика',
    },
    'hud.build_tab_military': {
        'en': 'Military',
        'ru': 'Военные',
    },
    'hud.build_tab_research': {
        'en': 'Research',
        'ru': 'Исследования',
    },
    'hud.build_tab_defense': {
        'en': 'Defense',
        'ru': 'Оборона',
    },

    # ============================
    # STANCES
    # ============================
    'stance.AGGRESSIVE': {
        'en': 'Aggressive',
        'ru': 'Агрессивная',
    },
    'stance.DEFENSIVE': {
        'en': 'Defensive',
        'ru': 'Оборонительная',
    },
    'stance.HOLD_POSITION': {
        'en': 'Hold Position',
        'ru': 'Удержание позиции',
    },

    # ============================
    # UNIT NAMES
    # ============================
    'unit.Worker': {
        'en': 'Worker',
        'ru': 'Рабочий',
    },
    'unit.Trooper': {
        'en': 'Trooper',
        'ru': 'Боец',
    },
    'unit.Sniper': {
        'en': 'Sniper',
        'ru': 'Снайпер',
    },
    'unit.Medic': {
        'en': 'Medic',
        'ru': 'Медик',
    },
    'unit.Grenadier': {
        'en': 'Grenadier',
        'ru': 'Гренадер',
    },
    'unit.Tank': {
        'en': 'Tank',
        'ru': 'Танк',
    },
    'unit.Artillery': {
        'en': 'Artillery',
        'ru': 'Артиллерия',
    },
    'unit.APC': {
        'en': 'APC',
        'ru': 'БТР',
    },
    'unit.Buggy': {
        'en': 'Buggy',
        'ru': 'Багги',
    },
    'unit.Scout': {
        'en': 'Scout',
        'ru': 'Разведчик',
    },
    'unit.Bomber': {
        'en': 'Bomber',
        'ru': 'Бомбардировщик',
    },
    'unit.Fighter': {
        'en': 'Fighter',
        'ru': 'Истребитель',
    },
    'unit.Dropship': {
        'en': 'Dropship',
        'ru': 'Десантный корабль',
    },
    'unit.Ghost': {
        'en': 'Ghost',
        'ru': 'Призрак',
    },
    'unit.Saboteur': {
        'en': 'Saboteur',
        'ru': 'Диверсант',
    },
    'unit.Juggernaut': {
        'en': 'Juggernaut',
        'ru': 'Джаггернаут',
    },
    'unit.Commander': {
        'en': 'Commander',
        'ru': 'Командир',
    },

    # ============================
    # BUILDING NAMES
    # ============================
    'building.Headquarters': {
        'en': 'Headquarters',
        'ru': 'Штаб',
    },
    'building.SupplyDepot': {
        'en': 'Supply Depot',
        'ru': 'Склад снабжения',
    },
    'building.Barracks': {
        'en': 'Barracks',
        'ru': 'Казарма',
    },
    'building.Factory': {
        'en': 'Factory',
        'ru': 'Завод',
    },
    'building.Starport': {
        'en': 'Starport',
        'ru': 'Космопорт',
    },
    'building.ResearchLab': {
        'en': 'Research Lab',
        'ru': 'Лаборатория',
    },
    'building.Turret': {
        'en': 'Turret',
        'ru': 'Турель',
    },
    'building.Bunker': {
        'en': 'Bunker',
        'ru': 'Бункер',
    },
    'building.Refinery': {
        'en': 'Refinery',
        'ru': 'Нефтеперерабатывающий завод',
    },
    'building.AirDefense': {
        'en': 'Air Defense',
        'ru': 'ПВО',
    },
    'building.Reactor': {
        'en': 'Reactor',
        'ru': 'Реактор',
    },
    'building.Wall': {
        'en': 'Wall',
        'ru': 'Стена',
    },

    # ============================
    # RESOURCES
    # ============================
    'resource.titan': {
        'en': 'Titan',
        'ru': 'Титан',
    },
    'resource.plasma': {
        'en': 'Plasma',
        'ru': 'Плазма',
    },
    'resource.supply': {
        'en': 'Supply',
        'ru': 'Снабжение',
    },

    # ============================
    # LANGUAGE SELECTION SCREEN
    # ============================
    'langselect.title': {
        'en': 'Select Language / Выберите язык',
        'ru': 'Select Language / Выберите язык',
    },
    'langselect.english': {
        'en': 'English',
        'ru': 'English',
    },
    'langselect.russian': {
        'en': 'Русский',
        'ru': 'Русский',
    },

    # ============================
    # CHAT
    # ============================
    'chat.all': {
        'en': '[ALL]',
        'ru': '[ВСЕ]',
    },
    'chat.team': {
        'en': '[TEAM]',
        'ru': '[КОМАНДА]',
    },
    'chat.ally': {
        'en': '[ALLY]',
        'ru': '[СОЮЗНИК]',
    },
    'chat.hint': {
        'en': 'Tab to switch mode | Enter to send',
        'ru': 'Tab — переключить режим | Enter — отправить',
    },

    # ============================
    # MISSING UNIT NAMES
    # ============================
    'unit.RocketSoldier': {
        'en': 'Rocket Soldier',
        'ru': 'Ракетчик',
    },
    'unit.ExoSoldier': {
        'en': 'Exo Soldier',
        'ru': 'Экзо-боец',
    },
    'unit.BattleTank': {
        'en': 'Battle Tank',
        'ru': 'Боевой танк',
    },
    'unit.Flamethrower': {
        'en': 'Flamethrower',
        'ru': 'Огнемётчик',
    },
    'unit.SiegeArtillery': {
        'en': 'Siege Artillery',
        'ru': 'Осадная артиллерия',
    },
    'unit.MobileAA': {
        'en': 'Mobile AA',
        'ru': 'Мобильная ПВО',
    },
    'unit.MechWalker': {
        'en': 'Mech Walker',
        'ru': 'Мех-шагатель',
    },
    'unit.ScoutDrone': {
        'en': 'Scout Drone',
        'ru': 'Разведывательный дрон',
    },
    'unit.AttackHelicopter': {
        'en': 'Attack Helicopter',
        'ru': 'Ударный вертолёт',
    },
    'unit.Transport': {
        'en': 'Transport',
        'ru': 'Транспорт',
    },
    'unit.PsiOperative': {
        'en': 'Psi Operative',
        'ru': 'Пси-оперативник',
    },
    'unit.MineLayer': {
        'en': 'Mine Layer',
        'ru': 'Минёр',
    },
    'unit.Punisher': {
        'en': 'Punisher',
        'ru': 'Каратель',
    },
    'unit.SiegeTank': {
        'en': 'Siege Artillery',
        'ru': 'Осадная артиллерия',
    },
    'unit.PsiUnit': {
        'en': 'Psi Operative',
        'ru': 'Пси-оперативник',
    },
    'unit.MineDrone': {
        'en': 'Mine Layer',
        'ru': 'Заминщик',
    },
    'unit.SuperUnit': {
        'en': 'Punisher',
        'ru': 'Каратель',
    },

    # ============================
    # MISSING BUILDING NAMES
    # ============================
    'building.PlasmaExtractor': {
        'en': 'Plasma Extractor',
        'ru': 'Экстрактор плазмы',
    },
    'building.TradingPost': {
        'en': 'Trading Post',
        'ru': 'Торговый пост',
    },
    'building.SpecOpsLab': {
        'en': 'Spec Ops Lab',
        'ru': 'Лаборатория спецопераций',
    },
    'building.SAMSite': {
        'en': 'SAM Site',
        'ru': 'Зенитный комплекс',
    },
    'building.ArtilleryBunker': {
        'en': 'Artillery Bunker',
        'ru': 'Артиллерийский бункер',
    },
    'building.ShieldGenerator': {
        'en': 'Shield Generator',
        'ru': 'Генератор щита',
    },
    'building.Armory': {
        'en': 'Armory',
        'ru': 'Оружейная',
    },
    'building.EngineeringBay': {
        'en': 'Engineering Bay',
        'ru': 'Инженерный отсек',
    },
    # ============================
    # HUD LABELS
    # ============================
    'hud.titan': {
        'en': 'Titan: {amount}',
        'ru': 'Титан: {amount}',
    },
    'hud.plasma': {
        'en': 'Plasma: {amount}',
        'ru': 'Плазма: {amount}',
    },
    'hud.hp': {
        'en': 'HP: {current} / {max}',
        'ru': 'ОЗ: {current} / {max}',
    },
    'hud.shield': {
        'en': 'Shield: {current} / {max}',
        'ru': 'Щит: {current} / {max}',
    },
    'hud.awaiting_worker': {
        'en': 'Waiting for a worker…',
        'ru': 'Ждёт рабочего…',
    },
    'hud.under_construction': {
        'en': 'Under construction:',
        'ru': 'Строится:',
    },
    'hud.dmg_rng_spd': {
        'en': 'DMG: {dmg}  RNG: {rng}  SPD: {spd}',
        'ru': 'УРОН: {dmg}  ДИСТ: {rng}  СКОР: {spd}',
    },
    'hud.tab_base': {
        'en': 'Base',
        'ru': 'База',
    },
    'hud.tab_defense': {
        'en': 'Defense',
        'ru': 'Оборона',
    },
    'hud.tab_advanced': {
        'en': 'Advanced',
        'ru': 'Развитие',
    },
    'hud.tab_units': {
        'en': 'Units',
        'ru': 'Войска',
    },
    'hud.no_selection': {
        'en': 'No selection',
        'ru': 'Ничего не выделено',
    },
    'hud.fps': {
        'en': 'FPS: {fps}',
        'ru': 'FPS: {fps}',
    },
    'hud.resource_titan': {'en': 'Titan', 'ru': 'Титан'},
    'hud.resource_plasma': {'en': 'Plasma', 'ru': 'Плазма'},
    'hud.resource_supply': {'en': 'Supply', 'ru': 'Лимит'},
    'hud.command_console': {'en': 'COMMAND CONSOLE', 'ru': 'КОМАНДНАЯ КОНСОЛЬ'},
    'hud.action_bay': {'en': 'ACTION BAY', 'ru': 'ПАНЕЛЬ ДЕЙСТВИЙ'},
    'hud.no_selection_hint': {
        'en': 'Select a unit or structure to issue orders.',
        'ru': 'Выделите юнит или постройку, чтобы отдавать приказы.',
    },
    'hud.no_selection_hint_line1': {
        'en': 'Select a unit or structure',
        'ru': 'Выделите юнит или постройку',
    },
    'hud.no_selection_hint_line2': {
        'en': 'to issue orders.',
        'ru': 'чтобы отдавать приказы.',
    },
    'hud.tip_select': {'en': 'LMB  SELECT', 'ru': 'ЛКМ  ВЫБРАТЬ'},
    'hud.tip_attack': {'en': 'A  ATTACK-MOVE', 'ru': 'A  АТАКА-МУВ'},
    'hud.tip_chat': {'en': 'ENTER  COMMS', 'ru': 'ENTER  ЧАТ'},
    'hud.orders': {'en': 'SQUAD ORDERS', 'ru': 'ПРИКАЗЫ ОТРЯДУ'},
    'hud.order_move': {'en': 'RMB  MOVE', 'ru': 'ПКМ  ДВИЖЕНИЕ'},
    'hud.order_attack': {'en': 'A  ENGAGE', 'ru': 'A  АТАКА'},
    'hud.order_stance': {'en': 'T  STANCE', 'ru': 'T  СТОЙКА'},

    # ============================
    # UPGRADE PICKER
    # ============================
    'upgrade.choose': {
        'en': 'Choose an Upgrade!',
        'ru': 'Выберите улучшение!',
    },
    'upgrade.replace_slot': {
        'en': 'Replace which slot?',
        'ru': 'Какой слот заменить?',
    },
    'upgrade.skip': {
        'en': 'Skip (+{amount} Titan)',
        'ru': 'Пропустить (+{amount} Титан)',
    },
    'upgrade.tier': {
        'en': 'Tier {tier}',
        'ru': 'Уровень {tier}',
    },
    'upgrade.click_replace': {
        'en': 'Click to replace',
        'ru': 'Нажмите для замены',
    },
    'upgrade.cancel': {
        'en': 'Cancel',
        'ru': 'Отмена',
    },

    # ============================
    # UPGRADE NAMES & DESCRIPTIONS
    # ============================
    'upgrade.Industrialization': {'en': 'Industrialization', 'ru': 'Индустриализация'},
    'upgrade.Industrialization.desc': {'en': 'Workers build 30% faster', 'ru': 'Рабочие строят на 30% быстрее'},
    'upgrade.ForcedMarch': {'en': 'Forced March', 'ru': 'Форсированный марш'},
    'upgrade.ForcedMarch.desc': {'en': 'Infantry moves 20% faster', 'ru': 'Пехота двигается на 20% быстрее'},
    'upgrade.EconomicBlueprints': {'en': 'Economic Blueprints', 'ru': 'Экономические чертежи'},
    'upgrade.EconomicBlueprints.desc': {'en': 'All buildings cost 15% less', 'ru': 'Все здания дешевле на 15%'},
    'upgrade.ReconData': {'en': 'Recon Data', 'ru': 'Данные разведки'},
    'upgrade.ReconData.desc': {'en': 'Vision range +50%', 'ru': 'Дальность обзора +50%'},
    'upgrade.SteelHelmets': {'en': 'Steel Helmets', 'ru': 'Стальные каски'},
    'upgrade.SteelHelmets.desc': {'en': 'Infantry HP +15%', 'ru': 'Здоровье пехоты +15%'},
    'upgrade.DeepDrilling': {'en': 'Deep Drilling', 'ru': 'Глубокое бурение'},
    'upgrade.DeepDrilling.desc': {'en': 'Workers bring +20% more plasma', 'ru': 'Рабочие приносят на 20% больше плазмы'},
    'upgrade.Mobilization': {'en': 'Mobilization', 'ru': 'Мобилизация'},
    'upgrade.Mobilization.desc': {'en': 'Barracks production +35% faster', 'ru': 'Производство в казармах на 35% быстрее'},
    'upgrade.Tempering': {'en': 'Tempering', 'ru': 'Закалка'},
    'upgrade.Tempering.desc': {'en': 'Buildings auto-repair 1% HP/sec out of combat', 'ru': 'Здания восстанавливают 1% ОЗ/сек вне боя'},
    'upgrade.CamoNets': {'en': 'Camo Nets', 'ru': 'Маскировочные сети'},
    'upgrade.CamoNets.desc': {'en': 'Turrets visible to enemy only at close range', 'ru': 'Турели видны врагу только вблизи'},
    'upgrade.BulkPurchase': {'en': 'Bulk Purchase', 'ru': 'Оптовая закупка'},
    'upgrade.BulkPurchase.desc': {'en': 'Supply from depots +50%', 'ru': 'Снабжение от складов +50%'},
    'upgrade.ReactiveAmmo': {'en': 'Reactive Ammo', 'ru': 'Реактивные боеприпасы'},
    'upgrade.ReactiveAmmo.desc': {'en': 'Vehicle attack range +25%', 'ru': 'Дальность атаки техники +25%'},
    'upgrade.FieldHospital': {'en': 'Field Hospital', 'ru': 'Полевой госпиталь'},
    'upgrade.FieldHospital.desc': {'en': 'Units regen 2% HP/sec after 5s out of combat', 'ru': 'Юниты восстанавливают 2% ОЗ/сек после 5 сек вне боя'},
    'upgrade.TitaniumAlloy': {'en': 'Titanium Alloy', 'ru': 'Титановый сплав'},
    'upgrade.TitaniumAlloy.desc': {'en': 'Heavy vehicles ignore first 10 damage', 'ru': 'Тяжёлая техника игнорирует первые 10 ед. урона'},
    'upgrade.BlackMarket': {'en': 'Black Market', 'ru': 'Чёрный рынок'},
    'upgrade.BlackMarket.desc': {'en': '+15 Titan every 10 seconds', 'ru': '+15 Титана каждые 10 секунд'},
    'upgrade.ExplosiveDeath': {'en': 'Explosive Death', 'ru': 'Взрывная смерть'},
    'upgrade.ExplosiveDeath.desc': {'en': 'Your units explode on death dealing AoE damage', 'ru': 'Ваши юниты взрываются при гибели, нанося урон по площади'},
    'upgrade.OneForAll': {'en': 'One For All', 'ru': 'Один за всех'},
    'upgrade.OneForAll.desc': {'en': '+2% armor per nearby allied unit', 'ru': '+2% брони за каждого союзника рядом'},
    'upgrade.LaserTargeting': {'en': 'Laser Targeting', 'ru': 'Лазерное наведение'},
    'upgrade.LaserTargeting.desc': {'en': '+30% damage vs High Ground units', 'ru': '+30% урона по юнитам на возвышенности'},
    'upgrade.CriticalOverheat': {'en': 'Critical Overheat', 'ru': 'Критический перегрев'},
    'upgrade.CriticalOverheat.desc': {'en': 'Every 4th attack deals 200% damage', 'ru': 'Каждая 4-я атака наносит 200% урона'},
    'upgrade.SpyNetwork': {'en': 'Spy Network', 'ru': 'Шпионская сеть'},
    'upgrade.SpyNetwork.desc': {'en': 'Minimap reveals fully every 2 minutes for 5 sec', 'ru': 'Миникарта раскрывается полностью каждые 2 мин на 5 сек'},
    'upgrade.ScrapCollection': {'en': 'Scrap Collection', 'ru': 'Сбор лома'},
    'upgrade.ScrapCollection.desc': {'en': 'Destroying enemies refunds 25% of their cost', 'ru': 'Уничтожение врагов возвращает 25% их стоимости'},
    'upgrade.NaniteVampirism': {'en': 'Nanite Vampirism', 'ru': 'Нанитный вампиризм'},
    'upgrade.NaniteVampirism.desc': {'en': '25% of damage dealt heals your units', 'ru': '25% нанесённого урона исцеляет ваших юнитов'},
    'upgrade.NuclearProtocol': {'en': 'Nuclear Protocol', 'ru': 'Ядерный протокол'},
    'upgrade.NuclearProtocol.desc': {'en': 'Every 10th siege attack creates mini-nuke', 'ru': 'Каждая 10-я осадная атака создаёт мини-ядерный взрыв'},
    'upgrade.AbsoluteShield': {'en': 'Absolute Shield', 'ru': 'Абсолютный щит'},
    'upgrade.AbsoluteShield.desc': {'en': 'HQ and turrets get 1000 shield (60s recharge)', 'ru': 'Штаб и турели получают 1000 ед. щита (перезарядка 60 сек)'},
    'upgrade.Overclocking': {'en': 'Overclocking', 'ru': 'Разгон'},
    'upgrade.Overclocking.desc': {'en': 'Attack speed +40%, but take +10% damage', 'ru': 'Скорость атаки +40%, но получаемый урон +10%'},
    'upgrade.AirSupremacy': {'en': 'Air Supremacy', 'ru': 'Воздушное превосходство'},
    'upgrade.AirSupremacy.desc': {'en': 'Aircraft 40% cheaper and 30% faster', 'ru': 'Авиация на 40% дешевле и на 30% быстрее'},
    'upgrade.Cloning': {'en': 'Cloning', 'ru': 'Клонирование'},
    'upgrade.Cloning.desc': {'en': '20% chance to produce 2 units for price of 1', 'ru': '20% шанс произвести 2 юнита по цене 1'},
    'upgrade.KamikazeDrones': {'en': 'Kamikaze Drones', 'ru': 'Дроны-камикадзе'},
    'upgrade.KamikazeDrones.desc': {'en': 'Destroyed buildings spawn 3 attack drones', 'ru': 'Уничтоженные здания порождают 3 атакующих дрона'},
    'upgrade.OrbitalStrike': {'en': 'Orbital Strike', 'ru': 'Орбитальный удар'},
    'upgrade.OrbitalStrike.desc': {'en': 'Call a laser strike anywhere every 3 minutes', 'ru': 'Вызвать лазерный удар в любую точку каждые 3 минуты'},
    'upgrade.EnergyDrain': {'en': 'Energy Drain', 'ru': 'Энергетический вампиризм'},
    'upgrade.EnergyDrain.desc': {'en': 'Your attacks drain enemy resources', 'ru': 'Ваши атаки отнимают ресурсы врага'},
    'upgrade.UnlimitedControl': {'en': 'Unlimited Control', 'ru': 'Безграничный контроль'},
    'upgrade.UnlimitedControl.desc': {'en': 'Max supply increased from 200 to 300', 'ru': 'Максимальное снабжение увеличено с 200 до 300'},

    # ============================
    # MISC
    # ============================
    'misc.completed': {
        'en': 'Completed',
        'ru': 'Завершено',
    },
    'misc.building': {
        'en': 'Building...',
        'ru': 'Строительство...',
    },
    'misc.training': {
        'en': 'Training...',
        'ru': 'Обучение...',
    },
    'misc.miss': {
        'en': 'MISS',
        'ru': 'ПРОМАХ',
    },
    'misc.player': {
        'en': 'Player {num}',
        'ru': 'Игрок {num}',
    },
    'menu.version_hint': {
        'en': 'v0.1.0 alpha  |  Press Enter for quick start',
        'ru': 'v0.1.0 альфа  |  Enter — быстрый старт',
    },
}

# Текущий язык
_current_lang = None


def get_lang():
    """Получить текущий язык."""
    global _current_lang
    if _current_lang:
        return _current_lang
    lang = game_settings.get('language')
    if lang in ('en', 'ru'):
        _current_lang = lang
        return lang
    return 'en'  # fallback


def set_lang(lang):
    """Установить текущий язык и сохранить."""
    global _current_lang
    _current_lang = lang
    game_settings.set('language', lang)
    game_settings.save()


def t(key, default=None, **kwargs):
    """Получить перевод по ключу. Поддерживает форматирование через kwargs.

    default: что вернуть, если ключа нет (раньше вызывающие передавали
    default=..., но параметра не было — он уходил в kwargs форматирования
    и отсутствующий ключ возвращал сырой key вместо запасного текста).
    """
    lang = get_lang()
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return default if default is not None else key  # fallback
    text = entry.get(lang, entry.get('en', key))
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError):
            pass
    return text


# Отображаемое имя юнита (unit.name) → ключ перевода (имя класса), если они различаются
_UNIT_KEY_ALIASES = {
    'Battle Tank': 'Tank',
    'Exo Soldier': 'ExoSoldier',
    'Rocket Soldier': 'RocketSoldier',
    'Mech Walker': 'MechWalker',
    'Mobile AA': 'MobileAA',
    'Siege Artillery': 'SiegeTank',
    'Attack Helicopter': 'AttackHelicopter',
    'Scout Drone': 'ScoutDrone',
    'Mine Layer': 'MineDrone',
    'Psi Operative': 'PsiUnit',
}


def t_unit(name):
    """Перевести имя юнита (принимает и имя класса, и отображаемое имя)."""
    key_name = _UNIT_KEY_ALIASES.get(name, name)
    key = f'unit.{key_name}'
    return t(key) if key in TRANSLATIONS else name


def t_building(name):
    """Перевести имя здания."""
    # Убираем пробелы для ключа
    key = f'building.{name.replace(" ", "")}'
    return t(key) if key in TRANSLATIONS else name


def needs_language_selection():
    """Нужно ли показать экран выбора языка (первый запуск)."""
    lang = game_settings.get('language')
    return not lang or lang not in ('en', 'ru')
