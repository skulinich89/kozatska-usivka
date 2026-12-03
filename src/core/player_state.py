from dataclasses import dataclass, field
from src.core.event_bus import EventBus


@dataclass(frozen=True)
class ItemDef:
    item_id: str
    name: str
    category: str  # 'resource', 'food', 'gear', 'weapon', 'ammo'
    buy_price: int
    sell_price: int
    hp_restore: int = 0
    stamina_restore: int = 0
    bonus_max_hp: int = 0
    bonus_max_stamina: int = 0
    bonus_armor: int = 0
    bonus_fishing: int = 0
    bonus_hunting: int = 0
    bonus_archery: int = 0
    bonus_melee: int = 0
    weapon_damage: int = 0
    is_ranged: bool = False
    description: str = ""


ITEM_CATALOG: dict[str, ItemDef] = {
    # --- РЕСУРСИ ТА ЗЕРНОВІ КУЛЬТУРИ ---
    "wood": ItemDef("wood", "Дрова", "resource", 4, 2, description="Рубана деревина."),
    "grass": ItemDef("grass", "Свіжа трава", "resource", 3, 2, stamina_restore=6, description="Скошена трава біля річки (коса/серп)."),
    "alfalfa": ItemDef("alfalfa", "Люцерна", "resource", 5, 3, description="Кормова люцерна з поля."),
    "straw": ItemDef("straw", "Солома", "resource", 3, 2, description="Суха солома зі збіжжя для худоби та покрівлі."),
    "grain": ItemDef("grain", "Зерно добірне", "resource", 6, 4, description="Обмолочене зерно для млина й господарства."),
    "hemp": ItemDef("hemp", "Коноплі", "resource", 7, 4, description="Волокно конопель для мотузок і тканини."),
    "blackberry": ItemDef("blackberry", "Ожина лісова", "food", 7, 4, hp_restore=14, stamina_restore=16, description="Солодка лісова ожина (+14 HP, +16 Стаміни)."),
    "mushrooms": ItemDef("mushrooms", "Лісові гриби", "food", 9, 5, hp_restore=16, stamina_restore=18, description="Ароматні гриби з лісу (+16 HP, +18 Стаміни)."),
    "st_johns_wort": ItemDef("st_johns_wort", "Звіробій", "food", 8, 5, hp_restore=20, stamina_restore=14, description="Цілюща трава звіробій (+20 HP, +14 Стаміни)."),
    "flax": ItemDef("flax", "Льон", "resource", 9, 5, description="Стебла льону для прядіння й полотна."),
    "hare_pelt": ItemDef("hare_pelt", "Шкурка зайця", "resource", 14, 9, description="М'яка заяча шкурка з полювання."),
    "fox_pelt": ItemDef("fox_pelt", "Хутро лисиці", "resource", 28, 18, description="Цінне руде лисяче хутро."),
    "sunflower": ItemDef("sunflower", "Сонях", "resource", 6, 4, stamina_restore=10, description="Соняшникові квіти та насіння."),
    "poppy": ItemDef("poppy", "Мак", "resource", 8, 5, hp_restore=8, description="Сільський мак для випічки."),

    "iron_scrap": ItemDef("iron_scrap", "Брухт заліза", "resource", 6, 3, description="Шматок металу для крафту інструментів."),
    "hay": ItemDef("hay", "Сухе сіно", "resource", 5, 3, description="Сіно для худоби."),
    "manure": ItemDef("manure", "Коров'ячий гній", "resource", 4, 2, description="Коров'ячий гній для гнійника або поля."),
    "chicken_droppings": ItemDef("chicken_droppings", "Курячий послід", "resource", 4, 2, description="Курячий послід із курника для гнійника."),
    "spoiled_food": ItemDef("spoiled_food", "Зіпсована їжа", "resource", 1, 1, description="Зіпсовані харчі — можна викинути у гнійник на перегній."),
    "humus": ItemDef("humus", "Перегній (добриво)", "resource", 10, 6, description="Перепрілий родючий перегній із гнійника. Підживлює поля!"),
    "water_bucket": ItemDef("water_bucket", "Відро з водою", "resource", 6, 3, stamina_restore=15, description="Відро чистої криничної води з журавля."),
    "feathers": ItemDef("feathers", "Куряче пір'я", "resource", 6, 4, description="Ощипане пір'я."),
    "wax": ItemDef("wax", "Бджолиний віск", "resource", 8, 5, description="Віск для свічок."),
    "linen": ItemDef("linen", "Лляне полотно", "resource", 14, 9, description="Домоткане полотно."),
    "wolf_pelt": ItemDef("wolf_pelt", "Шкура вовка", "resource", 24, 15, description="Мисливський трофей."),
    "wheat": ItemDef("wheat", "Сніп пшениці", "resource", 5, 3, description="Добірна пшениця з поля."),
    "millet": ItemDef("millet", "Зерно проса", "resource", 5, 3, description="Золоте просо."),
    "barley": ItemDef("barley", "Сніп ячменю", "resource", 5, 3, description="Ячмінь на крупу й солод."),
    "oats": ItemDef("oats", "Сніп вівса", "resource", 5, 3, description="Овес для коней та каші."),
    "fish": ItemDef("fish", "Свіжа риба", "resource", 12, 8, hp_restore=14, stamina_restore=12, description="Річковий улов."),

    # --- ЇЖА У ЯТЦІ ФЕРМЕРКИ ТА САДАХ ---
    "apple": ItemDef("apple", "Яблука", "food", 4, 2, hp_restore=10, stamina_restore=12, description="+10 HP, +12 Стаміни."),
    "pear": ItemDef("pear", "Груші", "food", 5, 3, hp_restore=12, stamina_restore=14, description="+12 HP, +14 Стаміни."),
    "plum": ItemDef("plum", "Сливи", "food", 4, 2, hp_restore=10, stamina_restore=12, description="+10 HP, +12 Стаміни."),
    "cherry": ItemDef("cherry", "Вишні", "food", 4, 2, hp_restore=10, stamina_restore=12, description="+10 HP, +12 Стаміни."),
    "raspberry": ItemDef("raspberry", "Малина", "food", 6, 3, hp_restore=14, stamina_restore=16, description="+14 HP, +16 Стаміни."),
    "currant": ItemDef("currant", "Чорна смородина", "food", 6, 3, hp_restore=14, stamina_restore=16, description="+14 HP, +16 Стаміни."),
    "redcurrant": ItemDef("redcurrant", "Червона порічка", "food", 5, 3, hp_restore=12, stamina_restore=14, description="+12 HP, +14 Стаміни."),
    "milk": ItemDef("milk", "Молоко свіже", "food", 8, 5, hp_restore=18, stamina_restore=24, description="+18 HP, +24 Стаміни."),
    "sour_milk": ItemDef("sour_milk", "Кисляк", "food", 10, 6, hp_restore=22, stamina_restore=28, description="Заквашене молоко (+22 HP, +28 Стаміни). Можна закласти у прес для сиру!"),
    "sour_cream": ItemDef("sour_cream", "Сметана домашня", "food", 15, 10, hp_restore=28, stamina_restore=36, description="Густа сметана (+28 HP, +36 Стаміни)."),
    "cow_cheese": ItemDef("cow_cheese", "Сир з коров'ячого молока", "food", 24, 16, hp_restore=42, stamina_restore=48, description="Витриманий пресований сир (+42 HP, +48 Стаміни)."),
    "cheese": ItemDef("cheese", "Сир домашній", "food", 14, 9, hp_restore=30, stamina_restore=35, description="+30 HP, +35 Стаміни."),
    "beef": ItemDef("beef", "Яловичина печена", "food", 22, 14, hp_restore=48, stamina_restore=52, description="+48 HP, +52 Стаміни."),
    "chicken_meat": ItemDef("chicken_meat", "Курятина смажена", "food", 18, 11, hp_restore=38, stamina_restore=42, description="+38 HP, +42 Стаміни."),
    "egg": ItemDef("egg", "Яйця", "food", 6, 4, hp_restore=14, stamina_restore=16, description="+14 HP, +16 Стаміни."),
    "omelet": ItemDef("omelet", "Омлет із сиром", "food", 16, 10, hp_restore=34, stamina_restore=40, description="+34 HP, +40 Стаміни."),
    "bread": ItemDef("bread", "Хліб житній", "food", 10, 6, hp_restore=24, stamina_restore=32, description="+24 HP, +32 Стаміни."),
    "honey": ItemDef("honey", "Мед липовий", "food", 18, 11, hp_restore=36, stamina_restore=48, description="+36 HP, +48 Стаміни."),
    "fried_egg": ItemDef("fried_egg", "Яєчня на салі", "food", 14, 9, hp_restore=26, stamina_restore=30, description="Смажена у печі яєчня: +26 HP, +30 Стаміни."),
    "baked_fish": ItemDef("baked_fish", "Печена риба", "food", 18, 12, hp_restore=32, stamina_restore=36, description="Запечена в печі риба: +32 HP, +36 Стаміни."),
    "poppy_bun": ItemDef("poppy_bun", "Маковий корж", "food", 16, 10, hp_restore=28, stamina_restore=38, description="Ароматний корж з маком: +28 HP, +38 Стаміни."),
    "kulesh": ItemDef("kulesh", "Козацький куліш", "food", 26, 16, hp_restore=55, stamina_restore=65, description="+55 HP, +65 Стаміни."),
    "borscht": ItemDef("borscht", "Гетьманський борщ", "food", 34, 22, hp_restore=75, stamina_restore=85, description="+75 HP, +85 Стаміни."),

    # --- ПРИЛАДДЯ ТА ОДЯГ У ЯТЦІ КОВАЛЯ ---
    "scythe": ItemDef(
        "scythe", "Коса кована", "gear", 24, 14,
        bonus_max_stamina=15,
        description="Коса для косіння трави, пшениці, вівса, ячменю, конопель, соняху та маку.",
    ),
    "sickle": ItemDef(
        "sickle", "Серп жнивний", "gear", 18, 10,
        bonus_max_stamina=10,
        description="Серп для збору трави, пшениці, вівса, ячменю, конопель, соняху та маку.",
    ),
    "fishing_rod": ItemDef(
        "fishing_rod", "Вудка ковальська", "gear", 22, 12,
        bonus_fishing=3,
        description="+3 Навик риболовлі (значно полегшує вилов риби!).",
    ),
    "shovel": ItemDef(
        "shovel", "Лопата кована", "gear", 16, 9,
        bonus_max_stamina=15,
        description="+15 Макс. Стаміни, інструмент для копання.",
    ),
    "axe": ItemDef(
        "axe", "Сокира дроворуба", "gear", 20, 11,
        bonus_melee=1, bonus_hunting=1,
        description="+1 Володіння зброєю, +1 Полювання.",
    ),
    "bucket": ItemDef(
        "bucket", "Відро дубове коване", "gear", 12, 7,
        bonus_max_stamina=10,
        description="+10 Макс. Стаміни. Візьміть у руки (коліщатко або клік), щоб доїти корів!",
    ),
    "leather_vest": ItemDef(
        "leather_vest", "Шкіряний нагрудник", "gear", 35, 20,
        bonus_max_hp=25, bonus_armor=6, bonus_hunting=1,
        description="+25 Макс. HP, +6 Броні, +1 Полювання.",
    ),
    "chainmail": ItemDef(
        "chainmail", "Кована кольчуга", "gear", 75, 45,
        bonus_max_hp=45, bonus_armor=15, bonus_melee=2,
        description="+45 Макс. HP, +15 Броні, +2 Володіння зброєю.",
    ),
    "cossack_boots": ItemDef(
        "cossack_boots", "Сап'янові чоботи", "gear", 30, 18,
        bonus_max_stamina=35, bonus_hunting=1,
        description="+35 Макс. Стаміни, +1 Полювання.",
    ),
    "hunter_quiver": ItemDef(
        "hunter_quiver", "Мисливський приціл", "gear", 32, 18,
        bonus_hunting=2, bonus_archery=2,
        description="+2 Полювання, +2 Стрільба.",
    ),

    # --- БОЄПРИПАСИ У ЯТЦІ КОВАЛЯ ---
    "bullets": ItemDef("bullets", "Свинцеві кулі (5 шт.)", "ammo", 8, 4, description="Набої для кремінного пістоля."),
    "gunpowder": ItemDef("gunpowder", "Мішечок пороху (5 зарядів)", "ammo", 9, 5, description="Чорний порох для пострілів."),

    # --- ЗБРОЯ У ЯТЦІ КОВАЛЯ ТА НАГОРОДИ СОТНИКА ---
    "knife": ItemDef(
        "knife", "Ніж кований", "weapon", 14, 8,
        weapon_damage=16,
        description="Гострий ніж коваля (Урон: 16).",
    ),
    "sword": ItemDef(
        "sword", "Меч козацький", "weapon", 55, 32,
        weapon_damage=34, bonus_melee=2,
        description="Важкий бойовий меч (Урон: 34, +2 Володіння зброєю).",
    ),
    "pistol": ItemDef(
        "pistol", "Кремінний пістоль", "weapon", 70, 42,
        weapon_damage=52, bonus_archery=3, is_ranged=True,
        description="Вогнепальний пістоль (Урон: 52, стріляє здалеку при наявності куль і пороху!).",
    ),
    "cossack_saber": ItemDef(
        "cossack_saber", "Шабля гартована Сотника", "weapon", 95, 55,
        weapon_damage=44, bonus_melee=3,
        description="Нагорода Сотника: Урон 44, +3 Володіння зброєю.",
    ),
    "hetman_saber": ItemDef(
        "hetman_saber", "Дамаська шабля (Вищий ґатунок)", "weapon", 160, 95,
        weapon_damage=62, bonus_melee=4, bonus_archery=1,
        description="Найвища нагорода Сотника: Урон 62, +4 Володіння зброєю!",
    ),
}


