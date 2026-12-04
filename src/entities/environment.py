import random
from ursina import Entity, Vec3, time
from src.core.interfaces import IInteractable, ISeasonalObserver, Season
from src.core.event_bus import EventBus
from src.graphics.texture_factory import TextureFactory
from src.graphics.mesh_builders import OstrivFarmBuilder


class FloraEntity(Entity, IInteractable, ISeasonalObserver):
    SEASON_PALETTE = {
        Season.SPRING: (88, 175, 76),
        Season.SUMMER: (48, 128, 46),
        Season.AUTUMN: (212, 128, 36),
        Season.WINTER: (218, 228, 240),
    }

    def __init__(
        self,
        species: str,
        display_name: str,
        harvest_item: str,
        is_tree: bool,
        position: Vec3,
        event_bus: EventBus,
        scale_mult: float = 1.0,
        wood_only: bool = False,
    ):
        super().__init__(position=position)
        self.species = species
        self.display_name = display_name
        self.harvest_item = harvest_item
        self.is_tree = is_tree
        self.event_bus = event_bus
        self.wood_only = wood_only
        self.has_fruits = not wood_only

        bark_colors = {
            "pine": (132, 78, 42, 255),
            "spruce": (74, 48, 30, 255),
            "acacia": (82, 72, 58, 255),
            "oak": (88, 56, 34, 255),
        }
        bark_tex = TextureFactory.create_solid_texture(bark_colors.get(species, (88, 56, 34, 255)), noise=14)
        self.canopy_parts: list[Entity] = []

        if is_tree:
            Entity(parent=self, model="cube", scale=(0.48 * scale_mult, 3.3 * scale_mult, 0.48 * scale_mult), position=(0, 1.65 * scale_mult, 0), texture=bark_tex)
            Entity(parent=self, model="cube", scale=(0.22 * scale_mult, 1.5 * scale_mult, 0.22 * scale_mult), position=(-0.55 * scale_mult, 2.7 * scale_mult, 0), rotation=(0, 0, 35), texture=bark_tex)
            Entity(parent=self, model="cube", scale=(0.22 * scale_mult, 1.5 * scale_mult, 0.22 * scale_mult), position=(0.55 * scale_mult, 2.8 * scale_mult, 0.2 * scale_mult), rotation=(15, 0, -35), texture=bark_tex)

            if species in ("pine", "spruce"):
                tiers = [((3.2, 1.5, 3.2), 3.0), ((2.5, 1.4, 2.5), 4.1), ((1.7, 1.3, 1.7), 5.1), ((0.9, 1.0, 0.9), 5.9)]
                for sc, py in tiers:
                    part = Entity(parent=self, model="sphere", scale=(sc[0] * scale_mult, sc[1] * scale_mult, sc[2] * scale_mult), position=(0, py * scale_mult, 0))
                    self.canopy_parts.append(part)
            else:
                clusters = [((3.2, 2.4, 3.2), (0, 4.0, 0)), ((2.3, 1.9, 2.3), (-0.85, 3.6, 0.55)), ((2.3, 1.9, 2.3), (0.85, 3.7, -0.55)), ((2.1, 1.8, 2.1), (0.2, 4.7, 0.3))]
                for sc, pos in clusters:
                    part = Entity(parent=self, model="sphere", scale=(sc[0] * scale_mult, sc[1] * scale_mult, sc[2] * scale_mult), position=(pos[0] * scale_mult, pos[1] * scale_mult, pos[2] * scale_mult))
                    self.canopy_parts.append(part)
        else:
            for sc, pos in [((1.35, 1.05, 1.35), (0, 0.52, 0)), ((1.0, 0.85, 1.0), (0.35, 0.45, 0.25))]:
                part = Entity(parent=self, model="sphere", scale=sc, position=pos)
                self.canopy_parts.append(part)

        self.player_state = None
        self.chop_hits = 0
        self.max_chop_hits = 5
        self.is_felled = False
        self._felled_respawn_timer = 0.0

        self.fruits: list[Entity] = []
        if not wood_only:
            self._build_fruits()
        self.on_season_changed(Season.SUMMER)

    def _build_fruits(self):
        fruit_colors = {
            "apple": (215, 42, 38, 255),
            "pear": (218, 198, 45, 255),
            "plum": (78, 42, 128, 255),
            "cherry": (155, 18, 32, 255),
            "raspberry": (218, 38, 88, 255),
            "currant": (32, 28, 38, 255),
            "redcurrant": (225, 32, 32, 255),
        }
        f_rgba = fruit_colors.get(self.species)
        if not f_rgba:
            return
        f_tex = TextureFactory.create_solid_texture(f_rgba, noise=5)
        offsets = (
            [(-0.9, 3.3, 1.1), (0.95, 3.6, 0.9), (0, 3.2, -1.2), (0.5, 4.2, -0.8)]
            if self.is_tree
            else [(-0.35, 0.65, 0.55), (0.45, 0.6, 0.45), (0, 0.80, -0.45)]
        )
        for pos in offsets:
            f = Entity(parent=self, model="sphere", scale=0.17 if self.is_tree else 0.11, position=pos, texture=f_tex)
            self.fruits.append(f)

    def on_season_changed(self, new_season: Season) -> None:
        rgb = self.SEASON_PALETTE[new_season]
        tex = TextureFactory.create_foliage_texture(self.species, rgb)
        for part in self.canopy_parts:
            part.texture = tex
        if not self.wood_only:
            self.has_fruits = new_season != Season.WINTER
            for f in self.fruits:
                f.enabled = self.has_fruits

    def get_prompt(self) -> str:
        if self.is_felled:
            return f"Зрубане дерево ({self.display_name}) — нове виросте через ~{max(1, int(self._felled_respawn_timer))} сек"
        if not self.wood_only and self.has_fruits and self.fruits:
            return f"[E] Зібрати врожай: {self.display_name}"
        if self.player_state and not self.player_state.is_holding_axe:
            return f"Візьміть у руку Сокиру (коліщатко миші), щоб рубати: {self.display_name}"
        return f"[E] або [ЛКМ] Рубати сокирою ({self.chop_hits}/{self.max_chop_hits}): {self.display_name}"

    def update_regrowth(self, dt: float) -> None:
        if self.is_felled:
            self._felled_respawn_timer -= dt
            if self._felled_respawn_timer <= 0:
                self.is_felled = False
                self.chop_hits = 0
                self._felled_respawn_timer = 0.0
                self.enabled = True
                self.on_season_changed(Season.SUMMER)
                return

        if not self.wood_only and not self.has_fruits and self.fruits:
            if not hasattr(self, "_regrow_timer"):
                self._regrow_timer = 120.0
            self._regrow_timer -= dt
            if self._regrow_timer <= 0:
                self._regrow_timer = 120.0
                self.has_fruits = True
                for f in self.fruits:
                    f.enabled = True

    def chop_with_axe(self) -> None:
        if self.is_felled or not self.enabled:
            return
        if self.player_state and not self.player_state.is_holding_axe:
            self.event_bus.publish("NOTIFY", "Щоб рубати дерева, візьміть у руку Сокиру коліщатком миші!")
            return
        self.chop_hits += 1
        self.event_bus.publish("ITEM_COLLECTED", "wood")
        self.event_bus.publish("RESOURCE_GAINED", ("wood", 1))
        self.event_bus.publish("SKILL_XP", ("crafting", 4.0))
        if self.chop_hits >= self.max_chop_hits:
            respawn_sec = random.uniform(180.0, 300.0)
            self.is_felled = True
            self._felled_respawn_timer = respawn_sec
            self.enabled = False
            self.event_bus.publish("NOTIFY", f"Дерево зрубано після 5 ударів (+1 дрова)! Нове виросте через ~{int(respawn_sec)} сек.")
        else:
            self.event_bus.publish("NOTIFY", f"Удар сокирою по дереву ({self.chop_hits}/{self.max_chop_hits}) — +1 дрова!")

    def interact(self, player) -> None:
        if self.is_felled:
            return
        if not self.wood_only and self.has_fruits and self.fruits:
            self.has_fruits = False
            self._regrow_timer = 120.0
            for f in self.fruits:
                f.enabled = False
            self.event_bus.publish("ITEM_COLLECTED", self.harvest_item)
            self.event_bus.publish("RESOURCE_GAINED", (self.harvest_item, 1))
            self.event_bus.publish("NOTIFY", f"Зібрано врожай: {self.display_name}!")
        else:
            self.chop_with_axe()


