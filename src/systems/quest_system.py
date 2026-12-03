from dataclasses import dataclass
from src.core.interfaces import Season
from src.core.event_bus import EventBus


@dataclass
class Quest:
    quest_id: str
    title: str
    giver: str
    description: str
    target_item: str
    required_count: int
    current_count: int = 0
    reward_talers: int = 20
    reward_item: str | None = None
    accepted: bool = False
    completed: bool = False
    turned_in: bool = False


class QuestFactory:
    @staticmethod
    def create_shepherd_berry_quest(season: Season) -> Quest:
        seasonal_berries = {
            Season.SPRING: ("яблука весняні", "apple", 3, 22),
            Season.SUMMER: ("малину садову", "raspberry", 3, 25),
            Season.AUTUMN: ("чорну смородину", "currant", 3, 28),
            Season.WINTER: ("груші сушені", "pear", 2, 35),
        }
        berry_name, item_key, qty, reward = seasonal_berries[season]
        return Quest(
            quest_id=f"shepherd_berries_{season.name.lower()}",
            title=f"Сезонний гостинець ({season.value})",
            giver="Пастух Грицько",
            description=f"Збери {qty} кошиків плодів ({berry_name}) у саду для пастуха.",
            target_item=item_key,
            required_count=qty,
            reward_talers=reward,
        )

    @staticmethod
    def create_npc_quest_pool() -> dict[str, list[Quest]]:
        return {
            "Баба Вівдя": [
                Quest(
                    "vivdia_clean_coop",
                    "1. Прибрати курник",
                    "Баба Вівдя",
                    "Прибери 3 купки посліду та пір'я біля курника [E].",
                    "coop_cleaned",
                    3,
                    reward_talers=16,
                    reward_item="kulesh",
                ),
                Quest(
                    "vivdia_feed_millet",
                    "2. Погодувати курей просом",
                    "Баба Вівдя",
                    "Насип проса в годівницю біля курника [E].",
                    "chickens_fed",
                    1,
                    reward_talers=18,
                ),
                Quest(
                    "vivdia_collect_eggs",
                    "3. Зібрати свіжі яйця",
                    "Баба Вівдя",
                    "Збери 4 яйця у гніздах біля курника [E].",
                    "egg",
                    4,
                    reward_talers=22,
                ),
                Quest(
                    "vivdia_pluck_feathers",
                    "4. Зарізати курку та обпатрати пір'я",
                    "Баба Вівдя",
                    "Заріж одну курку в загоні та обпатрай пір'я [E].",
                    "feathers",
                    1,
                    reward_talers=30,
                    reward_item="borscht",
                ),
            ],
            "Пастух Грицько": [
                Quest(
                    "shepherd_milk_cows",
                    "Подоїти корів на фермі",
                    "Пастух Грицько",
                    "Візьми у руку Відро (коліщатко миші) та подої 3 корів у загоні [E].",
                    "cow_milked",
                    3,
                    reward_talers=28,
                ),
                Quest(
                    "shepherd_hay_barn",
                    "Наповнити стодолу сіном",
                    "Пастух Грицько",
                    "Збери сіно з сушарок-оборогів [E] та поклади 4 оберемки у Стодолу [E].",
                    "hay_stored",
                    4,
                    reward_talers=32,
                ),
                Quest(
                    "shepherd_manure",
                    "Прибирання біля корів",
                    "Пастух Грицько",
                    "Збери 3 купки коров'ячого гною на фермі [E].",
                    "manure",
                    3,
                    reward_talers=24,
                ),
            ],
            "Лісник Омелько": [
                Quest(
                    "forester_wood",
                    "Дрова з лісу (дуб, сосна, ялина, акація)",
                    "Лісник Омелько",
                    "Нарубай 4 оберемки дров у далекому лісі [E].",
                    "wood",
                    4,
                    reward_talers=26,
                ),
                Quest(
                    "forester_wolves",
                    "Захист від вовків",
                    "Лісник Омелько",
                    "Знищ 2 вовків у далекому лісі [E].",
                    "wolf_hunted",
                    2,
                    reward_talers=40,
                ),
            ],
            "Сотник Богун": [
                Quest(
                    "sotnyk_bandits",
                    "Зачистка від розбійників (Нагорода: Козацька шабля)",
                    "Сотник Богун",
                    "Знешкодь 2 розбійників у лісі [E]. Нагорода: Козацька шабля гартована!",
                    "bandit_defeated",
                    2,
                    reward_talers=45,
                    reward_item="cossack_saber",
                ),
                Quest(
                    "sotnyk_wolves_elite",
                    "Полювання на вовчу зграю (Нагорода: Дамаська шабля)",
                    "Сотник Богун",
                    "Знищ 3 лісових вовків [E]. Нагорода: Дамаська шабля Сотника (Вищий ґатунок)!",
                    "wolf_hunted",
                    3,
                    reward_talers=65,
                    reward_item="hetman_saber",
                ),
                Quest(
                    "sotnyk_fish",
                    "Юшка для козацької сотні",
                    "Сотник Богун",
                    "Злови 3 рибини з причалу на річці [F або E].",
                    "fish_caught",
                    3,
                    reward_talers=30,
                ),
            ],
            "Панотець Онуфрій": [
                Quest(
                    "priest_water",
                    "Вода для освячення",
                    "Панотець Онуфрій",
                    "Принеси 3 відра води з криниці для храму.",
                    "water_bucket",
                    3,
                    reward_talers=18,
                ),
                Quest(
                    "priest_candles",
                    "Воскові свічки",
                    "Панотець Онуфрій",
                    "Виліпи 4 свічки для служби.",
                    "wax_candle",
                    4,
                    reward_talers=24,
                ),
            ],
            "Пан Ярема": [
                Quest(
                    "lord_apples",
                    "Податок до панського столу",
                    "Пан Ярема",
                    "Принеси 3 кошики яблук із саду.",
                    "apple",
                    3,
                    reward_talers=40,
                ),
            ],
        }