@dataclass


@dataclass(frozen=True)
class CraftingRecipe:
    recipe_id: str
    result_item: str
    result_qty: int
    ingredients: dict[str, int]
    description: str


CRAFTING_RECIPES: list[CraftingRecipe] = [
    CraftingRecipe(
        "craft_hay_from_grass",
        "hay",
        2,
        {"grass": 3},
        "Потрібно: 3 Свіжа трава -> 2 Сухе сіно (скирдування трави).",
    ),
    CraftingRecipe(
        "craft_scythe",
        "scythe",
        1,
        {"wood": 2, "iron_scrap": 1},
        "Потрібно: 2 Дрова + 1 Брухт заліза -> Коса кована.",
    ),
    CraftingRecipe(
        "craft_sickle",
        "sickle",
        1,
        {"wood": 1, "iron_scrap": 1},
        "Потрібно: 1 Дрова + 1 Брухт заліза -> Серп жнивний.",
    ),
    CraftingRecipe(
        "craft_shovel",
        "shovel",
        1,
        {"wood": 2},
        "Потрібно: 2 Дрова -> Лопата кована (для збору посліду і гною).",
    ),
    CraftingRecipe(
        "craft_axe",
        "axe",
        1,
        {"wood": 3},
        "Потрібно: 3 Дрова -> Сокира дроворуба (+1 Бойовий навик, +1 Полювання).",
    ),
    CraftingRecipe(
        "craft_bucket",
        "bucket",
        1,
        {"wood": 2},
        "Потрібно: 2 Дрова -> Відро дубове коване (для доїння корів).",
    ),
    CraftingRecipe(
        "craft_fishing_rod",
        "fishing_rod",
        1,
        {"wood": 2, "hay": 1},
        "Потрібно: 2 Дрова + 1 Сіно -> Вудка ковальська (+3 Риболовля).",
    ),
    CraftingRecipe(
        "craft_knife",
        "knife",
        1,
        {"wood": 1, "iron_scrap": 1},
        "Потрібно: 1 Дрова + 1 Брухт заліза -> Ніж кований (Урон 16).",
    ),
]



