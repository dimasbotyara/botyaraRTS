"""
botyaraRTS - systems/economy.py
Экономическая система: ресурсы, лимит населения, игрок.
"""
from settings import *


class PlayerState:
    """Состояние одного игрока."""

    def __init__(self, player_id, start_titan=STARTING_TITAN,
                 start_plasma=STARTING_PLASMA):
        self.player_id = player_id
        self.titan = start_titan
        self.plasma = start_plasma
        self.current_supply = 0
        self.max_supply = STARTING_SUPPLY
        self.supply_cap = MAX_SUPPLY

        # Множитель добычи (handicap/бонус сложности ИИ)
        self.income_mult = 1.0

        # Статистика
        self.total_titan_mined = 0
        self.total_plasma_mined = 0
        self.units_produced = 0
        self.units_lost = 0
        self.buildings_built = 0
        self.buildings_lost = 0

        # Улучшения
        self.active_upgrades = []  # до 3 штук
        self.upgrade_bonuses = {}  # {'worker_speed': 1.3, 'infantry_hp': 1.15, ...}

        # Таймеры пассивных эффектов (каждый игрок — свои; раньше
        # passive_income крутился от общего таймера GameState и при
        # двух игроках с доходом платил вдвое чаще и не тому игроку)
        self.passive_income_timer = 0.0
        self.spy_timer = 0.0

        # Исследования
        self.research = {
            'infantry_attack': 0,  # +1/+2/+3
            'infantry_armor': 0,
            'vehicle_attack': 0,
            'vehicle_armor': 0,
            'vehicle_speed': 0,
        }

        # Сетевые данные
        self.name = f"Player {player_id + 1}"
        self.color_index = player_id
        self.is_defeated = False

    def can_afford(self, titan_cost, plasma_cost=0):
        """Хватает ли ресурсов?"""
        return self.titan >= titan_cost and self.plasma >= plasma_cost

    def spend(self, titan_cost, plasma_cost=0):
        """Потратить ресурсы."""
        if not self.can_afford(titan_cost, plasma_cost):
            return False
        self.titan -= titan_cost
        self.plasma -= plasma_cost
        return True

    def add_titan(self, amount):
        """Зачислить добытый титан (с учётом множителя сложности ИИ)."""
        gain = max(0, int(amount * self.income_mult))
        self.titan += gain
        self.total_titan_mined += gain

    def add_plasma(self, amount):
        """Зачислить добытую плазму (с учётом множителя сложности ИИ)."""
        gain = max(0, int(amount * self.income_mult))
        self.plasma += gain
        self.total_plasma_mined += gain

    def recalculate_supply(self, buildings):
        """Пересчитать лимит населения от зданий."""
        total = 0
        # Улучшение Bulk Purchase: склады дают +50% (бонус раньше нигде
        # не читался, карточка была пустой)
        supply_bonus = self.get_upgrade_bonus('supply_bonus', 1.0)
        for building in buildings:
            if building.player_id == self.player_id and building.is_completed and building.alive:
                provided = building.supply_provided
                if getattr(building, 'name', '') == 'Supply Depot' \
                        and supply_bonus != 1.0:
                    provided = int(provided * supply_bonus)
                total += provided
        self.max_supply = min(total, self.supply_cap)

    def recalculate_current_supply(self, units, buildings=None):
        """Пересчитать текущее использование supply.

        Учитывает не только живых юнитов, но и юнитов в очередях
        производства: раньше пересчёт раз в тик стирал ручной инкремент
        из queue_unit, и лимит можно было обойти очередями.
        """
        total = 0
        for unit in units:
            if unit.player_id == self.player_id and unit.alive:
                total += unit.supply_cost
        if buildings:
            for building in buildings:
                if building.player_id != self.player_id or not building.alive:
                    continue
                for item in getattr(building, 'production_queue', []):
                    if isinstance(item, dict):
                        total += item.get('supply_cost', 0)
                    else:  # легаси-кортеж (unit_class, build_time, elapsed)
                        total += item[0](0, 0).supply_cost
        self.current_supply = total

    def get_upgrade_bonus(self, key, default=1.0):
        """Получить множитель от улучшений."""
        return self.upgrade_bonuses.get(key, default)

    def serialize(self):
        return {
            'player_id': self.player_id,
            'titan': self.titan,
            'plasma': self.plasma,
            'current_supply': self.current_supply,
            'max_supply': self.max_supply,
            'name': self.name,
            'active_upgrades': [u.id for u in self.active_upgrades],
        }