class CropFieldEntity(Entity, IInteractable, ISeasonalObserver):
    """
    Сільськогосподарські поля (люцерна, пшениця, овес, ячмінь, коноплі, сонях, мак).
    З пшениці, люцерни, ячменю та вівса отримуємо солому та зерно відповідно до культури.
    """

    CROP_STYLES = {
        "alfalfa": ("Поле люцерни", (118, 178, 86, 255)),
        "wheat": ("Поле пшениці", (228, 186, 58, 255)),
        "oats": ("Поле вівса", (192, 184, 108, 255)),
        "barley": ("Поле ячменю", (206, 178, 86, 255)),
        "hemp": ("Поле конопель", (68, 128, 56, 255)),
        "sunflower": ("Поле соняшнику", (236, 178, 24, 255)),
        "poppy": ("Поле маку", (198, 42, 46, 255)),
    }
    STRAW_AND_GRAIN_CROPS = {"wheat", "alfalfa", "barley", "oats"}

    def __init__(self, crop_type: str, position: Vec3, event_bus: EventBus, player_state=None):
        super().__init__(position=position)
        self.crop_type = crop_type
        self.display_name, crop_rgba = self.CROP_STYLES[crop_type]
        self.event_bus = event_bus
        self.player_state = player_state
        self.is_ripe = True

        soil_tex = TextureFactory.create_solid_texture((86, 62, 38, 255), noise=16)
        crop_tex = TextureFactory.create_solid_texture(crop_rgba, noise=18)

        Entity(parent=self, model="cube", scale=(13.0, 0.12, 9.0), position=(0, 0.06, 0), texture=soil_tex, collider="box")

        self.stalks: list[Entity] = []
        for rx in range(-5, 6, 2):
            for rz in range(-3, 4, 2):
                st = Entity(
                    parent=self,
                    model="cube",
                    scale=(1.35, 0.95, 1.35),
                    position=(rx, 0.55, rz),
                    texture=crop_tex,
                )
                self.stalks.append(st)

    def on_season_changed(self, new_season: Season) -> None:
        self.is_ripe = new_season in (Season.SUMMER, Season.AUTUMN, Season.SPRING)
        for st in self.stalks:
            st.enabled = self.is_ripe

    def get_prompt(self) -> str:
        if not self.is_ripe:
            humus_cnt = self.player_state.inventory.get("humus", 0) if self.player_state else 0
            if humus_cnt > 0:
                return f"[E] Підживити поле перегноєм (у вас: {humus_cnt} перегн.) — відновити врожай: {self.display_name}"
            return f"{self.display_name} (скошено — внесіть перегній із гнійника або чекайте сезону)"
        if self.player_state and not self.player_state.is_holding_mowing_tool:
            return f"Візьміть у руку Косу або Серп (коліщатко миші), щоб зібрати: {self.display_name}"
        return f"[E] Зібрати врожай косою/серпом: {self.display_name}"

    def interact(self, player) -> None:
        if not self.is_ripe:
            if self.player_state and self.player_state.inventory.get("humus", 0) > 0:
                self.player_state.inventory["humus"] -= 1
                if self.player_state.inventory["humus"] <= 0:
                    del self.player_state.inventory["humus"]
                self.is_ripe = True
                for st in self.stalks:
                    st.enabled = True
                self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
                self.event_bus.publish("SKILL_XP", ("farming", 12.0))
                self.event_bus.publish("NOTIFY", f"Ви підживили {self.display_name} перегноєм — врожай знову заколосився!")
                return
            self.event_bus.publish("NOTIFY", "Врожай з цього поля вже зібрано. Внесіть перегній із гнійника на краю села!")
            return
        if self.player_state and not self.player_state.is_holding_mowing_tool:
            self.event_bus.publish("NOTIFY", "Для збору врожаю візьміть у руку Косу або Серп коліщатком миші!")
            return
        self.is_ripe = False
        for st in self.stalks:
            st.enabled = False
        self.event_bus.publish("RESOURCE_GAINED", (self.crop_type, 2))
        self.event_bus.publish("SKILL_XP", ("farming", 10.0))
        if self.crop_type in self.STRAW_AND_GRAIN_CROPS:
            self.event_bus.publish("RESOURCE_GAINED", ("straw", 2))
            self.event_bus.publish("RESOURCE_GAINED", ("grain", 2))
            self.event_bus.publish("NOTIFY", f"Зібрано ({self.display_name}): +2 культури, +2 Солома, +2 Зерно!")
        else:
            self.event_bus.publish("NOTIFY", f"Зібрано врожай ({self.display_name}): +2 од.!")


class RiverbankGrassPatchEntity(Entity, IInteractable, ISeasonalObserver):
    """
    Деталізована природна трава вздовж берегів річки аж до лісу:
    - росте областю з нерівними квадратами та пучками травинок (як на референсі)
    - підростає по сезонах і з часом знову відростає після скошування
    - коситься косою або серпом для скирдування в сіно.
    """

    SEASON_HEIGHTS = {
        Season.SPRING: (0.52, (92, 168, 62, 255)),
        Season.SUMMER: (1.02, (74, 142, 48, 255)),
        Season.AUTUMN: (0.76, (148, 134, 52, 255)),
        Season.WINTER: (0.05, (220, 230, 242, 255)),
    }
    REGROW_GAME_SECONDS = 30 * 60  # 30 ігрових хвилин на відростання трави

    def __init__(self, position: Vec3, seed_val: int, event_bus: EventBus, player_state=None):
        super().__init__(position=position)
        self.event_bus = event_bus
        self.player_state = player_state
        self.seed_val = seed_val
        self.is_cut = False
        self.regrow_timer = 0.0
        self.current_season = Season.SUMMER

        rng = random.Random(seed_val)
        self.tufts: list[tuple[Entity, float]] = []
        # Нерівні квадрати трави + додаткові пучки стебел для деталізації
        for _ in range(11):
            ox = rng.uniform(-3.8, 3.8)
            oz = rng.uniform(-2.6, 2.6)
            sx = rng.uniform(1.0, 2.4)
            sz = rng.uniform(1.0, 2.4)
            h_mult = rng.uniform(0.75, 1.30)
            t = Entity(
                parent=self,
                model="cube",
                scale=(sx, 0.90, sz),
                position=(ox, 0.45, oz),
                rotation=(0, rng.uniform(-22, 22), 0),
            )
            self.tufts.append((t, h_mult))

            # Тонкі пучки травинок поверх кожного квадрата
            for _ in range(2):
                bx = ox + rng.uniform(-sx * 0.35, sx * 0.35)
                bz = oz + rng.uniform(-sz * 0.35, sz * 0.35)
                blade = Entity(
                    parent=self,
                    model="cube",
                    scale=(0.14, 1.15, 0.14),
                    position=(bx, 0.58, bz),
                    rotation=(rng.uniform(-10, 10), rng.uniform(0, 180), rng.uniform(-10, 10)),
                )
                self.tufts.append((blade, h_mult * 1.15))

        Entity(parent=self, model="cube", scale=(8.0, 0.4, 5.6), position=(0, 0.2, 0), visible=False, collider="box")
        self.on_season_changed(Season.SUMMER)

    def _apply_visual_state(self) -> None:
        base_h, rgba = self.SEASON_HEIGHTS[self.current_season]
        tex = TextureFactory.create_detailed_meadow_grass_texture(rgba, seed_val=self.seed_val)
        can_grow = (self.current_season != Season.WINTER) and (not self.is_cut)
        for tuft, h_mult in self.tufts:
            tuft.enabled = can_grow
            if can_grow:
                h = base_h * h_mult
                tuft.scale_y = h
                tuft.y = h / 2.0
                tuft.texture = tex

    def update_regrowth(self, game_dt: float) -> None:
        if self.is_cut and self.current_season != Season.WINTER:
            self.regrow_timer -= game_dt
            if self.regrow_timer <= 0:
                self.is_cut = False
                self.regrow_timer = 0.0
                self._apply_visual_state()

    def on_season_changed(self, new_season: Season) -> None:
        self.current_season = new_season
        self.is_cut = False
        self.regrow_timer = 0.0
        self._apply_visual_state()

    def get_prompt(self) -> str:
        if self.current_season == Season.WINTER:
            return "Прибережна трава (взимку під снігом)"
        if self.is_cut:
            mins_left = max(1, int(self.regrow_timer / 60))
            return f"Трава скошена (відросте приблизно через {mins_left} ігр. хв)"
        if self.player_state and not self.player_state.is_holding_mowing_tool:
            return "Візьміть у руку Косу або Серп, щоб накосити прибережної трави"
        return "[E] Накосити прибережної трави косою/серпом (для скирдування в сіно)"

    def interact(self, player) -> None:
        if self.current_season == Season.WINTER:
            self.event_bus.publish("NOTIFY", "Взимку трава під снігом.")
            return
        if self.is_cut:
            self.event_bus.publish("NOTIFY", "Ця ділянка трави ще відростає.")
            return
        if self.player_state and not self.player_state.is_holding_mowing_tool:
            self.event_bus.publish("NOTIFY", "Візьміть у руку Косу або Серп коліщатком миші!")
            return
        self.is_cut = True
        self.regrow_timer = self.REGROW_GAME_SECONDS
        self._apply_visual_state()
        self.event_bus.publish("RESOURCE_GAINED", ("grass", 3))
        self.event_bus.publish("SKILL_XP", ("farming", 8.0))
        self.event_bus.publish("NOTIFY", "Накошено +3 Свіжої трави! Через деякий час трава знову відросте.")