SKILL_LABELS: dict[str, str] = {
    "fishing": "Риболовля",
    "hunting": "Мисливство",
    "running": "Біг",
    "building": "Будівництво",
    "crafting": "Ремесло",
    "farming": "Фермерство",
    "herding": "Скотарство",
    "archery": "Стрільба",
    "melee": "Холодна зброя",
    "trading": "Торгівля",
}


@dataclass(frozen=True)
class CookingRecipe:
    recipe_id: str
    result_item: str
    result_qty: int
    wood_cost: int
    ingredients: dict[str, int]
    label: str


COOKING_RECIPES: list[CookingRecipe] = [
    CookingRecipe("cook_fried_egg", "fried_egg", 1, 1, {"egg": 1}, "1 Дрова + 1 Яйця -> Яєчня на салі (+26 HP, +30 ST)"),
    CookingRecipe("cook_baked_fish", "baked_fish", 1, 1, {"fish": 1}, "1 Дрова + 1 Свіжа риба -> Печена риба (+32 HP, +36 ST)"),
    CookingRecipe("cook_poppy_bun", "poppy_bun", 1, 1, {"wheat": 1, "poppy": 1}, "1 Дрова + 1 Пшениця + 1 Мак -> Маковий корж (+28 HP, +38 ST)"),
    CookingRecipe("cook_kulesh", "kulesh", 1, 2, {"millet": 2, "beef": 1}, "2 Дрова + 2 Просо + 1 Яловичина -> Козацький куліш (+55 HP, +65 ST)"),
    CookingRecipe("cook_borscht", "borscht", 1, 2, {"beet_or_apple": 0} if False else {"apple": 2, "beef": 1}, "2 Дрова + 2 Яблука + 1 Яловичина -> Гетьманський борщ (+75 HP, +85 ST)"),
]


