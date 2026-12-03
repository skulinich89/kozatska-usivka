from src.core.interfaces import Season, ISeasonalObserver
from src.core.event_bus import EventBus


class TimeSeasonManager:
    DAY_CYCLE_SECONDS = 45 * 60
    SEASON_DURATION_SECONDS = 7 * 3600

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self._season_order = [Season.SPRING, Season.SUMMER, Season.AUTUMN, Season.WINTER]
        self._season_index = 1  # Літо
        self.season_timer = 0.0
        self.day_timer = self.DAY_CYCLE_SECONDS * 0.35
        self._observers: list[ISeasonalObserver] = []

    @property
    def current_season(self) -> Season:
        return self._season_order[self._season_index]

    @property
    def hour_of_day(self) -> float:
        return (self.day_timer / self.DAY_CYCLE_SECONDS) * 24.0

    @property
    def is_night(self) -> bool:
        h = self.hour_of_day
        return h >= 20.0 or h < 5.5

    @property
    def is_fair_open(self) -> bool:
        h = self.hour_of_day
        return 6.0 <= h <= 19.5

    @property
    def is_tavern_open(self) -> bool:
        h = self.hour_of_day
        return h >= 18.0 or h <= 8.5

    def register_observer(self, observer: ISeasonalObserver) -> None:
        self._observers.append(observer)

    def advance_hours(self, hours: float) -> None:
        dt = (hours / 24.0) * self.DAY_CYCLE_SECONDS
        self.update(dt)

    def update(self, dt: float) -> None:
        self.day_timer = (self.day_timer + dt) % self.DAY_CYCLE_SECONDS
        self.season_timer += dt
        if self.season_timer >= self.SEASON_DURATION_SECONDS:
            self.season_timer -= self.SEASON_DURATION_SECONDS
            self.advance_season()

    def advance_season(self) -> None:
        self._season_index = (self._season_index + 1) % len(self._season_order)
        new_season = self.current_season
        for obs in self._observers:
            obs.on_season_changed(new_season)
        self.event_bus.publish("SEASON_CHANGED", new_season)