class HayDryerEntity(IInteractable):
    """
    Сушарка/скирда для сіна: перетворення завантаженої трави на сіно триває 90 секунд.
    """

    DRYING_SECONDS = 90.0  # 90 секунд до перетворення на сіно

    def __init__(self, position: Vec3, event_bus: EventBus, player_state=None):
        self.event_bus = event_bus
        self.player_state = player_state
        self.entity, self.hay_bundle = OstrivFarmBuilder.build_hay_dryer(position)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self.has_hay = True
        self.is_drying = False
        self.dry_timer = 0.0

    def update(self, dt: float) -> None:
        if self.is_drying:
            self.dry_timer -= dt
            if self.dry_timer <= 0:
                self.is_drying = False
                self.dry_timer = 0.0
                self.has_hay = True
                self.hay_bundle.texture = TextureFactory.create_hay_texture()
                self.hay_bundle.enabled = True
                self.event_bus.publish("NOTIFY", "Трава у сушарці висохла і дозріла у жовте сіно!")

    def get_prompt(self) -> str:
        if self.has_hay:
            return "[E] Взяти оберемок сухого сіна зі скирди/сушарки"
        if self.is_drying:
            return f"Зелена трава сохне у сушарці... дозріє через {max(1, int(self.dry_timer))} сек"
        grass_c = self.player_state.inventory.get("grass", 0) if self.player_state else 0
        return f"[E] Завантажити свіжу траву у сушарку (90 сек до сіна | у вас трави: {grass_c})"

    def interact(self, player) -> None:
        if self.has_hay:
            self.has_hay = False
            self.hay_bundle.enabled = False
            self.event_bus.publish("RESOURCE_GAINED", ("hay", 1))
            self.event_bus.publish("NOTIFY", "Зібрано оберемок сухого сіна (+1 сіно)!")
        elif self.is_drying:
            self.event_bus.publish("NOTIFY", f"Трава ще сохне: залишилось {max(1, int(self.dry_timer))} сек.")
        else:
            if self.player_state and self.player_state.inventory.get("grass", 0) >= 2:
                self.player_state.inventory["grass"] -= 2
                if self.player_state.inventory["grass"] <= 0:
                    del self.player_state.inventory["grass"]
                self.is_drying = True
                self.dry_timer = self.DRYING_SECONDS
                self.hay_bundle.texture = TextureFactory.create_fresh_green_hay_texture()
                self.hay_bundle.enabled = True
                self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
                self.event_bus.publish("NOTIFY", "Свіжу зелену траву завантажено! Через 90 сек вона стане жовтим сіном.")
            else:
                self.event_bus.publish("NOTIFY", "Потрібно 2 оберемки свіжої трави з берега річки!")


class HayBarnEntity(IInteractable):
    def __init__(self, position: Vec3, event_bus: EventBus, inventory_ref: dict):
        self.event_bus = event_bus
        self.inventory = inventory_ref
        self.entity, self.hay_stacks = OstrivFarmBuilder.build_hay_barn(position)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self.stored_count = 1
        self.max_capacity = len(self.hay_stacks)

    def get_prompt(self) -> str:
        carried = self.inventory.get("hay", 0)
        return f"[E] Покласти сіно у Стодолу ({self.stored_count}/{self.max_capacity}, у вас: {carried})"

    def interact(self, player) -> None:
        carried = self.inventory.get("hay", 0)
        if carried <= 0:
            self.event_bus.publish("NOTIFY", "У вас немає сіна! Візьміть його з сушарок-оборогів [E].")
            return
        self.inventory["hay"] = carried - 1
        if self.inventory["hay"] <= 0:
            del self.inventory["hay"]
        if self.stored_count < self.max_capacity:
            self.hay_stacks[self.stored_count].enabled = True
            self.stored_count += 1
        self.event_bus.publish("ITEM_COLLECTED", "hay_stored")
        self.event_bus.publish("INVENTORY_CHANGED", None)
        self.event_bus.publish("NOTIFY", f"Сіно складено у Стодолу! ({self.stored_count}/{self.max_capacity})")


class CowManureEntity(Entity, IInteractable):
    def __init__(self, position: Vec3, event_bus: EventBus, player_state=None):
        manure_tex = TextureFactory.create_solid_texture((82, 54, 28, 255), noise=14)
        super().__init__(
            model="sphere",
            scale=(0.55, 0.24, 0.55),
            position=(position.x, 0.12, position.z),
            texture=manure_tex,
            collider="box",
        )
        self.event_bus = event_bus
        self.player_state = player_state

    def get_prompt(self) -> str:
        if self.player_state and not self.player_state.is_holding_shovel:
            return "Візьміть у руку Лопату (коліщатко миші), щоб зібрати коров'ячий гній"
        return "[E] Зібрати коров'ячий гній лопатою"

    def interact(self, player) -> None:
        if not self.enabled:
            return
        if self.player_state and not self.player_state.is_holding_shovel:
            self.event_bus.publish("NOTIFY", "Для збору коров'ячого гною оберіть Лопату коліщатком миші!")
            return
        self.event_bus.publish("ITEM_COLLECTED", "manure")
        self.event_bus.publish("RESOURCE_GAINED", ("manure", 1))
        self.event_bus.publish("NOTIFY", "Зібрано коров'ячий гній лопатою (+1 гній)!")
        self.disable()


class CoopDirtEntity(Entity, IInteractable):
    def __init__(self, position: Vec3, event_bus: EventBus, player_state=None):
        dirt_tex = TextureFactory.create_solid_texture((112, 96, 74, 255), noise=16)
        super().__init__(
            model="sphere",
            scale=(0.45, 0.16, 0.45),
            position=(position.x, 0.08, position.z),
            texture=dirt_tex,
            collider="box",
        )
        self.event_bus = event_bus
        self.player_state = player_state

    def get_prompt(self) -> str:
        if self.player_state and not self.player_state.is_holding_shovel:
            return "Візьміть у руку Лопату (коліщатко миші), щоб прибрати послід"
        return "[E] Прибрати послід у курнику лопатою"

    def interact(self, player) -> None:
        if not self.enabled:
            return
        if self.player_state and not self.player_state.is_holding_shovel:
            self.event_bus.publish("NOTIFY", "Для прибирання посліду оберіть Лопату коліщатком миші!")
            return
        self.event_bus.publish("ITEM_COLLECTED", "coop_cleaned")
        self.event_bus.publish("RESOURCE_GAINED", ("chicken_droppings", 1))
        self.event_bus.publish("NOTIFY", "Курячий послід зібрано лопатою (+1 Курячий послід)!")
        self.disable()


class ChickenEggEntity(Entity, IInteractable):
    """Свіже куряче яйце: якщо його не зібрати протягом 10 ігрових хвилин, з нього вилуплюється курча!"""

    HATCH_GAME_SECONDS = 10 * 60  # 10 хвилин ігрового часу

    def __init__(self, position: Vec3, event_bus: EventBus):
        egg_tex = TextureFactory.create_solid_texture((245, 236, 214, 255), noise=3)
        super().__init__(
            model="sphere",
            scale=(0.16, 0.22, 0.16),
            position=(position.x, 0.11, position.z),
            texture=egg_tex,
            collider="box",
        )
        self.event_bus = event_bus
        self.age_game_seconds = 0.0

    def update_incubation(self, game_dt: float) -> None:
        if not self.enabled:
            return
        self.age_game_seconds += game_dt
        if self.age_game_seconds >= self.HATCH_GAME_SECONDS:
            hatch_pos = Vec3(self.x, 0, self.z)
            self.disable()
            self.event_bus.publish("EGG_HATCHED", hatch_pos)

    def get_prompt(self) -> str:
        mins_left = max(1, int((self.HATCH_GAME_SECONDS - self.age_game_seconds) / 60))
        return f"[E] Зібрати куряче яйце (до вилуплення курчати: ~{mins_left} ігр. хв)"

    def interact(self, player) -> None:
        if not self.enabled:
            return
        self.event_bus.publish("ITEM_COLLECTED", "egg")
        self.event_bus.publish("RESOURCE_GAINED", ("egg", 1))
        self.event_bus.publish("NOTIFY", "Зібрано свіже яйце (+1 яйце)!")
        self.disable()