class QuestManager:
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self._npc_pools = QuestFactory.create_npc_quest_pool()
        self._preview_indices: dict[str, int] = {}
        self.event_bus.subscribe("ITEM_COLLECTED", self._on_item_collected)
        self.event_bus.subscribe("SEASON_CHANGED", self._on_season_changed)

    def _get_pool_for_npc(self, npc_name: str, current_season: Season) -> list[Quest]:
        pool = list(self._npc_pools.get(npc_name, []))
        if npc_name == "Пастух Грицько":
            seasonal_id = f"shepherd_berries_{current_season.name.lower()}"
            existing = next((q for q in pool if q.quest_id == seasonal_id), None)
            if not existing:
                new_sq = QuestFactory.create_shepherd_berry_quest(current_season)
                self._npc_pools[npc_name].append(new_sq)
                pool.append(new_sq)
        return [q for q in pool if not q.turned_in]

    @property
    def active_quests(self) -> list[Quest]:
        res = []
        for q_list in self._npc_pools.values():
            for q in q_list:
                if q.accepted and not q.turned_in:
                    res.append(q)
        return res

    def check_auto_turn_in(self, npc_name: str) -> Quest | None:
        for q in self._npc_pools.get(npc_name, []):
            if q.accepted and q.completed and not q.turned_in:
                q.turned_in = True
                self.event_bus.publish("QUEST_TURNED_IN", q)
                self.event_bus.publish("QUEST_UPDATED", self.active_quests)
                return q
        return None

    def get_current_offer(self, npc_name: str, current_season: Season) -> tuple[Quest | None, int, int]:
        pool = self._get_pool_for_npc(npc_name, current_season)
        if not pool:
            return None, 0, 0
        idx = self._preview_indices.get(npc_name, 0) % len(pool)
        self._preview_indices[npc_name] = idx
        return pool[idx], idx + 1, len(pool)

    def cycle_next_offer(self, npc_name: str, current_season: Season) -> tuple[Quest | None, int, int]:
        pool = self._get_pool_for_npc(npc_name, current_season)
        if not pool:
            return None, 0, 0
        idx = (self._preview_indices.get(npc_name, 0) + 1) % len(pool)
        self._preview_indices[npc_name] = idx
        return pool[idx], idx + 1, len(pool)

    def accept_current_offer(self, npc_name: str, current_season: Season) -> Quest | None:
        quest, _, _ = self.get_current_offer(npc_name, current_season)
        if quest and not quest.accepted:
            quest.accepted = True
            self.event_bus.publish("QUEST_UPDATED", self.active_quests)
        return quest

    def _on_season_changed(self, new_season: Season) -> None:
        self.event_bus.publish("QUEST_UPDATED", self.active_quests)

    def _on_item_collected(self, item_key: str) -> None:
        for q in self.active_quests:
            if not q.completed and q.target_item == item_key:
                q.current_count += 1
                if q.current_count >= q.required_count:
                    q.completed = True
                    self.event_bus.publish(
                        "NOTIFY",
                        f"Завдання «{q.title}» виконано! Поверніться до {q.giver} [E], щоб здати.",
                    )
        self.event_bus.publish("QUEST_UPDATED", self.active_quests)
