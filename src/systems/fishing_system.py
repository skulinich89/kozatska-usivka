import random
from dataclasses import dataclass
from src.core.interfaces import Season
from src.core.event_bus import EventBus
from src.graphics.texture_factory import TextureFactory


@dataclass(frozen=True)
class FishSpecies:
    fish_id: str
    name: str
    min_weight_kg: float
    max_weight_kg: float
    base_price_per_kg: int
    rarity: int  # 1 .. 5
    body_color: tuple[int, int, int]
    fin_color: tuple[int, int, int]


@dataclass
class CaughtFish:
    species: FishSpecies
    weight_kg: float
    price_talers: int
    illustration_texture: object


FISH_CATALOG: dict[str, FishSpecies] = {
    "loach": FishSpecies("loach", "В'юн річковий", 0.15, 0.45, 14, 2, (135, 108, 62), (95, 75, 42)),
    "pike": FishSpecies("pike", "Щука звичайна", 1.20, 6.50, 12, 4, (82, 112, 74), (145, 95, 65)),
    "gold_crucian": FishSpecies("gold_crucian", "Карась золотий", 0.40, 1.80, 18, 3, (218, 168, 42), (195, 82, 35)),
    "carp": FishSpecies("carp", "Короп дзеркальний", 1.50, 8.00, 11, 3, (168, 132, 72), (155, 78, 45)),
    "tench": FishSpecies("tench", "Лин озерний", 0.60, 2.90, 15, 3, (68, 92, 54), (55, 72, 44)),
    "rudd": FishSpecies("rudd", "Краснопірка", 0.20, 0.85, 9, 1, (175, 182, 178), (205, 52, 42)),
    "roach": FishSpecies("roach", "Плотва звичайна", 0.18, 0.75, 8, 1, (168, 176, 182), (185, 85, 55)),
    "crayfish": FishSpecies("crayfish", "Рак річковий", 0.12, 0.35, 28, 5, (165, 48, 35), (145, 38, 28)),
    "crucian": FishSpecies("crucian", "Карась сріблястий", 0.30, 1.40, 10, 1, (175, 178, 165), (135, 125, 105)),
}


class SeasonalFishingStrategy:
    SEASON_WEIGHTS: dict[Season, dict[str, int]] = {
        Season.WINTER: {"loach": 42, "pike": 38, "gold_crucian": 12, "roach": 8},
        Season.SUMMER: {"carp": 34, "tench": 30, "gold_crucian": 28, "pike": 8},
        Season.AUTUMN: {"crucian": 28, "rudd": 28, "roach": 32, "crayfish": 12},
        Season.SPRING: {"crucian": 48, "carp": 42, "rudd": 10},
    }

    def pick_species(self, season: Season) -> FishSpecies:
        pool = self.SEASON_WEIGHTS[season]
        chosen_id = random.choices(list(pool.keys()), weights=list(pool.values()), k=1)[0]
        return FISH_CATALOG[chosen_id]


class FishingMinigameSession:
    """
    Збалансована міні-гра риболовлі:
    - Надійний старт (progress = 0.48), широка зелена зона, плавний рух риби,
      щоб риболовля була приємною, але залежала від рідкості риби та навику риболовлі.
    """

    def __init__(self, target_species: FishSpecies, fishing_skill: int):
        self.target_species = target_species
        self.fishing_skill = fishing_skill
        base_zone = 0.46 - (target_species.rarity - 1) * 0.045
        self.zone_width = max(0.22, min(0.62, base_zone + (fishing_skill - 1) * 0.045))
        self.zone_pos = 0.50
        self.fish_pos = 0.50
        self.fish_vel = 0.22
        self.progress = 0.48
        self._dir_timer = 1.0

    def update(self, dt: float, holding_pull: bool) -> str:
        # Плавне керування поплавком
        if holding_pull:
            self.zone_pos = min(1.0 - self.zone_width / 2, self.zone_pos + dt * 0.85)
        else:
            self.zone_pos = max(self.zone_width / 2, self.zone_pos - dt * 0.72)

        # Плавний рух риби залежно від рідкості та навику риболовлі
        self._dir_timer -= dt
        if self._dir_timer <= 0:
            self._dir_timer = random.uniform(0.7, 1.4)
            speed = max(0.12, (0.18 + self.target_species.rarity * 0.09) - (self.fishing_skill - 1) * 0.025)
            self.fish_vel = random.choice([-1, 1]) * speed

        self.fish_pos += self.fish_vel * dt
        if self.fish_pos <= 0.10:
            self.fish_pos = 0.10
            self.fish_vel = abs(self.fish_vel)
        elif self.fish_pos >= 0.90:
            self.fish_pos = 0.90
            self.fish_vel = -abs(self.fish_vel)

        in_zone = abs(self.fish_pos - self.zone_pos) <= (self.zone_width / 2 + 0.02)
        if in_zone:
            self.progress += dt * (0.36 + self.fishing_skill * 0.04)
        else:
            self.progress -= dt * max(0.08, 0.14 + self.target_species.rarity * 0.02 - self.fishing_skill * 0.01)

        if self.progress >= 1.0:
            return "CAUGHT"
        if self.progress <= 0.0:
            return "ESCAPED"
        return "ACTIVE"


class FishingSystem:
    def __init__(self, event_bus: EventBus, strategy: SeasonalFishingStrategy | None = None):
        self.event_bus = event_bus
        self.strategy = strategy or SeasonalFishingStrategy()
        self.active_session: FishingMinigameSession | None = None

    def start_minigame(self, current_season: Season, fishing_skill: int) -> FishingMinigameSession:
        species = self.strategy.pick_species(current_season)
        self.active_session = FishingMinigameSession(species, fishing_skill)
        return self.active_session

    def finalize_catch(self, species: FishSpecies) -> CaughtFish:
        weight = round(random.uniform(species.min_weight_kg, species.max_weight_kg), 2)
        price = max(4, round(weight * species.base_price_per_kg))
        tex = TextureFactory.create_fish_illustration(species.fish_id, species.body_color, species.fin_color)
        caught = CaughtFish(species=species, weight_kg=weight, price_talers=price, illustration_texture=tex)
        self.active_session = None
        self.event_bus.publish("FISH_CAUGHT", caught)
        return caught

    def cancel_minigame(self) -> None:
        self.active_session = None