class CoopFeederEntity(Entity, IInteractable):
    def __init__(self, position: Vec3, millet_fill: Entity, event_bus: EventBus):
        super().__init__(model="cube", scale=(1.5, 0.4, 0.6), position=position, visible=False, collider="box")
        self.millet_fill = millet_fill
        self.event_bus = event_bus
        self.is_filled = False

    def get_prompt(self) -> str:
        if not self.is_filled:
            return "[E] Насипати проса в годівницю для курей"
        return "У годівниці вже насипано золотого проса"

    def interact(self, player) -> None:
        if not self.is_filled:
            self.is_filled = True
            self.millet_fill.enabled = True
            self.event_bus.publish("ITEM_COLLECTED", "chickens_fed")
            self.event_bus.publish("NOTIFY", "Ви насипали проса! Кури клюють зерно.")
        else:
            self.event_bus.publish("NOTIFY", "Кури вже нагодовані просом!")


class GranaryBankEntity(IInteractable):
    RESOURCE_KEYS = [
        "wood", "hay", "grass", "alfalfa", "straw", "grain", "manure", "chicken_droppings", "spoiled_food", "humus", "water_bucket", "egg", "feathers", "fish",
        "wolf_pelt", "hare_pelt", "fox_pelt", "wax", "linen", "flax", "blackberry", "mushrooms", "st_johns_wort", "wheat", "millet", "barley", "oats",
        "apple", "pear", "plum", "cherry", "raspberry", "currant", "redcurrant",
    ]

    def __init__(self, position: Vec3, event_bus: EventBus, inventory_ref: dict, bank_storage_ref: dict):
        self.event_bus = event_bus
        self.inventory = inventory_ref
        self.bank_storage = bank_storage_ref
        self.entity = OstrivFarmBuilder.build_granary_warehouse(position)
        self.entity.collider = "box"
        self.entity.interactable_ref = self

    def get_prompt(self) -> str:
        total_carried = sum(v for k, v in self.inventory.items() if k in self.RESOURCE_KEYS)
        total_banked = sum(self.bank_storage.values())
        return f"[E] Комора (Банк ресурсів): здати ресурси (у вас: {total_carried} | у коморі: {total_banked})"

    def interact(self, player) -> None:
        deposited = 0
        for key in self.RESOURCE_KEYS:
            qty = self.inventory.get(key, 0)
            if qty > 0:
                self.bank_storage[key] = self.bank_storage.get(key, 0) + qty
                del self.inventory[key]
                deposited += qty

        self.event_bus.publish("INVENTORY_CHANGED", None)
        if deposited > 0:
            self.event_bus.publish("NOTIFY", f"Здано в Комору ресурсів: {deposited} од.!")
        else:
            total_banked = sum(self.bank_storage.values())
            self.event_bus.publish("NOTIFY", f"У Коморі зберігається всього {total_banked} од. ресурсів.")


class MarketStallEntity(IInteractable):
    """
    Ярмаркова ятка з динамічним асортиментом (оновлюється кожні 20 ігрових хвилин,
    загальний пул вільних товарів у рандомі від 20 до 100 одиниць).
    """

    REFRESH_INTERVAL_GAME_SECONDS = 20 * 60  # 20 ігрових хвилин

    def __init__(
        self,
        stall_id: str,
        title: str,
        position: Vec3,
        stripe_rgb: tuple[int, int, int],
        full_goods_pool: list[str],
        time_manager,
        event_bus: EventBus,
        is_smithy: bool = False,
    ):
        self.stall_id = stall_id
        self.title = title
        self.full_goods_pool = full_goods_pool
        self.time_manager = time_manager
        self.event_bus = event_bus
        self._game_elapsed = 0.0
        self.current_stock: dict[str, int] = {}

        self.entity = OstrivFarmBuilder.build_market_stall(position, stripe_rgb, is_smithy=is_smithy)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self.refresh_stock()

    def refresh_stock(self) -> None:
        """Оновлює асортимент ятки: випадковий набір товарів із сумарною кількістю від 20 до 100 од."""
        self.current_stock.clear()
        total_items = random.randint(20, 100)
        chosen_items = random.sample(self.full_goods_pool, k=min(len(self.full_goods_pool), random.randint(6, len(self.full_goods_pool))))
        for item_id in chosen_items:
            self.current_stock[item_id] = 1
        remaining = max(0, total_items - len(chosen_items))
        for _ in range(remaining):
            pick = random.choice(chosen_items)
            self.current_stock[pick] += 1

    def update(self, game_dt: float) -> None:
        self._game_elapsed += game_dt
        if self._game_elapsed >= self.REFRESH_INTERVAL_GAME_SECONDS:
            self._game_elapsed -= self.REFRESH_INTERVAL_GAME_SECONDS
            self.refresh_stock()

    def get_prompt(self) -> str:
        if not self.time_manager.is_fair_open:
            return f"{self.title} (Ярмарок зачинено вночі, приходьте вдень)"
        total_avail = sum(self.current_stock.values())
        return f"[E] Відкрити товари ятки ({total_avail} од. в наявності): {self.title}"

    def interact(self, player) -> None:
        if not self.time_manager.is_fair_open:
            self.event_bus.publish("NOTIFY", "Вночі ярмарок порожній! Приходьте вдень (06:00–19:30).")
            return
        self.event_bus.publish("OPEN_TRADE_MENU", self)


class MilkBarrelEntity(IInteractable):
    """
    Дерев'яна бочка на фермі: сюди можна злити свіже молоко.
    Через 120 секунд молоко перетворюється на кисляк і сметану!
    """

    FERMENT_SECONDS = 120.0  # 120 секунд

    def __init__(self, position: Vec3, event_bus: EventBus, player_state):
        self.event_bus = event_bus
        self.player_state = player_state
        self.entity, self.liquid_surface = OstrivFarmBuilder.build_milk_barrel(position)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self.state = "EMPTY"  # 'EMPTY', 'FERMENTING', 'READY'
        self.timer = 0.0

    def update(self, dt: float) -> None:
        if self.state == "FERMENTING":
            self.timer -= dt
            if self.timer <= 0:
                self.state = "READY"
                self.liquid_surface.texture = TextureFactory.create_solid_texture((248, 244, 218, 255), noise=3)
                self.event_bus.publish("NOTIFY", "Молоко в бочці заквасилося! Готові кисляк і сметана!")

    def get_prompt(self) -> str:
        if self.state == "EMPTY":
            milk_cnt = self.player_state.inventory.get("milk", 0)
            return f"[E] Злити свіже молоко в бочку (у вас: {milk_cnt} глек.)"
        elif self.state == "FERMENTING":
            return f"Молоко в бочці заквашується... залишилось {max(1, int(self.timer))} сек"
        return "[E] Забрати з бочки кисляк і сметану"

    def interact(self, player) -> None:
        if self.state == "EMPTY":
            milk_cnt = self.player_state.inventory.get("milk", 0)
            if milk_cnt <= 0:
                self.event_bus.publish("NOTIFY", "У вас немає свіжого молока! Подоїть корів із відром у руці.")
                return
            self.player_state.inventory["milk"] = milk_cnt - 1
            if self.player_state.inventory["milk"] <= 0:
                del self.player_state.inventory["milk"]
            self.event_bus.publish("INVENTORY_CHANGED", self.player_state)

            self.state = "FERMENTING"
            self.timer = self.FERMENT_SECONDS
            self.liquid_surface.enabled = True
            self.liquid_surface.texture = TextureFactory.create_solid_texture((245, 242, 232, 255), noise=2)
            self.event_bus.publish("NOTIFY", "Молоко злито в бочку! Через 120 сек вийде кисляк і сметана.")
        elif self.state == "FERMENTING":
            self.event_bus.publish("NOTIFY", f"Заквашування триває: ще {max(1, int(self.timer))} сек.")
        elif self.state == "READY":
            self.state = "EMPTY"
            self.liquid_surface.enabled = False
            self.event_bus.publish("RESOURCE_GAINED", ("sour_milk", 1))
            self.event_bus.publish("RESOURCE_GAINED", ("sour_cream", 1))
            self.event_bus.publish("NOTIFY", "Зібрано з бочки: +1 Кисляк та +1 Сметана!")


