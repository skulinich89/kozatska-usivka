from enum import Enum


class Season(Enum):
    WINTER = "Зима"
    SPRING = "Весна"
    SUMMER = "Літо"
    AUTUMN = "Осінь"


class IInteractable:
    def get_prompt(self) -> str:
        raise NotImplementedError

    def interact(self, player) -> None:
        raise NotImplementedError


class ISeasonalObserver:
    def on_season_changed(self, new_season: Season) -> None:
        raise NotImplementedError