@dataclass
class PlayerState:
    event_bus: EventBus
    talers: int = 50
    hp: float = 100.0
    stamina: float = 100.0
    base_max_hp: int = 100
    base_max_stamina: int = 100
    base_armor: int = 2
    base_fishing: int = 2
    base_hunting: int = 1
    base_archery: int = 1
    base_melee: int = 1
    inventory: dict[str, int] = field(default_factory=lambda: {"knife": 1, "fishing_rod": 1, "axe": 1, "shovel": 1, "bucket": 1, "scythe": 1, "sickle": 1, "wood": 5, "iron_scrap": 3, "apple": 3, "bread": 1})
    equipped_weapon: str = "knife"
    equipped_gear: list[str] = field(default_factory=list)
    selected_slot_index: int = 0
    skill_xp: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in SKILL_LABELS})
    chest_storage: dict[str, int] = field(default_factory=dict)

    def get_skill_level(self, skill_key: str) -> int:
        base_map = {
            "fishing": self.base_fishing,
            "hunting": self.base_hunting,
            "running": 1,
            "building": 1,
            "crafting": 1,
            "farming": 1,
            "herding": 1,
            "archery": self.base_archery,
            "melee": self.base_melee,
            "trading": 1,
        }
        xp_lvl = int(self.skill_xp.get(skill_key, 0.0) // 25.0)
        return base_map.get(skill_key, 1) + xp_lvl

    def gain_skill_xp(self, skill_key: str, amount: float) -> None:
        if skill_key not in self.skill_xp:
            self.skill_xp[skill_key] = 0.0
        old_lvl = self.get_skill_level(skill_key)
        self.skill_xp[skill_key] += amount
        new_lvl = self.get_skill_level(skill_key)
        if new_lvl > old_lvl:
            self.event_bus.publish("NOTIFY", f"Новий рівень навику «{SKILL_LABELS.get(skill_key, skill_key)}»: {new_lvl}!")

    @property
    def max_hp(self) -> int:
        return self.base_max_hp + sum(ITEM_CATALOG[g].bonus_max_hp for g in self.equipped_gear if g in ITEM_CATALOG)

    @property
    def max_stamina(self) -> int:
        return self.base_max_stamina + sum(ITEM_CATALOG[g].bonus_max_stamina for g in self.equipped_gear if g in ITEM_CATALOG)

    @property
    def armor(self) -> int:
        return self.base_armor + sum(ITEM_CATALOG[g].bonus_armor for g in self.equipped_gear if g in ITEM_CATALOG)

    @property
    def fishing_skill(self) -> int:
        return self.get_skill_level('fishing') + sum(ITEM_CATALOG[g].bonus_fishing for g in self.equipped_gear if g in ITEM_CATALOG)

    @property
    def hunting_skill(self) -> int:
        return self.get_skill_level('hunting') + sum(ITEM_CATALOG[g].bonus_hunting for g in self.equipped_gear if g in ITEM_CATALOG)

    @property
    def archery_skill(self) -> int:
        w_bonus = ITEM_CATALOG[self.equipped_weapon].bonus_archery if self.equipped_weapon in ITEM_CATALOG else 0
        return self.get_skill_level('archery') + w_bonus + sum(ITEM_CATALOG[g].bonus_archery for g in self.equipped_gear if g in ITEM_CATALOG)

    @property
    def melee_skill(self) -> int:
        w_bonus = ITEM_CATALOG[self.equipped_weapon].bonus_melee if self.equipped_weapon in ITEM_CATALOG else 0
        return self.get_skill_level('melee') + w_bonus + sum(ITEM_CATALOG[g].bonus_melee for g in self.equipped_gear if g in ITEM_CATALOG)

    @property
    def attack_damage(self) -> int:
        w_def = ITEM_CATALOG.get(self.equipped_weapon)
        w_dmg = w_def.weapon_damage if w_def else 12
        skill_bonus = (self.archery_skill * 4) if (w_def and w_def.is_ranged) else (self.melee_skill * 3)
        return w_dmg + skill_bonus

    def get_inventory_list(self) -> list[tuple[str, int]]:
        return [(k, v) for k, v in self.inventory.items() if v > 0 and k in ITEM_CATALOG]

    @property
    def selected_item_id(self) -> str | None:
        items = self.get_inventory_list()
        if not items:
            return None
        self.selected_slot_index %= len(items)
        return items[self.selected_slot_index][0]

    def scroll_slot(self, delta: int) -> str | None:
        items = self.get_inventory_list()
        if not items:
            return None
        self.selected_slot_index = (self.selected_slot_index + delta) % len(items)
        item_id = items[self.selected_slot_index][0]
        item = ITEM_CATALOG[item_id]
        # Якщо прокрутили на зброю — автоматично беремо її в руки
        if item.category == "weapon":
            self.equipped_weapon = item_id
        self.event_bus.publish("INVENTORY_CHANGED", self)
        return item_id

    @property
    def is_holding_bucket(self) -> bool:
        return self.selected_item_id == "bucket" and self.inventory.get("bucket", 0) > 0

    @property
    def is_holding_mowing_tool(self) -> bool:
        return self.selected_item_id in ("scythe", "sickle") and self.inventory.get(self.selected_item_id, 0) > 0

    @property
    def is_holding_shovel(self) -> bool:
        return self.selected_item_id == "shovel" and self.inventory.get("shovel", 0) > 0

    @property
    def is_holding_axe(self) -> bool:
        return self.selected_item_id == "axe" and self.inventory.get("axe", 0) > 0

    @property
    def is_holding_fishing_rod(self) -> bool:
        return self.selected_item_id == "fishing_rod" and self.inventory.get("fishing_rod", 0) > 0

    def can_craft(self, recipe: CraftingRecipe) -> bool:
        for ing_id, req_qty in recipe.ingredients.items():
            if self.inventory.get(ing_id, 0) < req_qty:
                return False
        return True

    def craft_recipe(self, recipe: CraftingRecipe) -> tuple[bool, str]:
        if not self.can_craft(recipe):
            return False, "Недостатньо ресурсів для крафту!"
        for ing_id, req_qty in recipe.ingredients.items():
            self.inventory[ing_id] -= req_qty
            if self.inventory[ing_id] <= 0:
                del self.inventory[ing_id]
        self.add_item(recipe.result_item, recipe.result_qty)
        self.gain_skill_xp('crafting', 10.0)
        res_name = ITEM_CATALOG[recipe.result_item].name if recipe.result_item in ITEM_CATALOG else recipe.result_item
        return True, f"Скрафчено: {res_name} (x{recipe.result_qty})!"

    def add_item(self, item_id: str, qty: int = 1) -> None:
        # Пачка куль чи пороху додає по 5 одиниць
        actual_qty = qty * 5 if item_id in ("bullets", "gunpowder") else qty
        self.inventory[item_id] = self.inventory.get(item_id, 0) + actual_qty
        item = ITEM_CATALOG.get(item_id)
        if item and item.category == "weapon":
            cur_dmg = ITEM_CATALOG[self.equipped_weapon].weapon_damage if self.equipped_weapon in ITEM_CATALOG else 0
            if item.weapon_damage > cur_dmg:
                self.equipped_weapon = item_id
        elif item and item.category == "gear" and item_id not in self.equipped_gear:
            self.equipped_gear.append(item_id)
            self.hp = min(self.max_hp, self.hp + item.bonus_max_hp)
            self.stamina = min(self.max_stamina, self.stamina + item.bonus_max_stamina)
        self.event_bus.publish("INVENTORY_CHANGED", self)

    def use_or_equip(self, item_id: str) -> str:
        qty = self.inventory.get(item_id, 0)
        item = ITEM_CATALOG.get(item_id)
        if qty <= 0 or not item:
            return "Предмет відсутній."

        if item.category in ("food", "resource") and (item.hp_restore > 0 or item.stamina_restore > 0):
            self.inventory[item_id] = qty - 1
            if self.inventory[item_id] <= 0:
                del self.inventory[item_id]
            self.hp = min(self.max_hp, self.hp + item.hp_restore)
            self.stamina = min(self.max_stamina, self.stamina + item.stamina_restore)
            self.event_bus.publish("INVENTORY_CHANGED", self)
            return f"Спожито «{item.name}»: +{item.hp_restore} HP, +{item.stamina_restore} Стаміни!"

        if item.category == "weapon":
            self.equipped_weapon = item_id
            self.event_bus.publish("INVENTORY_CHANGED", self)
            return f"Взято в руки: «{item.name}» (Урон: {self.attack_damage})!"

        if item.category == "gear":
            if item_id in self.equipped_gear:
                self.equipped_gear.remove(item_id)
                self.hp = min(self.max_hp, self.hp)
                self.stamina = min(self.max_stamina, self.stamina)
                self.event_bus.publish("INVENTORY_CHANGED", self)
                return f"Знято: «{item.name}»."
            else:
                self.equipped_gear.append(item_id)
                self.hp = min(self.max_hp, self.hp + item.bonus_max_hp)
                self.stamina = min(self.max_stamina, self.stamina + item.bonus_max_stamina)
                self.event_bus.publish("INVENTORY_CHANGED", self)
                return f"Одягнено: «{item.name}»!"

        return f"«{item.name}» — ресурс (можна продати в ятці або здати в Комору)."


    def can_cook(self, recipe: CookingRecipe) -> bool:
        if self.inventory.get("wood", 0) < recipe.wood_cost:
            return False
        for ing_id, req_qty in recipe.ingredients.items():
            if self.inventory.get(ing_id, 0) < req_qty:
                return False
        return True

    def cook_recipe(self, recipe: CookingRecipe) -> tuple[bool, str]:
        if not self.can_cook(recipe):
            return False, "Не вистачає дров або інгредієнтів у печі!"
        self.inventory["wood"] -= recipe.wood_cost
        if self.inventory["wood"] <= 0:
            del self.inventory["wood"]
        for ing_id, req_qty in recipe.ingredients.items():
            self.inventory[ing_id] -= req_qty
            if self.inventory[ing_id] <= 0:
                del self.inventory[ing_id]
        self.add_item(recipe.result_item, recipe.result_qty)
        self.gain_skill_xp("cooking", 0.0)
        self.gain_skill_xp("crafting", 8.0)
        res_name = ITEM_CATALOG[recipe.result_item].name if recipe.result_item in ITEM_CATALOG else recipe.result_item
        return True, f"Приготовано у печі: {res_name} (x{recipe.result_qty})!"

    def take_damage(self, raw_damage: int) -> int:
        reduced = max(2, raw_damage - self.armor // 2)
        self.hp = max(0.0, self.hp - reduced)
        return reduced