class CheesePressEntity(IInteractable):
    """
    Дерев'яний прес поруч із бочкою: якщо завантажити кисляк, через 120 секунд виходить сир з коров'ячого молока!
    """

    PRESS_SECONDS = 120.0  # 120 секунд

    def __init__(self, position: Vec3, event_bus: EventBus, player_state):
        self.event_bus = event_bus
        self.player_state = player_state
        self.entity, self.cheese_form = OstrivFarmBuilder.build_cheese_press(position)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self.state = "EMPTY"  # 'EMPTY', 'PRESSING', 'READY'
        self.timer = 0.0

    def update(self, dt: float) -> None:
        if self.state == "PRESSING":
            self.timer -= dt
            if self.timer <= 0:
                self.state = "READY"
                self.cheese_form.texture = TextureFactory.create_solid_texture((232, 188, 54, 255), noise=6)
                self.event_bus.publish("NOTIFY", "Прес завершив роботу! Сир з коров'ячого молока готовий!")

    def get_prompt(self) -> str:
        if self.state == "EMPTY":
            sm_cnt = self.player_state.inventory.get("sour_milk", 0)
            return f"[E] Завантажити кисляк у дерев'яний прес (у вас: {sm_cnt})"
        elif self.state == "PRESSING":
            return f"Сир відтискається під пресом... залишилось {max(1, int(self.timer))} сек"
        return "[E] Забрати готовий сир з коров'ячого молока"

    def interact(self, player) -> None:
        if self.state == "EMPTY":
            sm_cnt = self.player_state.inventory.get("sour_milk", 0)
            if sm_cnt <= 0:
                self.event_bus.publish("NOTIFY", "У вас немає кисляку! Спочатку злийте молоко в бочку поруч.")
                return
            self.player_state.inventory["sour_milk"] = sm_cnt - 1
            if self.player_state.inventory["sour_milk"] <= 0:
                del self.player_state.inventory["sour_milk"]
            self.event_bus.publish("INVENTORY_CHANGED", self.player_state)

            self.state = "PRESSING"
            self.timer = self.PRESS_SECONDS
            self.cheese_form.enabled = True
            self.cheese_form.texture = TextureFactory.create_solid_texture((246, 242, 224, 255), noise=3)
            self.event_bus.publish("NOTIFY", "Кисляк закладено в прес! Через 120 сек буде готовий сир.")
        elif self.state == "PRESSING":
            self.event_bus.publish("NOTIFY", f"Сир ще під пресом: залишилось {max(1, int(self.timer))} сек.")
        elif self.state == "READY":
            self.state = "EMPTY"
            self.cheese_form.enabled = False
            self.event_bus.publish("RESOURCE_GAINED", ("cow_cheese", 1))
            self.event_bus.publish("NOTIFY", "Ви дістали з преса: +1 Сир з коров'ячого молока!")


class PlayerHouseDoorEntity(Entity, IInteractable):
    """Двері хати гравця: натисніть [E], щоб увійти всередину або вийти на двір."""

    def __init__(self, position: Vec3, inside_pos: Vec3, outside_pos: Vec3, event_bus: EventBus):
        door_tex = TextureFactory.create_solid_texture((92, 54, 28, 255), noise=8)
        super().__init__(model="cube", scale=(1.1, 2.0, 0.16), position=position, texture=door_tex, collider="box")
        self.inside_pos = inside_pos
        self.outside_pos = outside_pos
        self.event_bus = event_bus

    def get_prompt(self) -> str:
        return "[E] Увійти у свою хату / вийти на двір"

    def interact(self, player) -> None:
        if player.z < self.z - 1.5:
            player.position = Vec3(self.outside_pos.x, 2.0, self.outside_pos.z)
            self.event_bus.publish("NOTIFY", "Ви вийшли з хати на двір.")
        else:
            player.position = Vec3(self.inside_pos.x, 2.0, self.inside_pos.z)
            self.event_bus.publish("NOTIFY", "Ви увійшли у свою хату! Тут є ліжко, скриня та піч.")


class HouseBedEntity(Entity, IInteractable):
    """Деталізоване односпальне ліжко з подушкою, застелене полотняним простирадлом."""

    def __init__(self, position: Vec3, event_bus: EventBus, player_state):
        super().__init__(position=position)
        self.event_bus = event_bus
        self.player_state = player_state

        wood_tex = TextureFactory.create_plank_texture((108, 68, 36))
        sheet_tex = TextureFactory.create_linen_bedsheet_texture()
        pillow_tex = TextureFactory.create_solid_texture((245, 241, 230, 255), noise=4)

        # Дерев'яна рама односпального ліжка, 4 ніжки та бильця (узголів'я і задня спинка)
        Entity(parent=self, model="cube", scale=(1.15, 0.24, 2.15), position=(0, 0.22, 0), texture=wood_tex, collider="box")
        for lx in (-0.50, 0.50):
            for lz in (-0.98, 0.98):
                Entity(parent=self, model="cube", scale=(0.12, 0.45, 0.12), position=(lx, 0.22, lz), texture=wood_tex)
        # Високе дерев'яне узголів'я та нижня спинка
        Entity(parent=self, model="cube", scale=(1.18, 0.88, 0.12), position=(0, 0.44, -1.02), texture=wood_tex)
        Entity(parent=self, model="cube", scale=(1.18, 0.56, 0.12), position=(0, 0.28, 1.02), texture=wood_tex)
        # Матрац, застелений лляним полотняним простирадлом + складена ковдра в ногах
        Entity(parent=self, model="cube", scale=(1.04, 0.16, 1.94), position=(0, 0.40, 0), texture=sheet_tex)
        Entity(parent=self, model="cube", scale=(1.02, 0.10, 0.42), position=(0, 0.50, 0.68), texture=sheet_tex)
        # Пухка біла подушка біля узголів'я
        Entity(parent=self, model="sphere", scale=(0.74, 0.22, 0.48), position=(0, 0.54, -0.68), texture=pillow_tex)

    def get_prompt(self) -> str:
        return "[E] Відпочити на односпальному ліжку (відновити HP і Стаміну)"

    def interact(self, player) -> None:
        self.player_state.hp = float(self.player_state.max_hp)
        self.player_state.stamina = float(self.player_state.max_stamina)
        self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
        self.event_bus.publish("NOTIFY", "Ви добре виспались на ліжку! HP та Стаміну повністю відновлено.")


class HouseChestEntity(Entity, IInteractable):
    """Скриня всередині хати гравця: відкривається через [E] у стилі Valheim (перетягування / перенесення речей)."""

    def __init__(self, position: Vec3, event_bus: EventBus, player_state):
        chest_tex = TextureFactory.create_plank_texture((112, 72, 36))
        super().__init__(model="cube", scale=(1.35, 0.75, 0.85), position=position, texture=chest_tex, collider="box")
        self.event_bus = event_bus
        self.player_state = player_state

    def get_prompt(self) -> str:
        stored_total = sum(self.player_state.chest_storage.values())
        return f"[E] Відкрити скриню у хаті (Valheim-сховище | у скрині: {stored_total} од.)"

    def interact(self, player) -> None:
        self.event_bus.publish("OPEN_CHEST_MENU", self)


class HouseStoveEntity(Entity, IInteractable):
    """
    Деталізована українська піч усередині хати персонажа (за референсом):
    побілений глиняний корпус із дровником внизу, чавунною плитою, склепінням черені,
    полицями з глиняними горщиками та димарем до стелі.
    """

    def __init__(self, position: Vec3, event_bus: EventBus, rotation_y: float = 90.0):
        super().__init__(position=position, rotation=(0, rotation_y, 0))
        self.event_bus = event_bus

        white_clay = TextureFactory.create_lime_whitewash_texture()
        front_tex = TextureFactory.create_traditional_stove_texture()
        iron_tex = TextureFactory.create_solid_texture((44, 46, 50, 255), noise=8)
        pot_tex = TextureFactory.create_solid_texture((156, 78, 42, 255), noise=10)
        wood_tex = TextureFactory.create_solid_texture((112, 74, 38, 255), noise=10)

        # Нижня основа печі з дровником і топкою (спереду текстура з дверцятами та дровами)
        Entity(parent=self, model="cube", scale=(1.75, 1.05, 1.45), position=(0, 0.52, 0), texture=white_clay, collider="box")
        Entity(parent=self, model="quad", scale=(1.72, 1.02), position=(0, 0.52, -0.73), texture=front_tex, double_sided=True)

        # Чавунна варильна плита та казанок на ній
        Entity(parent=self, model="cube", scale=(1.65, 0.08, 0.85), position=(0, 1.08, -0.35), texture=iron_tex)
        Entity(parent=self, model="sphere", scale=(0.36, 0.28, 0.36), position=(-0.35, 1.22, -0.35), texture=iron_tex)
        Entity(parent=self, model="sphere", scale=(0.30, 0.32, 0.30), position=(0.32, 1.24, -0.35), texture=pot_tex)

        # Верхня надбудова печі (лежанка, черінь із темною аркою, полички та високий димар)
        Entity(parent=self, model="cube", scale=(1.65, 0.95, 0.85), position=(0, 1.52, 0.28), texture=white_clay)
        Entity(parent=self, model="cube", scale=(1.75, 0.14, 1.35), position=(0, 2.02, 0.02), texture=white_clay)
        # Димар до стелі
        Entity(parent=self, model="cube", scale=(0.68, 1.05, 0.68), position=(0, 2.55, 0.15), texture=white_clay)
        Entity(parent=self, model="cube", scale=(0.82, 0.12, 0.82), position=(0, 2.95, 0.15), texture=white_clay)

        # Глиняні глечики на верхній полиці печі та кочерга збоку
        for px in (-0.58, 0.58):
            Entity(parent=self, model="sphere", scale=(0.28, 0.34, 0.28), position=(px, 2.24, -0.25), texture=pot_tex)
        Entity(parent=self, model="cube", scale=(0.05, 1.35, 0.05), position=(-0.92, 0.72, -0.55), texture=iron_tex)
        Entity(parent=self, model="cube", scale=(0.24, 0.32, 0.05), position=(-0.92, 0.22, -0.55), texture=wood_tex)

    def get_prompt(self) -> str:
        return "[E] Піч у хаті (готувати страви з дров та інгредієнтів)"

    def interact(self, player) -> None:
        self.event_bus.publish("OPEN_COOK_MENU", None)


class ForestForageEntity(Entity, IInteractable, ISeasonalObserver):
    """Лісові рослини та дари лісу (ожина за референсом, гриби, звіробій, льон) з відновленням."""

    FORAGE_STYLES = {
        "blackberry": ("Кущ ожини", (92, 152, 54, 255), (1.25, 0.85, 1.25)),
        "mushrooms": ("Лісові гриби", (176, 126, 78, 255), (0.75, 0.48, 0.75)),
        "st_johns_wort": ("Звіробій", (228, 182, 34, 255), (0.85, 0.65, 0.85)),
        "flax": ("Посів льону", (78, 128, 198, 255), (1.15, 0.85, 1.15)),
    }
    RESPAWN_SECONDS = 150.0

    def __init__(self, forage_type: str, position: Vec3, event_bus: EventBus):
        self.forage_type = forage_type
        self.display_name, rgba, sc = self.FORAGE_STYLES[forage_type]
        super().__init__(position=position)
        self.event_bus = event_bus
        self.available = True
        self.respawn_timer = 0.0
        self.current_season = Season.SUMMER

        if forage_type == "blackberry":
            bush_tex = TextureFactory.create_blackberry_bush_texture()
            stem_tex = TextureFactory.create_solid_texture((86, 62, 36, 255), noise=8)
            ripe_tex = TextureFactory.create_solid_texture((44, 16, 58, 255), noise=3)
            unripe_tex = TextureFactory.create_solid_texture((198, 88, 92, 255), noise=4)

            # Гілки та розлоге листя куща ожини (як на фото-референсі)
            Entity(parent=self, model="cube", scale=(0.10, 0.65, 0.10), position=(0, 0.32, 0), texture=stem_tex)
            for bx, by, bz, sx, sy, sz in [
                (0.0, 0.55, 0.0, 1.25, 0.68, 1.15),
                (-0.36, 0.44, 0.22, 0.85, 0.52, 0.85),
                (0.38, 0.46, -0.18, 0.82, 0.55, 0.82),
            ]:
                Entity(parent=self, model="sphere", scale=(sx, sy, sz), position=(bx, by, bz), texture=bush_tex)

            # Темні стиглі та рожево-червоні ягоди на гілках
            for px, py, pz, is_ripe in [
                (-0.15, 0.72, -0.25, True),
                (0.22, 0.62, -0.32, False),
                (-0.42, 0.52, 0.35, False),
                (0.12, 0.48, 0.42, True),
                (0.45, 0.56, -0.12, False),
            ]:
                Entity(parent=self, model="sphere", scale=(0.14, 0.14, 0.14), position=(px, py, pz), texture=ripe_tex if is_ripe else unripe_tex)
        else:
            tex = TextureFactory.create_solid_texture(rgba, noise=14)
            Entity(
                parent=self,
                model="sphere" if forage_type == "mushrooms" else "cube",
                scale=sc,
                position=(0, sc[1] / 2.0, 0),
                texture=tex,
            )

        Entity(parent=self, model="cube", scale=(1.3, 0.9, 1.3), position=(0, 0.45, 0), visible=False, collider="box")

    def update_regrowth(self, dt: float) -> None:
        if not self.available and self.current_season != Season.WINTER:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.available = True
                self.enabled = True

    def on_season_changed(self, new_season: Season) -> None:
        self.current_season = new_season
        self.available = new_season != Season.WINTER
        self.enabled = self.available

    def get_prompt(self) -> str:
        return f"[E] Зібрати у лісі: {self.display_name}"

    def interact(self, player) -> None:
        if not self.available:
            return
        self.available = False
        self.respawn_timer = self.RESPAWN_SECONDS
        self.enabled = False
        self.event_bus.publish("RESOURCE_GAINED", (self.forage_type, 2))
        self.event_bus.publish("SKILL_XP", ("hunting", 6.0))
        self.event_bus.publish("NOTIFY", f"Зібрано у лісі ({self.display_name}): +2 од.! Відновиться за ~{int(self.RESPAWN_SECONDS)} сек.")


class CompostPitEntity(Entity, IInteractable):
    """
    Гнійник на краю села:
    сюди можна скидати курячий послід, коров'ячий гній та зіпсовану їжу,
    і отримувати перегній (`humus`), який слугує добривом для полів.
    """

    COMPOST_SECONDS = 45.0

    def __init__(self, position: Vec3, event_bus: EventBus, player_state):
        super().__init__(position=position)
        self.event_bus = event_bus
        self.player_state = player_state
        self.organic_units = 0
        self.humus_ready = 1
        self.compost_timer = 0.0

        log_tex = TextureFactory.create_log_wall_texture()
        raw_tex = TextureFactory.create_solid_texture((96, 68, 34, 255), noise=18)
        humus_tex = TextureFactory.create_solid_texture((46, 32, 20, 255), noise=16)

        # Дерев'яний короб гнійника з колод
        Entity(parent=self, model="cube", scale=(4.4, 0.85, 0.24), position=(0, 0.42, -1.7), texture=log_tex, collider="box")
        Entity(parent=self, model="cube", scale=(4.4, 0.85, 0.24), position=(0, 0.42, 1.7), texture=log_tex, collider="box")
        Entity(parent=self, model="cube", scale=(0.24, 0.85, 3.6), position=(-2.1, 0.42, 0), texture=log_tex, collider="box")
        Entity(parent=self, model="cube", scale=(0.24, 0.85, 3.6), position=(2.1, 0.42, 0), texture=log_tex, collider="box")

        # Купа органів і перегною всередині
        self.pile_mesh = Entity(parent=self, model="sphere", scale=(3.6, 0.95, 2.8), position=(0, 0.42, 0), texture=humus_tex)
        self._raw_tex = raw_tex
        self._humus_tex = humus_tex

    def update_compost(self, dt: float) -> None:
        if self.organic_units > 0:
            self.compost_timer -= dt
            if self.compost_timer <= 0:
                produced = self.organic_units
                self.organic_units = 0
                self.humus_ready += produced
                self.pile_mesh.texture = self._humus_tex
                self.event_bus.publish("NOTIFY", f"У гнійнику визрів перегній (+{produced} Перегній)! Можна забрати на добриво.")

    def _count_player_organic(self) -> int:
        inv = self.player_state.inventory
        return inv.get("chicken_droppings", 0) + inv.get("manure", 0) + inv.get("spoiled_food", 0)

    def get_prompt(self) -> str:
        org_c = self._count_player_organic()
        if self.humus_ready > 0:
            return f"[E] Забрати готовий Перегній-добриво ({self.humus_ready} од.) або скинути відходи (у вас: {org_c})"
        if self.organic_units > 0:
            return f"Гнійник перепріває ({self.organic_units} од.)... перегній буде готовий через {max(1, int(self.compost_timer))} сек"
        return f"[E] Скинути у гнійник курячий послід, коров'ячий гній чи зіпсовану їжу (у вас: {org_c})"

    def interact(self, player) -> None:
        if self.humus_ready > 0:
            qty = self.humus_ready
            self.humus_ready = 0
            self.event_bus.publish("RESOURCE_GAINED", ("humus", qty))
            self.event_bus.publish("SKILL_XP", ("farming", 8.0 * qty))
            self.event_bus.publish("NOTIFY", f"Ви набрали з гнійника +{qty} Перегній (родюче добриво для полів)!")
            return

        dumped = 0
        for k in ("chicken_droppings", "manure", "spoiled_food"):
            cnt = self.player_state.inventory.get(k, 0)
            if cnt > 0:
                dumped += cnt
                del self.player_state.inventory[k]

        if dumped > 0:
            self.organic_units += dumped
            self.compost_timer = self.COMPOST_SECONDS
            self.pile_mesh.texture = self._raw_tex
            self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
            self.event_bus.publish("NOTIFY", f"Скинуто у гнійник {dumped} од. органіки! Через {int(self.COMPOST_SECONDS)} сек утвориться перегній.")
        elif self.organic_units > 0:
            self.event_bus.publish("NOTIFY", f"Органіка перепріває у перегній: залишилось {max(1, int(self.compost_timer))} сек.")
        else:
            self.event_bus.publish("NOTIFY", "У вас немає курячого посліду, коров'ячого гною чи зіпсованої їжі.")


class ChurchBellTowerEntity(Entity, IInteractable):
    """
    Церковна дзвіниця поруч із церквою:
    коли посмикати мотузку дзвіниці ([E]), дзвони розгойдуються і лунає святковий церковний передзвін!
    """

    def __init__(self, position: Vec3, event_bus: EventBus):
        super().__init__(position=position)
        self.event_bus = event_bus
        self._ring_timer = 0.0
        self._bell_audio = None

        stone_tex = TextureFactory.create_solid_texture((224, 212, 186, 255), noise=10)
        wood_tex = TextureFactory.create_plank_texture((102, 64, 34))
        roof_tex = TextureFactory.create_solid_texture((46, 98, 68, 255), noise=8)
        gold_tex = TextureFactory.create_solid_texture((232, 182, 38, 255), noise=5)
        rope_tex = TextureFactory.create_solid_texture((196, 166, 108, 255), noise=8)

        # Нижній ярус дзвіниці
        Entity(parent=self, model="cube", scale=(3.4, 3.6, 3.4), position=(0, 1.8, 0), texture=stone_tex, collider="box")
        # Стовпи верхнього ярусу дзвонів
        for px in (-1.35, 1.35):
            for pz in (-1.35, 1.35):
                Entity(parent=self, model="cube", scale=(0.26, 2.6, 0.26), position=(px, 4.9, pz), texture=wood_tex)
        # Шатровий дах і золотий купол із хрестом
        Entity(parent=self, model="cube", scale=(3.8, 0.35, 3.8), position=(0, 6.25, 0), texture=roof_tex)
        Entity(parent=self, model="sphere", scale=(1.5, 1.6, 1.5), position=(0, 7.1, 0), texture=gold_tex)
        Entity(parent=self, model="cube", scale=(0.12, 0.95, 0.12), position=(0, 8.2, 0), texture=gold_tex)
        Entity(parent=self, model="cube", scale=(0.55, 0.12, 0.12), position=(0, 8.35, 0), texture=gold_tex)

        # Великий та малий дзвони під шатром
        self.big_bell = Entity(parent=self, model="sphere", scale=(1.05, 1.15, 1.05), position=(0, 5.1, 0), texture=gold_tex)
        self.small_bell = Entity(parent=self, model="sphere", scale=(0.65, 0.72, 0.65), position=(0.75, 5.3, 0.45), texture=gold_tex)

        # Мотузка дзвіниці, за яку можна посмикати знизу (+Z)
        self.rope = Entity(parent=self, model="cube", scale=(0.07, 4.2, 0.07), position=(0, 2.6, 1.85), texture=rope_tex, collider="box")
        self._prepare_festive_bell_wav()

    def _prepare_festive_bell_wav(self) -> str | None:
        """Генерує святковий церковний передзвін у WAV-файл (без зовнішніх залежностей) для відтворення."""
        import math
        import os
        import struct
        import wave

        os.makedirs("sound", exist_ok=True)
        wav_path = os.path.join("sound", "church_festive_bells.wav")
        if os.path.exists("church_festive_bells.wav") and not os.path.exists(wav_path):
            try:
                os.replace("church_festive_bells.wav", wav_path)
            except Exception:
                pass
        if os.path.exists(wav_path):
            return wav_path
        try:
            sample_rate = 22050
            duration = 4.2
            n_samples = int(sample_rate * duration)
            # Святковий акорд дзвонів (До-Мі-Соль-До октавою вище) з ударними акцентами
            strikes = [
                (0.00, 523.25, 0.42),   # C5
                (0.45, 659.25, 0.36),   # E5
                (0.85, 783.99, 0.38),   # G5
                (1.30, 1046.50, 0.34),  # C6
                (1.75, 783.99, 0.36),   # G5
                (2.15, 659.25, 0.36),   # E5
                (2.60, 523.25, 0.45),   # C5 (благовіст)
                (3.15, 1046.50, 0.38),  # C6
            ]
            with wave.open(wav_path, "w") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                frames = bytearray()
                for i in range(n_samples):
                    t = i / sample_rate
                    val = 0.0
                    for t0, freq, amp in strikes:
                        dt_s = t - t0
                        if dt_s >= 0:
                            env = math.exp(-dt_s * 1.65)
                            # Обертони дзвона (основний тон + унтертон + терція)
                            tone = (
                                math.sin(2.0 * math.pi * freq * dt_s)
                                + 0.45 * math.sin(2.0 * math.pi * (freq * 0.5) * dt_s)
                                + 0.25 * math.sin(2.0 * math.pi * (freq * 1.189) * dt_s)
                            )
                            val += amp * env * tone
                    val = max(-0.95, min(0.95, val * 0.65))
                    frames.extend(struct.pack("<h", int(val * 32767)))
                wf.writeframes(bytes(frames))
            return wav_path
        except Exception:
            return None

    def _play_bell_sound(self) -> None:
        wav_path = self._prepare_festive_bell_wav()
        if not wav_path:
            return
        try:
            import winsound
            winsound.PlaySound(wav_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            return
        except Exception:
            pass
        try:
            from ursina import Audio
            Audio(wav_path, autoplay=True, loop=False)
        except Exception:
            pass

    def update_bell(self, dt: float) -> None:
        import math
        if self._ring_timer > 0:
            self._ring_timer -= dt
            swing = math.sin(self._ring_timer * 14.0) * 24.0
            self.big_bell.rotation_z = swing
            self.small_bell.rotation_z = -swing * 1.25
            self.rope.y = 2.6 - abs(math.sin(self._ring_timer * 14.0)) * 0.28
        else:
            self.big_bell.rotation_z = 0
            self.small_bell.rotation_z = 0
            self.rope.y = 2.6

    def get_prompt(self) -> str:
        return "[E] Посмикати мотузку дзвіниці (святковий церковний передзвін)"

    def interact(self, player) -> None:
        self._ring_timer = 4.2
        self._play_bell_sound()
        self.event_bus.publish("NOTIFY", "ДЗВІН-ДЗЕЛЕНЬ! Над слободою лунають святкові церковні дзвони!")


class ShadoofWellEntity(Entity, IInteractable):
    """
    Криниця у стилі ЖУРАВЕЛЬ у дворі церкви:
    Покроковий процес набору води:
    1) Повісити порожнє відро (`bucket`) на гак журавля [E]
    2) Опустити журавель із відром у криницю [E]
    3) Набрати води та підняти журавель [E]
    4) Забрати з гака повне відро з водою (`water_bucket`) [E]
    """

    def __init__(self, position: Vec3, event_bus: EventBus, player_state):
        super().__init__(position=position)
        self.event_bus = event_bus
        self.player_state = player_state
        # Стани: 'IDLE' -> 'BUCKET_HUNG' -> 'LOWERED' -> 'FILLED_UP'
        self.step = "IDLE"

        log_tex = TextureFactory.create_log_wall_texture()
        wood_tex = TextureFactory.create_plank_texture((112, 74, 38))
        water_tex = TextureFactory.create_solid_texture((42, 132, 188, 255), noise=4)
        iron_tex = TextureFactory.create_solid_texture((54, 58, 64, 255), noise=6)

        # Зруб криниці та вода всередині
        Entity(parent=self, model="cube", scale=(1.75, 1.05, 1.75), position=(0, 0.52, 0), texture=log_tex, collider="box")
        Entity(parent=self, model="cube", scale=(1.35, 0.12, 1.35), position=(0, 0.72, 0), texture=water_tex)

        # Високий опорний стовп-соха з розсохою збоку
        Entity(parent=self, model="cube", scale=(0.28, 3.2, 0.28), position=(-2.1, 1.6, 0), texture=wood_tex, collider="box")

        # Коромисло журавля (pivot на вершині стовпа)
        self.beam_pivot = Entity(parent=self, position=(-2.1, 3.05, 0), rotation=(0, 0, 18))
        Entity(parent=self.beam_pivot, model="cube", scale=(4.6, 0.16, 0.16), position=(0.75, 0, 0), texture=wood_tex)
        # Противага (камінь/колода) на короткому кінці журавля
        Entity(parent=self.beam_pivot, model="sphere", scale=(0.55, 0.55, 0.55), position=(-1.45, -0.35, 0), texture=log_tex)
        # Жердина-очеп з гаком на довгому кінці над криницею
        self.hook_rod = Entity(parent=self.beam_pivot, model="cube", scale=(0.07, 1.75, 0.07), position=(2.75, -0.88, 0), rotation=(0, 0, -18), texture=wood_tex)
        # Відро на гаку журавля
        self.hanging_bucket = Entity(parent=self.hook_rod, model="cube", scale=(0.36, 0.42, 0.36), position=(0, -0.95, 0), texture=wood_tex, enabled=False)
        self.bucket_water_fill = Entity(parent=self.hanging_bucket, model="cube", scale=(0.88, 0.12, 0.88), position=(0, 0.46, 0), texture=water_tex, enabled=False)
        Entity(parent=self.hook_rod, model="cube", scale=(0.12, 0.18, 0.06), position=(0, -0.74, 0), texture=iron_tex)

    def _sync_visuals(self) -> None:
        if self.step == "IDLE":
            self.beam_pivot.rotation_z = 18
            self.hook_rod.rotation_z = -18
            self.hanging_bucket.enabled = False
            self.bucket_water_fill.enabled = False
        elif self.step == "BUCKET_HUNG":
            self.beam_pivot.rotation_z = 18
            self.hook_rod.rotation_z = -18
            self.hanging_bucket.enabled = True
            self.bucket_water_fill.enabled = False
        elif self.step == "LOWERED":
            self.beam_pivot.rotation_z = -24
            self.hook_rod.rotation_z = 24
            self.hanging_bucket.enabled = True
            self.bucket_water_fill.enabled = True
        elif self.step == "FILLED_UP":
            self.beam_pivot.rotation_z = 16
            self.hook_rod.rotation_z = -16
            self.hanging_bucket.enabled = True
            self.bucket_water_fill.enabled = True

    def get_prompt(self) -> str:
        if self.step == "IDLE":
            b_cnt = self.player_state.inventory.get("bucket", 0)
            return f"[E] Криниця-журавель: повісити відро на кінець гака (у вас відер: {b_cnt})"
        elif self.step == "BUCKET_HUNG":
            return "[E] Опустити журавель із відром у криницю за водою"
        elif self.step == "LOWERED":
            return "[E] Набрати води та підняти журавель із криниці"
        return "[E] Забрати з гака журавля повне відро з водою"

    def interact(self, player) -> None:
        if self.step == "IDLE":
            b_cnt = self.player_state.inventory.get("bucket", 0)
            if b_cnt <= 0:
                self.event_bus.publish("NOTIFY", "Спочатку візьміть або купіть порожнє Відро, щоб повісити на гак журавля!")
                return
            self.player_state.inventory["bucket"] = b_cnt - 1
            if self.player_state.inventory["bucket"] <= 0:
                del self.player_state.inventory["bucket"]
            self.step = "BUCKET_HUNG"
            self._sync_visuals()
            self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
            self.event_bus.publish("NOTIFY", "Ви повісили порожнє відро на кінець гака журавля.")
        elif self.step == "BUCKET_HUNG":
            self.step = "LOWERED"
            self._sync_visuals()
            self.event_bus.publish("NOTIFY", "Журавель опустив відро у холодну криничну воду!")
        elif self.step == "LOWERED":
            self.step = "FILLED_UP"
            self._sync_visuals()
            self.event_bus.publish("NOTIFY", "Ви набрали води та підняли журавель вгору!")
        elif self.step == "FILLED_UP":
            self.step = "IDLE"
            self._sync_visuals()
            self.event_bus.publish("ITEM_COLLECTED", "water_bucket")
            self.event_bus.publish("RESOURCE_GAINED", ("water_bucket", 1))
            self.event_bus.publish("NOTIFY", "Ви зняли з гака повне Відро з водою (+1 Відро з водою)!")


class CossackWeaponRackEntity(Entity, IInteractable):
    """
    Декор біля стіни хати Сотника: старовинна українська зброя —
    гармати на лафеті, пістолі, мушкети, шаблюки, коса, вила та довбня.
    """

    def __init__(self, position: Vec3):
        super().__init__(position=position)
        wood_tex = TextureFactory.create_plank_texture((98, 60, 32))
        iron_tex = TextureFactory.create_solid_texture((48, 52, 58, 255), noise=8)
        bronze_tex = TextureFactory.create_solid_texture((156, 122, 46, 255), noise=8)
        steel_tex = TextureFactory.create_solid_texture((188, 194, 202, 255), noise=4)

        # Дерев'яна стійка-піраміда для зброї біля стіни хати
        Entity(parent=self, model="cube", scale=(3.4, 0.16, 0.65), position=(0, 0.08, 0), texture=wood_tex, collider="box")
        Entity(parent=self, model="cube", scale=(0.14, 1.9, 0.14), position=(-1.55, 0.95, -0.22), texture=wood_tex)
        Entity(parent=self, model="cube", scale=(0.14, 1.9, 0.14), position=(1.55, 0.95, -0.22), texture=wood_tex)
        Entity(parent=self, model="cube", scale=(3.4, 0.12, 0.12), position=(0, 1.45, -0.22), texture=wood_tex)

        # 1. Старовинна козацька гармата на дерев'яному лафеті з колесами (збоку від стійки)
        Entity(parent=self, model="cube", scale=(0.85, 0.34, 1.15), position=(-2.35, 0.36, 0.25), texture=wood_tex)
        Entity(parent=self, model="sphere", scale=(0.14, 0.68, 0.68), position=(-2.82, 0.34, 0.45), texture=wood_tex)
        Entity(parent=self, model="sphere", scale=(0.14, 0.68, 0.68), position=(-1.88, 0.34, 0.45), texture=wood_tex)
        Entity(parent=self, model="cube", scale=(0.30, 0.30, 1.45), position=(-2.35, 0.64, 0.35), rotation=(-8, 0, 0), texture=bronze_tex)

        # 2. Шаблюки (2 козацькі вигнуті шаблі)
        for sx in (-1.25, -0.95):
            Entity(parent=self, model="cube", scale=(0.06, 1.05, 0.09), position=(sx, 0.85, -0.08), rotation=(10, 0, 6), texture=steel_tex)
            Entity(parent=self, model="cube", scale=(0.22, 0.05, 0.06), position=(sx, 1.32, -0.05), texture=bronze_tex)

        # 3. Мушкети та пістолі
        for mx in (-0.55, -0.25):
            Entity(parent=self, model="cube", scale=(0.08, 1.35, 0.10), position=(mx, 0.78, -0.08), rotation=(8, 0, 0), texture=wood_tex)
            Entity(parent=self, model="cube", scale=(0.04, 1.45, 0.04), position=(mx, 0.88, -0.04), rotation=(8, 0, 0), texture=iron_tex)
        for px in (0.05, 0.28):
            Entity(parent=self, model="cube", scale=(0.07, 0.42, 0.12), position=(px, 1.25, -0.04), rotation=(25, 0, 0), texture=wood_tex)
            Entity(parent=self, model="cube", scale=(0.04, 0.38, 0.04), position=(px, 1.32, 0.02), rotation=(25, 0, 0), texture=iron_tex)

        # 4. Коса, вила та козацька довбня
        # Коса
        Entity(parent=self, model="cube", scale=(0.06, 1.75, 0.06), position=(0.65, 0.90, -0.08), rotation=(6, 0, 0), texture=wood_tex)
        Entity(parent=self, model="cube", scale=(0.58, 0.06, 0.10), position=(0.38, 1.68, -0.04), rotation=(0, 12, -10), texture=steel_tex)
        # Вила (держак + 3 зубці)
        Entity(parent=self, model="cube", scale=(0.06, 1.55, 0.06), position=(1.02, 0.80, -0.08), rotation=(6, 0, 0), texture=wood_tex)
        for tx in (0.94, 1.02, 1.10):
            Entity(parent=self, model="cube", scale=(0.03, 0.36, 0.03), position=(tx, 1.66, -0.05), texture=iron_tex)
        # Довбня (важка дерев'яна бойова колотушка)
        Entity(parent=self, model="cube", scale=(0.07, 1.25, 0.07), position=(1.36, 0.68, -0.08), rotation=(8, 0, 0), texture=wood_tex)
        Entity(parent=self, model="cube", scale=(0.24, 0.36, 0.24), position=(1.36, 1.35, -0.04), rotation=(8, 0, 0), texture=wood_tex)

    def get_prompt(self) -> str:
        return "Арсенал Сотника: козацькі гармати, пістолі, мушкети, шаблюки, коса, вила та довбня"

    def interact(self, player) -> None:
        pass
