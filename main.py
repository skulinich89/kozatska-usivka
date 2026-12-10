from src.entities.church_complex import ChurchComplexEntity
import random
from panda3d.core import loadPrcFileData
from ursina import Ursina, Entity, Vec3, color, held_keys, raycast, camera, time, Sky, window, mouse, distance
from ursina.prefabs.first_person_controller import FirstPersonController

# Best-practice налаштування Panda3D/GPU для плавного FPS без статерів під час швидкого бігу:
loadPrcFileData("", "sync-video #f")
loadPrcFileData("", "textures-power-2 none")
loadPrcFileData("", "hardware-animated-vertices #t")
loadPrcFileData("", "framebuffer-multisample #f")
loadPrcFileData("", "multisamples 0")

from src.core.event_bus import EventBus
from src.core.time_season import TimeSeasonManager
from src.core.interfaces import IInteractable, Season
from src.core.player_state import PlayerState, ITEM_CATALOG
from src.graphics.texture_factory import TextureFactory
from src.graphics.mesh_builders import create_pyramid_roof_mesh, NpcAppearanceConfig, OstrivFarmBuilder
from src.systems.fishing_system import FishingSystem
from src.systems.sound_effects import SoundEffectsManager
from src.systems.quest_system import QuestManager
from src.entities.environment import (
    FloraEntity,
    CropFieldEntity,
    RiverbankGrassPatchEntity,
    ForestForageEntity,
    HayDryerEntity,
    HayBarnEntity,
    CowManureEntity,
    CoopDirtEntity,
    ChickenEggEntity,
    CoopFeederEntity,
    GranaryBankEntity,
    MarketStallEntity,
    MilkBarrelEntity,
    CheesePressEntity,
    PlayerHouseDoorEntity,
    HouseBedEntity,
    HouseChestEntity,
    HouseStoveEntity,
    CompostPitEntity,
    ChurchBellTowerEntity,
    ShadoofWellEntity,
    CossackWeaponRackEntity,
)
from src.entities.npc import NpcEntity, CowEntity, WolfEntity, BanditEntity, ChickenEntity, ChickEntity, HareEntity, FoxEntity
from src.ui.hud import GameHUD


class RiverZone(Entity, IInteractable):
    def __init__(self, fishing_system: FishingSystem, time_manager: TimeSeasonManager, player_state: PlayerState, **kwargs):
        super().__init__(**kwargs)
        self.fishing_system = fishing_system
        self.time_manager = time_manager
        self.player_state = player_state

    def get_prompt(self) -> str:
        if not self.player_state.is_holding_fishing_rod:
            return "Візьміть у руку Вудку (коліщатко миші), щоб ловити рибу"
        return "[E] або [F] Закинути вудку з причалу (міні-гра риболовлі)"

    def interact(self, player) -> None:
        if not self.player_state.is_holding_fishing_rod:
            self.player_state.event_bus.publish("NOTIFY", "Для ловіння риби візьміть у руку Вудку коліщатком миші!")
            return
        if not self.fishing_system.active_session:
            self.fishing_system.start_minigame(self.time_manager.current_season, self.player_state.fishing_skill)


class CossackSlobodaApp:
    def __init__(self):
        self.app = Ursina(
            title="Козацька Усівка",
            vsync=False,
        )
        window.exit_button.visible = False
        # Оптимізація дальності відсікання камери (Frustum Far Clip) для стабільного FPS при бігу
        camera.clip_plane_far = 260

        self.event_bus = EventBus()
        self.player_state = PlayerState(self.event_bus)
        self.time_manager = TimeSeasonManager(self.event_bus)
        self.fishing_system = FishingSystem(self.event_bus)
        self.quest_manager = QuestManager(self.event_bus)
        self.hud = GameHUD(self.event_bus, self.player_state)

        self.bank_storage: dict[str, int] = {}
        self.npcs: list[NpcEntity] = []
        self.fair_npcs: list[NpcEntity] = []
        self.market_stalls: list[MarketStallEntity] = []
        self.cows: list[CowEntity] = []
        self.chickens: list[ChickenEntity] = []
        self.chicks: list[ChickEntity] = []
        self.coop_eggs: list[ChickenEggEntity] = []
        self.coop_dirt: list[CoopDirtEntity] = []
        self.manure_piles: list[CowManureEntity] = []
        self.hay_dryers: list[HayDryerEntity] = []
        self.hay_barn: HayBarnEntity | None = None
        self.granary_bank: GranaryBankEntity | None = None
        self.milk_barrel: MilkBarrelEntity | None = None
        self.cheese_press: CheesePressEntity | None = None
        self.compost_pit: CompostPitEntity | None = None
        self.bell_tower: ChurchBellTowerEntity | None = None
        self.shadoof_well: ShadoofWellEntity | None = None
        self.wolves: list[WolfEntity] = []
        self.bandits: list[BanditEntity] = []
        self.hares: list[HareEntity] = []
        self.foxes: list[FoxEntity] = []
        self.forest_forage: list[ForestForageEntity] = []
        self.flora: list[FloraEntity] = []
        self.crop_fields: list[CropFieldEntity] = []
        self.river_grass: list[RiverbankGrassPatchEntity] = []
        self.snow_drifts: list[Entity] = []
        self.paths: list[Entity] = []
        self._interact_cooldown = 0.0

        self.event_bus.subscribe("FISH_CAUGHT", self._on_fish_caught)
        self.event_bus.subscribe("QUEST_TURNED_IN", self._on_quest_turned_in)
        self.event_bus.subscribe("SEASON_CHANGED", self._on_season_changed)
        self.event_bus.subscribe("NPC_TALKED", self._on_npc_talked)
        self.event_bus.subscribe("BONUS_TALERS", self._on_bonus_talers)
        self.event_bus.subscribe("RESOURCE_GAINED", self._on_resource_gained)
        self.event_bus.subscribe("PLAYER_STRIKE", self._on_player_strike)
        self.event_bus.subscribe("PLAYER_ATTACKED", self._on_player_attacked)
        self.event_bus.subscribe("EGG_HATCHED", self._on_egg_hatched)
        self.event_bus.subscribe("CHICK_GREW_UP", self._on_chick_grew_up)
        self.event_bus.subscribe("SKILL_XP", self._on_skill_xp)
        self.event_bus.subscribe("OPEN_COOK_MENU", lambda _: self.hud.open_cook_menu())
        self.event_bus.subscribe("OPEN_CHEST_MENU", self.hud.open_chest_menu)

        self._setup_world()
        self.hud.update_active_slot_hud()
        SoundEffectsManager.sync_background_music()

    def _build_house(self, pos: Vec3, is_manor: bool = False, painted: bool = False, is_forester_cabin: bool = False):
        if is_forester_cabin:
            wall_tex = TextureFactory.create_log_wall_texture()
            roof_tex = TextureFactory.create_plank_texture((104, 68, 38))
        elif painted:
            wall_tex = TextureFactory.create_painted_house_texture()
            roof_tex = TextureFactory.create_shingle_roof_texture() if is_manor else TextureFactory.create_thatch_roof_texture()
        else:
            wall_tex = TextureFactory.create_lime_whitewash_texture()
            roof_tex = TextureFactory.create_shingle_roof_texture() if is_manor else TextureFactory.create_thatch_roof_texture()

        plinth_tex = TextureFactory.create_solid_texture((95, 88, 82, 255), noise=10)
        door_tex = TextureFactory.create_solid_texture((88, 52, 28, 255), noise=8)
        win_tex = TextureFactory.create_solid_texture((75, 115, 145, 255), noise=4)

        w, h, d = (8.4, 3.8, 6.6) if is_manor else (6.6, 3.1, 6.2)

        Entity(model="cube", scale=(w + 0.25, 0.35, d + 0.25), position=(pos.x, 0.175, pos.z), texture=plinth_tex, collider="box")
        Entity(model="cube", scale=(w, h, d), position=(pos.x, h / 2 + 0.3, pos.z), texture=wall_tex, collider="box")
        Entity(model="cube", scale=(0.85, 1.65, 0.12), position=(pos.x, 1.12, pos.z + d / 2 + 0.02), texture=door_tex)

        frame_tex = TextureFactory.create_solid_texture((72, 46, 24, 255), noise=6)
        for wx in (-w * 0.28, w * 0.28):
            Entity(model="cube", scale=(0.74, 0.74, 0.14), position=(pos.x + wx, 1.65, pos.z + d / 2 + 0.01), texture=frame_tex)
            Entity(model="quad", scale=(0.56, 0.56), position=(pos.x + wx, 1.65, pos.z + d / 2 + 0.09), color=color.rgba(175, 225, 248, 75), double_sided=True)

        roof_h = 1.9 if is_manor else 1.55
        Entity(
            model=create_pyramid_roof_mesh(),
            scale=(w + 0.7, roof_h, d + 0.7),
            position=(pos.x, h + 0.28, pos.z),
            texture=roof_tex,
            double_sided=True,
        )

    def _build_player_house_with_interior(self, pos: Vec3):
        """Хата гравця, в яку можна зайти на [E] і знайти всередині ліжко, скриню та піч."""
        wall_tex = TextureFactory.create_painted_house_texture()
        floor_tex = TextureFactory.create_plank_texture((122, 82, 44))
        roof_tex = TextureFactory.create_thatch_roof_texture()
        w, h, d = 7.6, 3.2, 7.6
        roof_h = 1.8

        Entity(model="cube", scale=(w, 0.18, d), position=(pos.x, 0.09, pos.z), texture=floor_tex, collider="box")
        Entity(model="cube", scale=(w, h, 0.28), position=(pos.x, h / 2, pos.z - d / 2), texture=wall_tex, collider="box")
        Entity(model="cube", scale=(0.28, h, d), position=(pos.x - w / 2, h / 2, pos.z), texture=wall_tex, collider="box")
        Entity(model="cube", scale=(0.28, h, d), position=(pos.x + w / 2, h / 2, pos.z), texture=wall_tex, collider="box")
        # Щільна передня стіна без великої щілини біля дверей + прозорі вікна на вулицю
        door_w = 1.24
        side_w = (w - door_w) / 2.0
        Entity(model="cube", scale=(side_w, h, 0.28), position=(pos.x - (door_w / 2.0 + side_w / 2.0), h / 2, pos.z + d / 2), texture=wall_tex, collider="box")
        Entity(model="cube", scale=(side_w, h, 0.28), position=(pos.x + (door_w / 2.0 + side_w / 2.0), h / 2, pos.z + d / 2), texture=wall_tex, collider="box")
        Entity(model="cube", scale=(door_w, h - 2.05, 0.28), position=(pos.x, 2.05 + (h - 2.05) / 2.0, pos.z + d / 2), texture=wall_tex, collider="box")
        for wx in (-w * 0.28, w * 0.28):
            Entity(model="quad", scale=(0.76, 0.72), position=(pos.x + wx, 1.55, pos.z + d / 2 + 0.16), color=color.rgba(180, 228, 248, 70), double_sided=True)

        Entity(
            model=create_pyramid_roof_mesh(),
            scale=(w + 0.8, roof_h, d + 0.8),
            position=(pos.x, h + 0.05, pos.z),
            texture=roof_tex,
            double_sided=True,
        )

        door_pos = Vec3(pos.x, 1.1, pos.z + d / 2)
        inside_pos = Vec3(pos.x, 2.0, pos.z + d / 2 - 1.6)
        outside_pos = Vec3(pos.x, 2.0, pos.z + d / 2 + 1.8)
        PlayerHouseDoorEntity(door_pos, inside_pos, outside_pos, self.event_bus)

        HouseBedEntity(Vec3(pos.x - 2.5, 0.18, pos.z - 1.5), self.event_bus, self.player_state)
        HouseChestEntity(Vec3(pos.x - 2.3, 0.55, pos.z + 1.6), self.event_bus, self.player_state)
        HouseStoveEntity(Vec3(pos.x + 2.3, 0.18, pos.z - 1.5), self.event_bus, rotation_y=90.0)

        snow_tex = TextureFactory.create_solid_texture((234, 241, 250, 255), noise=6)
        roof_snow = Entity(
            model=create_pyramid_roof_mesh(),
            scale=(w + 0.84, roof_h * 0.50, d + 0.84),
            position=(pos.x, h + 0.05 + roof_h * 0.52, pos.z),
            texture=snow_tex,
            double_sided=True,
            enabled=False,
        )
        self.snow_drifts.append(roof_snow)

        base_snow = Entity(
            model="cube",
            scale=(w + 0.85, 0.26, d + 0.85),
            position=(pos.x, 0.13, pos.z),
            texture=snow_tex,
            enabled=False,
        )
        self.snow_drifts.append(base_snow)

    def _build_church(self, pos: Vec3):
        plinth_tex = TextureFactory.create_solid_texture((88, 84, 80, 255), noise=10)
        wall_tex = TextureFactory.create_solid_texture((232, 218, 190, 255), noise=8)
        wood_tex = TextureFactory.create_solid_texture((112, 74, 42, 255), noise=10)
        door_tex = TextureFactory.create_solid_texture((96, 54, 28, 255), noise=8)
        roof_tex = TextureFactory.create_solid_texture((46, 98, 68, 255), noise=8)
        gold_tex = TextureFactory.create_solid_texture((232, 182, 38, 255), noise=5)
        snow_tex = TextureFactory.create_solid_texture((235, 242, 250, 255), noise=6)

        Entity(model="cube", scale=(6.2, 0.55, 7.8), position=(pos.x, 0.275, pos.z), texture=plinth_tex, collider="box")
        Entity(model="cube", scale=(5.6, 4.4, 7.2), position=(pos.x, 2.75, pos.z), texture=wall_tex, collider="box")

        for px in (-2.75, 2.75):
            for pz in (-3.55, 3.55):
                Entity(model="cube", scale=(0.28, 4.45, 0.28), position=(pos.x + px, 2.75, pos.z + pz), texture=wood_tex)

        Entity(model="cube", scale=(1.2, 2.2, 0.18), position=(pos.x, 1.65, pos.z + 3.62), texture=door_tex)
        Entity(
            model=create_pyramid_roof_mesh(),
            scale=(6.4, 1.8, 8.0),
            position=(pos.x, 4.95, pos.z),
            texture=roof_tex,
            double_sided=True,
        )
        Entity(model="cube", scale=(2.2, 1.2, 2.2), position=(pos.x, 6.4, pos.z), texture=wall_tex)
        Entity(model="sphere", scale=(2.5, 2.6, 2.5), position=(pos.x, 7.7, pos.z), texture=gold_tex)
        Entity(model="cube", scale=(0.16, 1.3, 0.16), position=(pos.x, 9.3, pos.z), texture=gold_tex)
        Entity(model="cube", scale=(0.75, 0.16, 0.16), position=(pos.x, 9.5, pos.z), texture=gold_tex)

        roof_snow = Entity(
            model=create_pyramid_roof_mesh(),
            scale=(6.45, 0.90, 8.05),
            position=(pos.x, 5.86, pos.z),
            texture=snow_tex,
            double_sided=True,
            enabled=False,
        )
        self.snow_drifts.append(roof_snow)

        drift_specs = [
            ((6.8, 0.38, 0.9), (pos.x, 0.19, pos.z + 4.0)),
            ((6.8, 0.38, 0.9), (pos.x, 0.19, pos.z - 4.0)),
            ((0.9, 0.38, 8.2), (pos.x + 3.2, 0.19, pos.z)),
            ((0.9, 0.38, 8.2), (pos.x - 3.2, 0.19, pos.z)),
        ]
        for sc, p in drift_specs:
            d_ent = Entity(model="cube", scale=sc, position=p, texture=snow_tex, enabled=False)
            self.snow_drifts.append(d_ent)

    def _setup_world(self):
        Sky()

        self.ground = Entity(
            model="plane",
            scale=(1100, 1, 1100),
            texture=TextureFactory.create_ground_texture("SUMMER"),
            texture_scale=(90, 90),
            collider="box",
        )

        path_tex = TextureFactory.create_dirt_path_texture()
        main_path = Entity(model="plane", scale=(3.8, 1, 56), position=(0, 0.02, 4), texture=path_tex, texture_scale=(1, 15))
        church_path = Entity(model="plane", scale=(14, 1, 2.6), position=(6, 0.02, -2), texture=path_tex, texture_scale=(4, 1))
        manor_path = Entity(model="plane", scale=(18, 1, 2.6), position=(8, 0.02, -13), texture=path_tex, texture_scale=(5, 1))
        farm_path = Entity(model="plane", scale=(36, 1, 2.6), position=(-18, 0.02, 2), texture=path_tex, texture_scale=(9, 1))
        forest_path = Entity(model="plane", scale=(210, 1, 2.8), position=(105, 0.02, 10), texture=path_tex, texture_scale=(52, 1))
        self.paths.extend([main_path, church_path, manor_path, farm_path, forest_path])

        # Річка та причал
        self.river_summer_tex = TextureFactory.create_solid_texture((42, 118, 168, 255), noise=6)
        self.river_winter_tex = TextureFactory.create_solid_texture((165, 205, 230, 255), noise=6)
        self.river = RiverZone(
            fishing_system=self.fishing_system,
            time_manager=self.time_manager,
            player_state=self.player_state,
            model="plane",
            scale=(1100, 1, 18),
            position=(0, 0.05, 46),
            texture=self.river_summer_tex,
            collider="box",
        )
        OstrivFarmBuilder.build_fishing_pier(Vec3(0, 0, 37.2))

        # Розширене село: кожна хата має власний огороджений плетеним тином дворик
        # 1. Хата гравця з двориком
        self._build_player_house_with_interior(Vec3(-18, 0, -28))
        OstrivFarmBuilder.build_wattle_yard(Vec3(-18, 0, -26.5), width=13.5, depth=13.5, gate_width=2.8)

        # 2. Хата Пастуха Грицька з двориком
        self._build_house(Vec3(-36, 0, -22), is_manor=False, painted=True)
        OstrivFarmBuilder.build_wattle_yard(Vec3(-36, 0, -20.5), width=12.5, depth=12.5)

        # 3. Хата Баби Вівді з двориком
        self._build_house(Vec3(-26, 0, 24), is_manor=False, painted=True)
        OstrivFarmBuilder.build_wattle_yard(Vec3(-26, 0, 25.5), width=12.5, depth=12.5)

        # 4. Маєток Пана Яреми з великим двориком
        self._build_house(Vec3(36, 0, -34), is_manor=True, painted=False)
        OstrivFarmBuilder.build_wattle_yard(Vec3(36, 0, -32.0), width=15.5, depth=14.5)

        # 5. Хата Фермерки Ярини з двориком (зміщено подалі від корівника та загону)
        self._build_house(Vec3(-14, 0, -45), is_manor=False, painted=True)
        OstrivFarmBuilder.build_wattle_yard(Vec3(-14, 0, -43.5), width=12.5, depth=12.5)

        # 6. Хата Коваля Тараса з двориком
        self._build_house(Vec3(26, 0, 20), is_manor=False, painted=False)
        OstrivFarmBuilder.build_wattle_yard(Vec3(26, 0, 21.5), width=12.5, depth=12.5)

        # 7. Хатина лісника поруч із лісником осторонь дороги з власним двориком
        self._build_house(Vec3(136, 0, -26), is_manor=False, is_forester_cabin=True)
        OstrivFarmBuilder.build_wattle_yard(Vec3(136, 0, -24.5), width=12.5, depth=12.5)

        # 8. Церква з власним огородженим двором, дзвіницею поруч та криницею-журавлем у дворі
        # Стару коробку церкви на (30, 0, -11) прибрано, щоб не перекривала інтер'єр ChurchComplexEntity
        OstrivFarmBuilder.build_wattle_yard(Vec3(30.5, 0, -8.5), width=25.0, depth=21.5, gate_width=3.2)
        self.bell_tower = ChurchBellTowerEntity(Vec3(39.5, 0, -11.5), self.event_bus)
        self.church_complex = ChurchComplexEntity(Vec3(30, 0, -11), self.event_bus, self.player_state, self.time_manager)
        self.shadoof_well = ShadoofWellEntity(Vec3(20.4, 0, -1.2), self.event_bus, self.player_state)

        # 9. Хата Сотника Богуна на краю села позаду церкви (не біля поля і корівника) з тином та зброярнею біля стіни
        self._build_house(Vec3(56, 0, -28), is_manor=False, painted=True)
        OstrivFarmBuilder.build_wattle_yard(Vec3(56, 0, -26.5), width=13.5, depth=13.5)
        CossackWeaponRackEntity(Vec3(56, 0, -24.2))

        # 10. Гнійник на краю села (для курячого посліду, коров'ячого гною та зіпсованої їжі -> перегній)
        self.compost_pit = CompostPitEntity(Vec3(-38, 0, -34), self.event_bus, self.player_state)

        self.granary_bank = GranaryBankEntity(Vec3(11.5, 0, -9), self.event_bus, self.player_state.inventory, self.bank_storage)

        OstrivFarmBuilder.build_cowshed_and_paddock(Vec3(-25, 0, -3))
        self.milk_barrel = MilkBarrelEntity(Vec3(-18.5, 0, 0.2), self.event_bus, self.player_state)
        self.cheese_press = CheesePressEntity(Vec3(-18.5, 0, -1.8), self.event_bus, self.player_state)
        self.hay_barn = HayBarnEntity(Vec3(-16, 0, 5), self.event_bus, self.player_state.inventory)

        # Скирди сіна винесено за межі будівель села ближче до берега річки (Z = 32..33, але на суші перед водою Z=46)
        for dp in [Vec3(-14, 0, 30.5), Vec3(-7, 0, 30.5), Vec3(7, 0, 30.5), Vec3(14, 0, 30.5)]:
            self.hay_dryers.append(HayDryerEntity(dp, self.event_bus, self.player_state))

        # Збільшена кількість ділянок трави вздовж берега річки аж до лісу (X = -36 .. 124)
        for idx, gx in enumerate(range(-36, 128, 10)):
            gp = RiverbankGrassPatchEntity(Vec3(gx, 0, 34.8), seed_val=700 + idx, event_bus=self.event_bus, player_state=self.player_state)
            self.river_grass.append(gp)
            self.time_manager.register_observer(gp)

        # Поля (люцерна, пшениця, овес, ячмінь, коноплі, сонях, мак) за межами загонів на захід (X = -42 .. -72)
        field_specs = [
            ("alfalfa", Vec3(-42, 0, 14)),
            ("wheat", Vec3(-42, 0, -6)),
            ("oats", Vec3(-42, 0, 4)),
            ("barley", Vec3(-57, 0, -6)),
            ("hemp", Vec3(-57, 0, 4)),
            ("sunflower", Vec3(-72, 0, -6)),
            ("poppy", Vec3(-72, 0, 4)),
        ]
        for crop_type, f_pos in field_specs:
            cf = CropFieldEntity(crop_type, f_pos, self.event_bus, self.player_state)
            self.crop_fields.append(cf)
            self.time_manager.register_observer(cf)

        # Курник із великим загоном (у 3 рази більшим)
        _, millet_fill = OstrivFarmBuilder.build_chicken_coop_and_run(Vec3(-8, 0, 8.5))
        CoopFeederEntity(Vec3(-8, 0.25, 12.3), millet_fill, self.event_bus)
        for cp in [Vec3(-10.0, 0, 13.0)]:
            self.coop_dirt.append(CoopDirtEntity(cp, self.event_bus, self.player_state))
        for ep in [Vec3(-11.2, 0, 11.5)]:
            self.coop_eggs.append(ChickenEggEntity(ep, self.event_bus))
        chicken_colors = [(218, 138, 62, 255), (242, 236, 224, 255), (158, 86, 44, 255), (54, 48, 44, 255)]
        for idx, ch_pos in enumerate([Vec3(-10.5, 0, 14.0), Vec3(-5.5, 0, 14.3), Vec3(-10.2, 0, 18.0), Vec3(-5.8, 0, 18.3)]):
            self.chickens.append(ChickenEntity(ch_pos, chicken_colors[idx], self.event_bus, self.coop_eggs, self.coop_dirt))

        shepherd_cfg = NpcAppearanceConfig(
            face_archetype="fair_youth",
            skin_rgba=(202, 154, 114, 255),
            torso_texture=TextureFactory.create_shepherd_vest_texture(),
            sleeve_rgba=(146, 142, 132, 255),
            pants_rgba=(128, 124, 114, 255),
            boot_rgba=(58, 38, 24, 255),
            hat_style="straw_bryl",
            hat_rgba=(218, 178, 62, 255),
        )
        sotnyk_cfg = NpcAppearanceConfig(
            face_archetype="tall_smile",
            skin_rgba=(186, 136, 96, 255),
            torso_texture=TextureFactory.create_cossack_zhupan_texture(),
            sleeve_rgba=(168, 26, 28, 255),
            pants_rgba=(32, 48, 92, 255),
            boot_rgba=(42, 26, 18, 255),
            hat_style="cossack_cap",
            hat_rgba=(42, 34, 30, 255),
            has_belt_saber=True,
            has_back_musket=True,
        )
        priest_cfg = NpcAppearanceConfig(
            face_archetype="priest",
            skin_rgba=(242, 206, 176, 255),
            torso_texture=TextureFactory.create_priest_cassock_texture(),
            sleeve_rgba=(24, 24, 28, 255),
            pants_rgba=(24, 24, 28, 255),
            boot_rgba=(32, 24, 20, 255),
            hat_style="priest_skufia",
            hat_rgba=(24, 24, 28, 255),
            is_long_robe=True,
        )
        # Лісник Омелько у стилі Геґріда (пишна шевелюра, величезна кошлата борода, масивний довгий кожух)
        forester_cfg = NpcAppearanceConfig(
            face_archetype="hagrid_forester",
            skin_rgba=(212, 166, 128, 255),
            torso_texture=TextureFactory.create_hagrid_coat_texture(),
            sleeve_rgba=(74, 48, 30, 255),
            pants_rgba=(48, 36, 26, 255),
            boot_rgba=(36, 24, 16, 255),
            hat_style="hagrid_mane",
            hat_rgba=(38, 25, 18, 255),
            is_long_robe=True,
            body_scale=1.22,
        )
        blacksmith_cfg = NpcAppearanceConfig(
            face_archetype="dark_beard",
            skin_rgba=(196, 148, 108, 255),
            torso_texture=TextureFactory.create_blacksmith_apron_texture(),
            sleeve_rgba=(218, 212, 198, 255),
            pants_rgba=(48, 44, 42, 255),
            boot_rgba=(38, 24, 16, 255),
            hat_style="forester_cap",
            hat_rgba=(44, 36, 32, 255),
        )
        lord_cfg = NpcAppearanceConfig(
            face_archetype="lord",
            skin_rgba=(244, 208, 180, 255),
            torso_texture=TextureFactory.create_lord_kaftan_texture(),
            sleeve_rgba=(34, 52, 98, 255),
            pants_rgba=(46, 42, 54, 255),
            boot_rgba=(68, 28, 24, 255),
            hat_style="lord_hat",
            hat_rgba=(98, 64, 36, 255),
        )
        vivdia_cfg = NpcAppearanceConfig(
            face_archetype="woman_elder",
            skin_rgba=(214, 168, 132, 255),
            torso_texture=TextureFactory.create_woman_vyshyvanka_texture((68, 74, 92)),
            sleeve_rgba=(236, 230, 218, 255),
            pants_rgba=(54, 58, 74, 255),
            boot_rgba=(52, 34, 22, 255),
            hat_style="kerchief",
            hat_rgba=(232, 226, 214, 255),
            is_long_robe=True,
        )
        yaryna_cfg = NpcAppearanceConfig(
            face_archetype="woman_young",
            skin_rgba=(228, 184, 148, 255),
            torso_texture=TextureFactory.create_woman_vyshyvanka_texture((168, 32, 38)),
            sleeve_rgba=(238, 232, 220, 255),
            pants_rgba=(158, 30, 36, 255),
            boot_rgba=(138, 32, 28, 255),
            hat_style="kerchief",
            hat_rgba=(214, 54, 54, 255),
            is_long_robe=True,
        )

        # Ярмарок: Ятка Фермерки та Ятка Коваля (асортимент оновлюється кожні 20 ігрових хв, всього 20..100 од.)
        yaryna_stall = MarketStallEntity(
            stall_id="yaryna_food",
            title="Ятка Фермерки Ярини",
            position=Vec3(-4.5, 0, 5.5),
            stripe_rgb=(178, 36, 36),
            full_goods_pool=[
                "apple", "pear", "plum", "cherry", "raspberry", "currant", "redcurrant",
                "cheese", "milk", "beef", "chicken_meat", "egg", "omelet", "bread", "honey", "kulesh", "borscht",
            ],
            time_manager=self.time_manager,
            event_bus=self.event_bus,
            is_smithy=False,
        )
        smithy_stall = MarketStallEntity(
            stall_id="smithy_gear",
            title="Ятка Коваля Тараса",
            position=Vec3(4.5, 0, 5.5),
            stripe_rgb=(54, 62, 74),
            full_goods_pool=[
                "knife", "sword", "fishing_rod", "pistol", "shovel", "axe", "bullets", "gunpowder", "bucket",
                "leather_vest", "chainmail", "cossack_boots", "hunter_quiver",
            ],
            time_manager=self.time_manager,
            event_bus=self.event_bus,
            is_smithy=True,
        )
        self.market_stalls.extend([yaryna_stall, smithy_stall])

        yaryna_npc = NpcEntity("Фермерка Ярина", "Торговка продуктами", Vec3(-4.5, 0, 4.2), yaryna_cfg, self.event_bus)
        smith_npc = NpcEntity("Коваль Тарас", "Зброяр та ремісник", Vec3(4.5, 0, 4.2), blacksmith_cfg, self.event_bus)
        self.fair_npcs.extend([yaryna_npc, smith_npc])
        self.npcs.extend([yaryna_npc, smith_npc])

        npc_specs = [
            ("Баба Вівдя", "Птахівниця", Vec3(-4.5, 0, 8.2), vivdia_cfg),
            ("Пастух Грицько", "Пастух", Vec3(-17.5, 0, 2), shepherd_cfg),
            ("Лісник Омелько", "Лісник", Vec3(136, 0, -21.5), forester_cfg),
            ("Сотник Богун", "Сотник", Vec3(54.5, 0, -22.8), sotnyk_cfg),
            ("Панотець Онуфрій", "Священник", Vec3(34.2, 0, -4.2), priest_cfg),
            ("Пан Ярема", "Землевласник", Vec3(13, 0, -14), lord_cfg),
        ]
        for name, role, pos, cfg in npc_specs:
            npc_ent = NpcEntity(name, role, pos, cfg, self.event_bus)
            if name in ("Лісник Омелько", "Панотець Онуфрій", "Сотник Богун"):
                # Обличчя NPC у локальному -Z: rotation_y = 180 розвертає спиною (-Z) до дверей будівлі, а обличчям (+Z) назовні!
                npc_ent.entity.rotation_y = 180
            self.npcs.append(npc_ent)

        self.player = FirstPersonController(position=(0, 2, -16), speed=7)

        for cp in [Vec3(-25, 0, 3), Vec3(-21, 0, 5), Vec3(-24, 0, 8), Vec3(-20, 0, 9)]:
            self.cows.append(CowEntity(cp, self.event_bus, self.manure_piles, self.player_state))
            self.manure_piles.append(CowManureEntity(Vec3(cp.x + 0.8, 0, cp.z - 0.9), self.event_bus, self.player_state))

        flora_specs = [
            # Фруктові дерева в селі та великий фруктовий сад за 6-10 хат біля полів
            ("apple", "Яблуня", "apple", True, Vec3(6, 0, -12), 1.05, False),
            ("pear", "Груша", "pear", True, Vec3(10, 0, -11), 1.05, False),
            ("plum", "Слива", "plum", True, Vec3(-4, 0, -16), 1.0, False),
            ("cherry", "Вишня", "cherry", True, Vec3(-15, 0, -16), 1.0, False),
            ("apple", "Яблуня садова", "apple", True, Vec3(-34, 0, -16), 1.15, False),
            ("pear", "Груша садова", "pear", True, Vec3(-44, 0, -16), 1.15, False),
            ("plum", "Слива садова", "plum", True, Vec3(-54, 0, -16), 1.15, False),
            ("cherry", "Вишня садова", "cherry", True, Vec3(-34, 0, 21), 1.15, False),
            ("apple", "Яблуня медова", "apple", True, Vec3(-46, 0, 21), 1.20, False),
            ("pear", "Груша духмяна", "pear", True, Vec3(-58, 0, 21), 1.15, False),
            # Кущі розкидані вздовж доріг, біля дерев і полів (не густо, без кущів у загоні курей)
            ("raspberry", "Кущ малини", "raspberry", False, Vec3(2.8, 0, -4.5), 1.0, False),
            ("currant", "Чорна смородина", "currant", False, Vec3(-2.6, 0, 2.5), 1.0, False),
            ("redcurrant", "Червона порічка", "redcurrant", False, Vec3(3.2, 0, 8.2), 1.0, False),
            ("raspberry", "Кущ малини", "raspberry", False, Vec3(-31.0, 0, 1.5), 1.0, False),
            ("currant", "Чорна смородина", "currant", False, Vec3(-46.0, 0, -13.5), 1.0, False),
            # Дерева на узліссі під дрова
            ("oak", "Дуб узлісний (дрова)", "wood", True, Vec3(26, 0, 14), 1.25, True),
            ("acacia", "Акація біла (дрова)", "wood", True, Vec3(32, 0, 7), 1.15, True),
            # Область лісу продовжена в сторону від річки (Z = +46 — річка, ліс тягнеться аж до Z = -280 та X = 115..260)
            ("oak", "Дуб столітній (дрова)", "wood", True, Vec3(122, 0, -25), 1.35, True),
            ("pine", "Сосна висока (дрова)", "wood", True, Vec3(135, 0, -55), 1.40, True),
            ("spruce", "Ялина густа (дрова)", "wood", True, Vec3(148, 0, -85), 1.35, True),
            ("acacia", "Акація лісова (дрова)", "wood", True, Vec3(140, 0, -115), 1.25, True),
            ("pine", "Сосна вікова (дрова)", "wood", True, Vec3(165, 0, -145), 1.45, True),
            ("spruce", "Ялина карпатська (дрова)", "wood", True, Vec3(178, 0, -175), 1.40, True),
            ("oak", "Дуб пралісовий (дрова)", "wood", True, Vec3(185, 0, -205), 1.40, True),
            ("acacia", "Акація степова (дрова)", "wood", True, Vec3(198, 0, -235), 1.30, True),
            ("pine", "Сосна корабельна (дрова)", "wood", True, Vec3(212, 0, -265), 1.45, True),
            ("spruce", "Ялина темна (дрова)", "wood", True, Vec3(155, 0, -40), 1.45, True),
            ("oak", "Дуб лісовий (дрова)", "wood", True, Vec3(180, 0, -95), 1.40, True),
            ("pine", "Сосна борна (дрова)", "wood", True, Vec3(205, 0, -155), 1.45, True),
            ("spruce", "Ялина гірська (дрова)", "wood", True, Vec3(225, 0, -210), 1.40, True),
            ("acacia", "Акація дібровна (дрова)", "wood", True, Vec3(240, 0, -125), 1.30, True),
        ]
        # Невеликі пагорби у лісі
        hill_tex = TextureFactory.create_ground_texture("SUMMER")
        hills_root = Entity(name="forest_hills_root")
        for hx, hz, sx, sy, sz in [
            (158.0, -78.0, 26.0, 4.2, 24.0),
            (215.0, -148.0, 34.0, 5.5, 30.0),
            (182.0, -225.0, 28.0, 3.8, 26.0),
        ]:
            Entity(parent=hills_root, model="sphere", scale=(sx, sy, sz), position=(hx, -sy * 0.25, hz), texture=hill_tex)
        if hasattr(hills_root, "combine"):
            try:
                hills_root.combine()
            except Exception:
                pass

        # Збільшуємо кількість дерев у лісі в 3 рази та виключаємо потрапляння у воду (річка на Z=46, тримаємось поза [34..58])
        rng_forest = random.Random(2026)
        forest_species = [("oak", "Дуб лісовий"), ("pine", "Сосна лісова"), ("spruce", "Ялина лісова"), ("acacia", "Акація лісова")]
        for idx in range(192):
            sp, lbl = forest_species[idx % len(forest_species)]
            fx = rng_forest.uniform(118.0, 305.0)
            fz = rng_forest.uniform(-315.0, 28.0)
            # Не ставити у воду або впритул до річки (Z >= 34)
            if fz >= 33.0:
                fz = rng_forest.uniform(-315.0, 26.0)
            # Не ставити на лісовій дорозі (Z=10) або біля хатини лісника (136, -24)
            if abs(fz - 10.0) < 4.5 and fx < 220.0:
                fz -= 8.0
            if abs(fx - 136.0) < 8.0 and abs(fz - (-21.0)) < 8.0:
                fx += 11.0
            fsc = rng_forest.uniform(1.15, 1.50)
            flora_specs.append((sp, f"{lbl} (дрова)", "wood", True, Vec3(fx, 0, fz), fsc, True))

        for sp, title, item, is_tree, pos, sc, wood_only in flora_specs:
            safe_pos = Vec3(pos.x, pos.y, pos.z)
            if is_tree and 33.0 <= safe_pos.z <= 58.0:
                safe_pos.z = 27.0
            f = FloraEntity(sp, title, item, is_tree, safe_pos, self.event_bus, scale_mult=sc, wood_only=wood_only)
            f.player_state = self.player_state
            f.collider = "box"
            self.flora.append(f)
            self.time_manager.register_observer(f)

        # Дари лісу у лісовій зоні (кількість кущів ожини збільшено на 7 -> всього 9)
        forage_coords = [
            ("blackberry", Vec3(128, 0, -35)),
            ("blackberry", Vec3(175, 0, -140)),
            ("blackberry", Vec3(136, 0, -58)),
            ("blackberry", Vec3(152, 0, -88)),
            ("blackberry", Vec3(168, 0, -112)),
            ("blackberry", Vec3(188, 0, -165)),
            ("blackberry", Vec3(204, 0, -190)),
            ("blackberry", Vec3(218, 0, -220)),
            ("blackberry", Vec3(146, 0, -25)),
            ("mushrooms", Vec3(142, 0, -75)),
            ("mushrooms", Vec3(202, 0, -195)),
            ("st_johns_wort", Vec3(135, 0, -110)),
            ("st_johns_wort", Vec3(190, 0, -245)),
            ("flax", Vec3(152, 0, -50)),
            ("flax", Vec3(215, 0, -130)),
        ]
        for f_type, f_pos in forage_coords:
            fe = ForestForageEntity(f_type, f_pos, self.event_bus)
            self.forest_forage.append(fe)
            self.time_manager.register_observer(fe)

        # Зайці (+2 -> всього 5) та лисиці (+2 -> всього 4) для полювання в лісі
        for hp_pos in [Vec3(132, 0, -45), Vec3(172, 0, -125), Vec3(208, 0, -215), Vec3(154, 0, -72), Vec3(192, 0, -155)]:
            self.hares.append(HareEntity(hp_pos, self.event_bus))
        for fx_pos in [Vec3(148, 0, -90), Vec3(195, 0, -175), Vec3(166, 0, -118), Vec3(214, 0, -210)]:
            self.foxes.append(FoxEntity(fx_pos, self.event_bus))

        # Вовки (+3 -> всього 5)
        for wp in [Vec3(145, 0, -65), Vec3(196, 0, -165), Vec3(160, 0, -98), Vec3(184, 0, -138), Vec3(222, 0, -228)]:
            self.wolves.append(WolfEntity(wp, self.event_bus))

        bandit_cfg = NpcAppearanceConfig(
            face_archetype="bandit",
            skin_rgba=(195, 148, 110, 255),
            torso_texture=TextureFactory.create_bandit_outfit_texture(),
            sleeve_rgba=(54, 42, 36, 255),
            pants_rgba=(36, 36, 40, 255),
            boot_rgba=(28, 22, 18, 255),
            hat_style="forester_cap",
            hat_rgba=(26, 26, 30, 255),
        )
        for bp in [Vec3(158, 0, -105), Vec3(210, 0, -205)]:
            self.bandits.append(BanditEntity(bp, bandit_cfg, self.event_bus))

    def _on_season_changed(self, new_season: Season):
        is_winter = new_season == Season.WINTER
        if not hasattr(self, "_season_ground_tex_cache"):
            self._season_ground_tex_cache = {}
        tex_key = new_season.name
        if tex_key not in self._season_ground_tex_cache:
            self._season_ground_tex_cache[tex_key] = TextureFactory.create_ground_texture(tex_key)
        self.ground.texture = self._season_ground_tex_cache[tex_key]
        self.river.texture = self.river_winter_tex if is_winter else self.river_summer_tex

        for p in self.paths:
            if p.enabled != (not is_winter):
                p.enabled = not is_winter
        for drift in self.snow_drifts:
            if drift.enabled != is_winter:
                drift.enabled = is_winter

        self.event_bus.publish("NOTIFY", f"Настала пора року: {new_season.value}!")

    def _on_npc_talked(self, npc: NpcEntity):
        completed_q = self.quest_manager.check_auto_turn_in(npc.name)
        if completed_q:
            next_q, idx, total = self.quest_manager.get_current_offer(npc.name, self.time_manager.current_season)
            reward_str = f"+{completed_q.reward_talers} тал."
            if completed_q.reward_item and completed_q.reward_item in ITEM_CATALOG:
                reward_str += f" та нагорода: «{ITEM_CATALOG[completed_q.reward_item].name}»"
            extra = f" Наступне завдання ({idx}/{total}): «{next_q.title}» — {next_q.description}" if next_q else ""
            self.hud.show_dialogue(
                npc.name,
                f"{npc.name} ({npc.role}) — КВЕСТ ЗДАНО! ({reward_str})",
                f"Дякую за виконану роботу «{completed_q.title}»! Ось твоя заслужена нагорода.{extra}",
                "[1] Взяти наступний квест    [2] Подивитись інший квест    [Q] Закрити",
            )
            return

        if npc.name == "Фермерка Ярина":
            self.hud.open_trade_menu(self.market_stalls[0])
            return
        if npc.name == "Коваль Тарас":
            self.hud.open_trade_menu(self.market_stalls[1])
            return

        offer, idx, total = self.quest_manager.get_current_offer(npc.name, self.time_manager.current_season)
        if offer:
            status_tag = " [ВЖЕ ПРИЙНЯТО]" if offer.accepted else ""
            self.hud.show_dialogue(
                npc.name,
                f"{npc.name} ({npc.role}) — Завдання {idx} із {total}{status_tag}",
                f"«{offer.title}»: {offer.description} (Нагорода: {offer.reward_talers} тал.)",
                "[1] Взяти цей квест    [2] Подивитись інший квест    [Q] Закрити діалог",
            )
        else:
            self.hud.show_dialogue(
                npc.name,
                f"{npc.name} ({npc.role})",
                "Усі мої завдання ти вже виконав та здав, козаче! Слава Україні!",
                "[Q] Закрити діалог",
            )

    def _on_quest_turned_in(self, quest):
        self.player_state.talers += quest.reward_talers
        self.player_state.gain_skill_xp("trading", 10.0)
        msg = f"Автоматично здано квест «{quest.title}» (+{quest.reward_talers} тал.)!"
        if quest.reward_item:
            self.player_state.add_item(quest.reward_item, 1)
            item_name = ITEM_CATALOG[quest.reward_item].name
            msg += f" Отримано: «{item_name}»!"
        self.event_bus.publish("NOTIFY", msg)

    def _on_fish_caught(self, caught_fish):
        SoundEffectsManager.play_fish_splash()
        self.player_state.add_item("fish", 1)
        self.event_bus.publish("ITEM_COLLECTED", "fish_caught")
        self.player_state.gain_skill_xp("fishing", 12.0)

    def _on_bonus_talers(self, amount: int):
        self.player_state.talers += amount

    def _on_resource_gained(self, data):
        item_key, qty = data
        self.player_state.add_item(item_key, qty)

    def _perform_attack(self, explicit_target=None):
        w_def = ITEM_CATALOG.get(self.player_state.equipped_weapon)
        is_ranged = bool(w_def and w_def.is_ranged)

        if is_ranged:
            # Перевірка куль та пороху для пострілу з пістоля
            b_qty = self.player_state.inventory.get("bullets", 0)
            p_qty = self.player_state.inventory.get("gunpowder", 0)
            if b_qty <= 0 or p_qty <= 0:
                self.event_bus.publish("NOTIFY", "Для пострілу з пістоля потрібні кулі та порох (купіть у Коваля)!")
                return
            self.player_state.inventory["bullets"] = b_qty - 1
            self.player_state.inventory["gunpowder"] = p_qty - 1
            if self.player_state.inventory["bullets"] <= 0:
                del self.player_state.inventory["bullets"]
            if self.player_state.inventory["gunpowder"] <= 0:
                del self.player_state.inventory["gunpowder"]
            self.event_bus.publish("INVENTORY_CHANGED", self.player_state)

        max_range = 28.0 if is_ranged else 5.2
        target_enemy = explicit_target

        # Якщо не передано конкретну ціль — шукаємо ворога, на якого дивиться гравець (у секторі погляду)
        if target_enemy is None:
            best_score = -1.0
            cam_pos = camera.world_position
            cam_fwd = camera.forward
            for enemy in self.wolves + self.bandits + self.hares + self.foxes:
                if not enemy.entity.enabled:
                    continue
                # Перевіряємо вектор як до ніг, так і до тулуба/голови ворога
                center_pos = enemy.entity.position + Vec3(0, 1.0, 0)
                to_enemy = center_pos - cam_pos
                dist = to_enemy.length()
                if dist <= max_range and dist > 0.01:
                    alignment = cam_fwd.dot(to_enemy.normalized())
                    if alignment >= 0.78 and alignment > best_score:
                        best_score = alignment
                        target_enemy = enemy

        if target_enemy is not None and getattr(target_enemy, "entity", None) and target_enemy.entity.enabled:
            dmg = self.player_state.attack_damage
            target_enemy.take_hit(dmg)
        elif is_ranged:
            self.event_bus.publish("NOTIFY", "Постріл з пістоля у повітря (ціль поза прицілом)!")

    def _on_egg_hatched(self, pos: Vec3):
        # Коли кількість курей (разом із курчатами) досягає 15 (>= 15), нові курчата вже не вилуплюються
        total_birds = len([c for c in self.chickens if c.entity.enabled]) + len([ch for ch in self.chicks if ch.entity.enabled])
        if total_birds >= 15:
            return
        self.chicks.append(ChickEntity(pos, self.event_bus))
        self.event_bus.publish("NOTIFY", "Із незібраного яйця біля курника вилупилося курча!")

    def _on_chick_grew_up(self, pos: Vec3):
        feather_palette = [(218, 138, 62, 255), (242, 236, 224, 255), (158, 86, 44, 255), (54, 48, 44, 255)]
        col = feather_palette[len(self.chickens) % len(feather_palette)]
        self.chickens.append(ChickenEntity(pos, col, self.event_bus, self.coop_eggs, self.coop_dirt))
        self.event_bus.publish("NOTIFY", "Курча виросло і стало дорослою куркою!")

    def _on_skill_xp(self, data):
        sk_key, amt = data
        self.player_state.gain_skill_xp(sk_key, amt)

    def _on_player_strike(self, enemy):
        self._perform_attack(explicit_target=enemy)

    def _on_player_attacked(self, data):
        attacker_name, raw_dmg = data
        SoundEffectsManager.play_player_grunt_u()
        taken = self.player_state.take_damage(raw_dmg)
        self.event_bus.publish("NOTIFY", f"{attacker_name} атакує вас! Отримано -{taken} HP (броня: {self.player_state.armor}).")
        if self.player_state.hp <= 0:
            self.player_state.hp = float(self.player_state.max_hp)
            self.player.position = Vec3(0, 2, -16)
            self.event_bus.publish("NOTIFY", "Ви зазнали тяжких поранень і отямилися в селі!")

    def _find_interact_target(self) -> IInteractable | None:
        # 1. Прямий raycast від камери (8.5 м), включно з дочірніми мешами яток/NPC
        hit = raycast(camera.world_position, camera.forward, distance=8.5, ignore=(self.player,))
        if hit.hit and hit.entity is not None:
            curr = hit.entity
            while curr is not None:
                ref = getattr(curr, "interactable_ref", curr)
                if isinstance(ref, IInteractable):
                    return ref
                curr = getattr(curr, "parent", None)

        # 2. Резервний пошук найближчого інтерактивного об'єкта у секторі погляду гравця (для яток та ворогів)
        cam_pos = camera.world_position
        cam_fwd = camera.forward
        best_target = None
        best_dist = 5.5

        best_dist_sq = best_dist * best_dist
        cx, cy, cz = cam_pos.x, cam_pos.y, cam_pos.z
        fx_d, fy_d, fz_d = cam_fwd.x, cam_fwd.y, cam_fwd.z

        def _check_cand(cand: IInteractable) -> None:
            nonlocal best_dist_sq, best_target
            ent = getattr(cand, "entity", cand)
            if ent is None or not getattr(ent, "enabled", True):
                return
            px = ent.x - cx
            py = (ent.y + 1.0) - cy
            pz = ent.z - cz
            if abs(px) > best_dist or abs(pz) > best_dist:
                return
            d_sq = px * px + py * py + pz * pz
            if 0.0001 < d_sq <= best_dist_sq:
                inv_len = 1.0 / (d_sq ** 0.5)
                dot = (fx_d * px + fy_d * py + fz_d * pz) * inv_len
                if dot >= 0.72:
                    best_dist_sq = d_sq
                    best_target = cand

        for stall in self.market_stalls:
            _check_cand(stall)
        for n in self.npcs:
            _check_cand(n)
        for w in self.wolves:
            _check_cand(w)
        for b in self.bandits:
            _check_cand(b)
        for h in self.hares:
            _check_cand(h)
        for fx in self.foxes:
            _check_cand(fx)
        if self.granary_bank:
            _check_cand(self.granary_bank)
        if self.hay_barn:
            _check_cand(self.hay_barn)

        return best_target

    def update(self):
        dt = time.dt
        self.hud.update_chest_drag_visual()
        if self.hud.pause_menu.enabled or self.hud.inventory_panel.enabled or self.hud.trade_panel.enabled or self.hud.craft_panel.enabled or self.hud.cook_panel.enabled or self.hud.chest_panel.enabled:
            return

        # Під час міні-гри риболовлі блокуємо стрибок від Пробілу (grounded=False), щоб персонаж не стрибав!
        if self.fishing_system.active_session:
            self.player.grounded = False
            holding_pull = held_keys["left mouse"] or held_keys["space"]
            state = self.fishing_system.active_session.update(dt, holding_pull)
            self.hud.update_fishing_minigame_ui(self.fishing_system.active_session)
            if state == "CAUGHT":
                caught = self.fishing_system.finalize_catch(self.fishing_system.active_session.target_species)
                self.hud.update_fishing_minigame_ui(None)
                self.player.grounded = True
                self.event_bus.publish("NOTIFY", f"Чудово! Спіймано: {caught.species.name} ({caught.weight_kg:.2f} кг)!")
            elif state == "ESCAPED":
                self.fishing_system.cancel_minigame()
                self.hud.update_fishing_minigame_ui(None)
                self.player.grounded = True
                self.event_bus.publish("NOTIFY", "Риба зірвалася з гачка! Спробуйте ще раз або купіть вудку у Коваля.")
            return

        # Обмежуємо dt зверху (clamp_dt = 0.05), щоб при мікро-підвантаженні кадрів не було телепортації/ривка при бігу
        safe_dt = min(dt, 0.05)
        is_moving = held_keys["w"] or held_keys["a"] or held_keys["s"] or held_keys["d"]
        target_speed = 12.0 if (held_keys["shift"] and is_moving and self.player_state.stamina > 0) else 7.0
        self.player.speed += (target_speed - self.player.speed) * min(1.0, safe_dt * 14.0)
        if not hasattr(self, "_footstep_timer"):
            self._footstep_timer = 0.0
        if is_moving and self.player.grounded:
            self._footstep_timer -= safe_dt
            if self._footstep_timer <= 0:
                if target_speed > 8.0:
                    self._footstep_timer = 0.28
                    SoundEffectsManager.play_player_run_step()
                else:
                    self._footstep_timer = 0.46
                    SoundEffectsManager.play_player_walk_step()
        else:
            self._footstep_timer = 0.05

        if target_speed > 8.0:
            self.player_state.stamina = max(0.0, self.player_state.stamina - safe_dt * 15.0)
            self.player_state.gain_skill_xp("running", safe_dt * 6.0)
        else:
            self.player_state.stamina = min(float(self.player_state.max_stamina), self.player_state.stamina + safe_dt * 7.5)

        self.time_manager.update(dt)
        game_dt = (dt / self.time_manager.DAY_CYCLE_SECONDS) * 86400.0
        for stall in self.market_stalls:
            stall.update(game_dt)

        if self._interact_cooldown > 0:
            self._interact_cooldown -= dt

        fair_open = self.time_manager.is_fair_open
        for f_npc in self.fair_npcs:
            f_npc.entity.enabled = fair_open

        px_e, pz_e = self.player.x, self.player.z
        for npc in self.npcs:
            ent = getattr(npc, "entity", None)
            if ent is not None and ent.enabled:
                dx = ent.x - px_e
                dz = ent.z - pz_e
                if (dx * dx + dz * dz) < 12250.0:  # ~110 м
                    npc.update(dt)
        if self.milk_barrel:
            self.milk_barrel.update(dt)
        if self.cheese_press:
            self.cheese_press.update(dt)
        if self.compost_pit:
            self.compost_pit.update_compost(dt)
        if self.bell_tower:
            self.bell_tower.update_bell(dt)
        for cow in self.cows:
            cent = getattr(cow, "entity", None)
            if cent is not None and cent.enabled:
                dx = cent.x - px_e
                dz = cent.z - pz_e
                if (dx * dx + dz * dz) < 8100.0:  # ~90 м
                    cow.update(dt)
        for chicken in self.chickens:
            ch_ent = getattr(chicken, "entity", None)
            if ch_ent is not None and ch_ent.enabled:
                dx = ch_ent.x - px_e
                dz = ch_ent.z - pz_e
                if (dx * dx + dz * dz) < 8100.0:  # ~90 м
                    chicken.update(dt, game_dt)
        for chick in self.chicks:
            chk_ent = getattr(chick, "entity", None)
            if chk_ent is not None and chk_ent.enabled:
                dx = chk_ent.x - px_e
                dz = chk_ent.z - pz_e
                if (dx * dx + dz * dz) < 8100.0:  # ~90 м
                    chick.update(dt, game_dt)
        for egg in self.coop_eggs:
            egg.update_incubation(game_dt)
        for gp in self.river_grass:
            gp.update_regrowth(game_dt)
        for dryer in self.hay_dryers:
            dryer.update(dt)
        if not hasattr(self, "_cull_timer"):
            self._cull_timer = 0.0
        self._cull_timer -= dt
        do_cull = self._cull_timer <= 0
        if do_cull:
            self._cull_timer = 0.25

        p_pos_cull = self.player.position
        for fl in self.flora:
            fl.update_regrowth(dt)
            if do_cull and not fl.is_felled:
                # Distance Culling: рендеримо дерева лише в радіусі 195 м від гравця
                should_enable = (abs(fl.x - p_pos_cull.x) < 195.0 and abs(fl.z - p_pos_cull.z) < 195.0)
                if fl.enabled != should_enable:
                    fl.enabled = should_enable
        for fe in self.forest_forage:
            fe.update_regrowth(dt)
        p_pos = self.player.position
        px_now, pz_now = p_pos.x, p_pos.z
        for hare in self.hares:
            if hare.entity.enabled:
                dx = hare.entity.x - px_now
                dz = hare.entity.z - pz_now
                if (dx * dx + dz * dz) < 19600.0:  # 140^2
                    hare.update(dt, p_pos)
        for fox in self.foxes:
            if fox.entity.enabled:
                dx = fox.entity.x - px_now
                dz = fox.entity.z - pz_now
                if (dx * dx + dz * dz) < 22500.0:  # 150^2
                    fox.update(dt, p_pos)
        for wolf in self.wolves:
            if wolf.entity.enabled:
                dx = wolf.entity.x - px_now
                dz = wolf.entity.z - pz_now
                if (dx * dx + dz * dz) < 25600.0:  # 160^2
                    wolf.update(dt, p_pos)
        for bandit in self.bandits:
            if bandit.entity.enabled or bandit._respawn_timer > 0:
                bandit.update(dt, p_pos)

        h = int(self.time_manager.hour_of_day)
        m = int((self.time_manager.hour_of_day - h) * 60)
        fair_status = "Ярмарок: ВІДЧИНЕНО" if fair_open else "Ярмарок: ЗАЧИНЕНО"
        ps = self.player_state
        inst_fps = (1.0 / safe_dt) if safe_dt > 0.0001 else 0.0
        self._smooth_fps = inst_fps if not hasattr(self, "_smooth_fps") else (self._smooth_fps * 0.9 + inst_fps * 0.1)
        fps_int = int(round(self._smooth_fps))
        status_str = (
            f"{self.time_manager.current_season.value} | {h:02d}:{m:02d} | FPS: {fps_int} | Таляри: {ps.talers} | {fair_status}\n"
            f"[Tab] Інвентар   [K] Крафт   [Коліщатко] Слот   [ЛКМ] Удар/Їжа   [E] Дія   [F] Рибалка"
        )
        if getattr(self, "_last_status_str", None) != status_str:
            self._last_status_str = status_str
            self.hud.status_text.text = status_str

        w_name = ITEM_CATALOG[ps.equipped_weapon].name if ps.equipped_weapon in ITEM_CATALOG else "Руки"
        vitals_str = (
            f"HP: {int(ps.hp)}/{ps.max_hp} | Стаміна: {int(ps.stamina)}/{ps.max_stamina} | "
            f"Броня: {ps.armor} | Зброя: {w_name} (Урон {ps.attack_damage}) | Риболовля: {ps.fishing_skill}"
        )
        if getattr(self, "_last_vitals_str", None) != vitals_str:
            self._last_vitals_str = vitals_str
            self.hud.vitals_text.text = vitals_str

        # Звуки при вході у загін із курми (кокання) та загін із коровами (мукання)
        if not hasattr(self, "_in_chicken_pen"):
            self._in_chicken_pen = False
            self._in_cow_pen = False
            self._pen_sfx_cd = 0.0
        if self._pen_sfx_cd > 0:
            self._pen_sfx_cd -= dt

        px, pz = self.player.x, self.player.z
        in_chickens = (-13.5 <= px <= -2.5) and (10.0 <= pz <= 21.2)
        if in_chickens and not self._in_chicken_pen and self._pen_sfx_cd <= 0:
            self._pen_sfx_cd = 2.0
            SoundEffectsManager.play_chicken_cluck()
        self._in_chicken_pen = in_chickens

        in_cows = (-31.5 <= px <= -18.0) and (-5.5 <= pz <= 12.5)
        if in_cows and not self._in_cow_pen and self._pen_sfx_cd <= 0:
            self._pen_sfx_cd = 2.0
            SoundEffectsManager.play_cow_moo()
        self._in_cow_pen = in_cows

        if not hasattr(self, "_ray_timer"):
            self._ray_timer = 0.0
            self._cached_target = None
        self._ray_timer -= dt
        if self._ray_timer <= 0:
            self._ray_timer = 0.08
            self._cached_target = self._find_interact_target()
        target = self._cached_target
        self.hud.prompt_text.text = target.get_prompt() if target else ""
        if target and held_keys["e"] and self._interact_cooldown <= 0:
            self._interact_cooldown = 0.45
            target.interact(self.player)

    def input(self, key):
        if key == "tab":
            self.hud.toggle_inventory()
            return
        if key == "k":
            self.hud.toggle_craft_menu()
            return

        if key == "escape":
            if self.fishing_system.active_session:
                self.fishing_system.cancel_minigame()
                self.hud.update_fishing_minigame_ui(None)
                self.player.grounded = True
                return
            if self.hud.chest_panel.enabled:
                self.hud.close_chest_menu()
                return
            if self.hud.cook_panel.enabled:
                self.hud.close_cook_menu()
                return
            if self.hud.craft_panel.enabled:
                self.hud.toggle_craft_menu()
                return
            if self.hud.inventory_panel.enabled:
                self.hud.toggle_inventory()
                return
            if self.hud.trade_panel.enabled:
                self.hud.close_trade_menu()
                return
            if self.hud.dialogue_panel.enabled:
                self.hud.close_dialogue()
                return
            self.hud.toggle_pause_menu()
            return

        if key == "f11" or (key == "enter" and held_keys["alt"]):
            self.hud.toggle_fullscreen()
            return

        if self.hud.trade_panel.enabled and key == "q":
            self.hud.close_trade_menu()
            return

        # Скролінг товарів у меню ятки коліщатком миші
        if self.hud.trade_panel.enabled:
            if key == "scroll up":
                self.hud.scroll_trade_buy(-1)
                self.hud.scroll_trade_sell(-1)
                return
            elif key == "scroll down":
                self.hud.scroll_trade_buy(1)
                self.hud.scroll_trade_sell(1)
                return

        if self.hud.is_any_modal_open:
            return

        # Прокрутка коліщатка миші: з Alt або Control — скрол квестів, без — зміна слоту інвентарю
        if key == "scroll up":
            if held_keys["alt"] or held_keys["control"]:
                self.hud.scroll_quests(-1)
            else:
                self.player_state.scroll_slot(-1)
            return
        elif key == "scroll down":
            if held_keys["alt"] or held_keys["control"]:
                self.hud.scroll_quests(1)
            else:
                self.player_state.scroll_slot(1)
            return

        # Ліва кнопка миші: якщо обрана їжа — з'їсти; якщо зброя/інше — атакувати ворога в секторі погляду
        if key == "left mouse up":
            self.hud.finish_chest_drag_on_release()
            return

        if key == "left mouse down":
            sel_id = self.player_state.selected_item_id
            if self.player_state.is_holding_axe:
                t_obj = self._find_interact_target()
                if isinstance(t_obj, FloraEntity):
                    t_obj.chop_with_axe()
                    return
            if sel_id and sel_id in ITEM_CATALOG and ITEM_CATALOG[sel_id].category == "food":
                msg = self.player_state.use_or_equip(sel_id)
                self.event_bus.publish("NOTIFY", msg)
            else:
                self._perform_attack()
            return

        if self.hud.dialogue_panel.enabled and self.hud.active_npc_name:
            npc_name = self.hud.active_npc_name
            if key == "1":
                accepted_q = self.quest_manager.accept_current_offer(npc_name, self.time_manager.current_season)
                if accepted_q:
                    self.event_bus.publish("NOTIFY", f"Прийнято квест: «{accepted_q.title}»!")
                    self.hud.close_dialogue()
                return
            elif key == "2":
                offer, idx, total = self.quest_manager.cycle_next_offer(npc_name, self.time_manager.current_season)
                if offer:
                    status_tag = " [ВЖЕ ПРИЙНЯТО]" if offer.accepted else ""
                    self.hud.show_dialogue(
                        npc_name,
                        f"{npc_name} — Завдання {idx} із {total}{status_tag}",
                        f"«{offer.title}»: {offer.description} (Нагорода: {offer.reward_talers} тал.)",
                        "[1] Взяти цей квест    [2] Подивитись інший квест    [Q] Закрити діалог",
                    )
                return
            elif key == "q":
                self.hud.close_dialogue()
                return

        if key == "y":
            self.time_manager.advance_season()
        elif key == "t":
            self.time_manager.advance_hours(1.0)
        elif key == "f":
            if not self.player_state.is_holding_fishing_rod:
                self.event_bus.publish("NOTIFY", "Для ловіння риби візьміть у руку Вудку коліщатком миші!")
                return
            hit = raycast(camera.world_position, camera.forward, distance=12.0, ignore=(self.player,))
            looking_at_river = hit.hit and isinstance(hit.entity, RiverZone)
            if self.player.z >= 26 or looking_at_river:
                self.fishing_system.start_minigame(self.time_manager.current_season, self.player_state.fishing_skill)
            else:
                self.event_bus.publish("NOTIFY", "Підійдіть до причалу на річці, щоб закинути вудку!")


if __name__ == "__main__":
    game = CossackSlobodaApp()

    def update():
        game.update()

    def input(key):
        game.input(key)

    game.app.run()

def _apply_usivka_atmosphere_step2(game_obj=None) -> None:
    """М'яко налаштовує небо та легкий туман для глибини горизонту без просадки FPS."""
    try:
        from ursina import scene, color, Fog

        is_night = bool(getattr(game_obj, "is_night", False)) if game_obj is not None else False
        if game_obj is not None and hasattr(game_obj, "time_of_day"):
            try:
                tod = float(getattr(game_obj, "time_of_day") or 10.0) % 24.0
                is_night = tod < 5.5 or tod >= 20.5
            except Exception:
                pass

        if is_night:
            sky_col = color.rgb(0.07, 0.10, 0.18)
            fog_col = color.rgb(0.08, 0.11, 0.20)
            fog_density = 0.0045
        else:
            sky_col = color.rgb(0.56, 0.74, 0.88)
            fog_col = color.rgb(0.68, 0.80, 0.89)
            fog_density = 0.0028

        if hasattr(scene, "clear_color"):
            scene.clear_color = sky_col

        fog = getattr(game_obj, "_step2_fog", None) if game_obj is not None else None
        if fog is None:
            fog = Fog("usivka_step2_fog")
            fog.setColor(fog_col)
            fog.setExpDensity(fog_density)
            scene.setFog(fog)
            if game_obj is not None:
                game_obj._step2_fog = fog
        else:
            fog.setColor(fog_col)
            fog.setExpDensity(fog_density)
    except Exception:
        pass

_apply_usivka_atmosphere_step2()

def _apply_usivka_step3_world_and_hud(game_obj=None) -> None:
    """Акуратно підтягує читабельність HUD та легкі візуальні акценти сцени без втрати FPS."""
    try:
        from ursina import color

        if game_obj is None:
            return

        # Підвищуємо читабельність текстових підказок та панелей HUD, якщо вони існують
        for attr_name in ("hud", "ui", "hud_controller"):
            hud_obj = getattr(game_obj, attr_name, None)
            if hud_obj is None:
                continue
            for sub_name in ("prompt_text", "interact_text", "status_text", "info_text", "quest_text"):
                txt_ent = getattr(hud_obj, sub_name, None)
                if txt_ent is not None and hasattr(txt_ent, "background"):
                    try:
                        txt_ent.background = True
                        txt_ent.background_color = color.rgba(0.05, 0.05, 0.07, 0.55)
                    except Exception:
                        pass

        # Легка нічна/вечірня корекція контрасту без створення зайвих важких джерел світла
        if getattr(game_obj, "_step3_applied", False):
            return
        game_obj._step3_applied = True
    except Exception:
        pass

_apply_usivka_step3_world_and_hud()

def create_authentic_bohun_model(parent_entity) -> None:
    """Будує деталізованого козацького Сотника Богуна XVII століття."""
    if parent_entity is None:
        return
    from ursina import Entity, color, destroy

    # Видаляємо всі старі примітиви
    for c in list(getattr(parent_entity, "children", [])):
        if c.name != "interaction_trigger" and getattr(c, "is_hud", False) is False:
            try:
                destroy(c)
            except Exception:
                pass

    # Палітра кольорів
    c_crimson = color.rgb(0.62, 0.06, 0.10)   # Темно-червоне, бордове сукно жупана
    c_dark_red = color.rgb(0.48, 0.04, 0.06)  # Внутрішні складки / верх шапки
    c_gold = color.rgb(0.85, 0.68, 0.15)      # Декоративні застібки, пояс, гарда
    c_brass = color.rgb(0.72, 0.54, 0.12)     # Окуття шаблі, аграфа
    c_skin = color.rgb(0.84, 0.61, 0.45)      # Обличчя, шия, кисті
    c_blue = color.rgb(0.12, 0.22, 0.52)      # Шаровари
    c_boots = color.rgb(0.24, 0.11, 0.07)     # Чоботи
    c_fur = color.rgb(0.14, 0.10, 0.09)       # Смушкова шапка
    c_feather = color.rgb(0.78, 0.74, 0.68)   # Перо
    c_mustache = color.rgb(0.08, 0.06, 0.05)  # Вуса

    # --- 1. ШИЯ ТА ГОЛОВА ---
    # Високий комір-стійка жупана
    Entity(parent=parent_entity, model="cube", position=(0, 1.82, 0), scale=(0.18, 0.14, 0.18), color=c_crimson)
    Entity(parent=parent_entity, model="cube", position=(0, 1.82, 0.08), scale=(0.19, 0.14, 0.04), color=c_gold) # Оздоблення коміра
    # Шия
    Entity(parent=parent_entity, model="cube", position=(0, 1.89, 0), scale=(0.14, 0.12, 0.14), color=c_skin)
    # Голова
    head = Entity(parent=parent_entity, model="cube", position=(0, 2.06, 0), scale=(0.28, 0.28, 0.26), color=c_skin)

    # Очі
    Entity(parent=head, model="cube", position=(-0.07, 0.04, 0.135), scale=(0.04, 0.02, 0.01), color=color.rgb(0.1, 0.1, 0.1))
    Entity(parent=head, model="cube", position=(0.07, 0.04, 0.135), scale=(0.04, 0.02, 0.01), color=color.rgb(0.1, 0.1, 0.1))

    # Справжні довгі козацькі вуса, що звисають донизу
    # Основа під носом
    Entity(parent=head, model="cube", position=(0, -0.05, 0.14), scale=(0.18, 0.035, 0.025), color=c_mustache)
    # Ліві звисаючі пасма (довгі, нижче підборіддя)
    Entity(parent=head, model="cube", position=(-0.08, -0.14, 0.14), scale=(0.035, 0.18, 0.025), rotation=(0, 0, 12), color=c_mustache)
    Entity(parent=head, model="cube", position=(-0.11, -0.25, 0.13), scale=(0.025, 0.14, 0.025), rotation=(0, 0, 25), color=c_mustache)
    # Праві звисаючі пасма
    Entity(parent=head, model="cube", position=(0.08, -0.14, 0.14), scale=(0.035, 0.18, 0.025), rotation=(0, 0, -12), color=c_mustache)
    Entity(parent=head, model="cube", position=(0.11, -0.25, 0.13), scale=(0.025, 0.14, 0.025), rotation=(0, 0, -25), color=c_mustache)

    # --- 2. КОЗАЦЬКА ШАПКА З ПЕРОМ (XVII ст.) ---
    # Хутряна основа (кучма)
    Entity(parent=head, model="cube", position=(0, 0.18, 0), scale=(0.34, 0.15, 0.32), color=c_fur)
    Entity(parent=head, model="cube", position=(0, 0.22, 0), scale=(0.32, 0.12, 0.30), color=c_fur)
    # Бордовий сукняний верх (округла тулія)
    Entity(parent=head, model="cube", position=(0, 0.29, 0), scale=(0.28, 0.10, 0.26), color=c_dark_red)
    # Металева аграфа (застібка пера збоку справа)
    Entity(parent=head, model="cube", position=(0.14, 0.23, 0.08), scale=(0.05, 0.06, 0.04), color=c_brass)
    # Велике декоративне перо, спрямоване вгору і трохи назад
    Entity(parent=head, model="cube", position=(0.17, 0.38, 0.06), scale=(0.03, 0.28, 0.02), rotation=(-15, 0, -10), color=c_feather)
    Entity(parent=head, model="cube", position=(0.21, 0.52, 0.03), scale=(0.025, 0.20, 0.02), rotation=(-25, 0, -15), color=c_feather)

    # --- 3. ІСТОРИЧНИЙ ЖУПАН (XVII ст.) ---
    # Приталена верхня частина
    Entity(parent=parent_entity, model="cube", position=(0, 1.48, 0), scale=(0.52, 0.50, 0.34), color=c_crimson)
    # Ряд декоративних застібок (гудзиків/пасиків по центру)
    for z in range(6):
        Entity(parent=parent_entity, model="cube", position=(0, 1.62 - z * 0.06, 0.175), scale=(0.08, 0.02, 0.02), color=c_gold)

    # Пояс-кушак на талії
    Entity(parent=parent_entity, model="cube", position=(0, 1.18, 0), scale=(0.56, 0.12, 0.38), color=c_gold)
    # Звисаючі кінці пояса
    Entity(parent=parent_entity, model="cube", position=(0.08, 0.94, 0.19), scale=(0.11, 0.36, 0.03), rotation=(0, 0, -4), color=c_gold)

    # Вільні розкльошені поли жупана (до колін)
    Entity(parent=parent_entity, model="cube", position=(0, 0.92, 0), scale=(0.58, 0.40, 0.40), color=c_crimson)
    Entity(parent=parent_entity, model="cube", position=(0, 0.68, 0), scale=(0.62, 0.32, 0.42), color=c_crimson)

    # Довгі вузькі рукави
    Entity(parent=parent_entity, model="cube", position=(-0.32, 1.42, 0), scale=(0.14, 0.58, 0.18), color=c_crimson)
    Entity(parent=parent_entity, model="cube", position=(0.32, 1.42, 0), scale=(0.14, 0.58, 0.18), color=c_crimson)
    # Оздоблення манжетів
    Entity(parent=parent_entity, model="cube", position=(-0.32, 1.14, 0), scale=(0.15, 0.04, 0.19), color=c_gold)
    Entity(parent=parent_entity, model="cube", position=(0.32, 1.14, 0), scale=(0.15, 0.04, 0.19), color=c_gold)
    # Кисті рук
    Entity(parent=parent_entity, model="cube", position=(-0.32, 1.07, 0), scale=(0.11, 0.11, 0.11), color=c_skin)
    Entity(parent=parent_entity, model="cube", position=(0.32, 1.07, 0), scale=(0.11, 0.11, 0.11), color=c_skin)

    # --- 4. ШАБЛЯ З РІЗЬБЛЕНИМИ ОКУТТЯМИ ТА ГАРДОЮ ---
    saber_node = Entity(parent=parent_entity, position=(-0.33, 0.92, -0.06), rotation=(22, -18, 8))
    # Руків'я з нахилом
    Entity(parent=saber_node, model="cube", position=(0, 0.24, 0.03), scale=(0.035, 0.14, 0.045), rotation=(0, 0, -5), color=c_brass)
    # Гарда / Перехрестя
    Entity(parent=saber_node, model="cube", position=(0, 0.16, 0.03), scale=(0.14, 0.03, 0.05), color=c_gold)
    # Верхнє окуття піхов (устьє)
    Entity(parent=saber_node, model="cube", position=(0, 0.10, 0.01), scale=(0.045, 0.08, 0.065), color=c_brass)
    # Вигнуті піхви
    Entity(parent=saber_node, model="cube", position=(0, -0.16, -0.02), scale=(0.035, 0.44, 0.055), rotation=(6, 0, 0), color=color.rgb(0.12, 0.12, 0.12))
    Entity(parent=saber_node, model="cube", position=(-0.02, -0.42, -0.06), scale=(0.032, 0.30, 0.052), rotation=(14, 0, 0), color=color.rgb(0.12, 0.12, 0.12))
    # Металеві різьблені обоймиці та наконечник піхов
    Entity(parent=saber_node, model="cube", position=(0, -0.02, -0.01), scale=(0.04, 0.03, 0.06), color=c_gold)
    Entity(parent=saber_node, model="cube", position=(-0.01, -0.22, -0.03), scale=(0.038, 0.03, 0.058), color=c_gold)
    Entity(parent=saber_node, model="cube", position=(-0.03, -0.54, -0.08), scale=(0.035, 0.08, 0.055), color=c_brass)

    # --- 5. НОГИ (ШАРОВАРИ ТА ЧОБОТИ) ---
    Entity(parent=parent_entity, model="cube", position=(-0.14, 0.38, 0), scale=(0.19, 0.52, 0.22), color=c_blue)
    Entity(parent=parent_entity, model="cube", position=(0.14, 0.38, 0), scale=(0.19, 0.52, 0.22), color=c_blue)
    # Чоботи
    Entity(parent=parent_entity, model="cube", position=(-0.14, 0.08, 0.03), scale=(0.17, 0.16, 0.22), color=c_boots)
    Entity(parent=parent_entity, model="cube", position=(0.14, 0.08, 0.03), scale=(0.17, 0.16, 0.22), color=c_boots)

def _resolve_custom_bgm_path() -> str | None:
    base_dir = os.path.abspath(os.getcwd())
    candidates = [
        os.path.join(base_dir, "sound", "Pidmanula.mp3"),
        os.path.join(base_dir, "assets", "sound", "Pidmanula.mp3"),
        os.path.join(base_dir, "assets", "music", "Pidmanula.mp3"),
        os.path.join(base_dir, "music", "Pidmanula.mp3"),
        os.path.join(base_dir, "Pidmanula.mp3"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    for root, _, files in os.walk(base_dir):
        if "Pidmanula.mp3" in files:
            return os.path.join(root, "Pidmanula.mp3")
    return None


def _stop_legacy_background_music(game_obj=None) -> None:
    candidates = []
    if game_obj is not None:
        for attr in ("bgm", "music", "bg_music", "ambient_music", "music_audio", "current_bgm"):
            val = getattr(game_obj, attr, None)
            if val is not None:
                candidates.append(val)
    for attr in ("bgm", "music", "bg_music", "ambient_music"):
        val = globals().get(attr)
        if val is not None:
            candidates.append(val)

    custom_player = globals().get("_USIVKA_CUSTOM_BGM_PLAYER")
    for item in candidates:
        if item is custom_player:
            continue
        try:
            if hasattr(item, "stop"):
                item.stop()
        except Exception:
            pass
        try:
            if hasattr(item, "loop"):
                item.loop = False
        except Exception:
            pass
        try:
            if hasattr(item, "volume"):
                item.volume = 0
        except Exception:
            pass


def _get_target_music_volume(game_obj=None) -> float:
    for obj in (game_obj, globals().get("game")):
        if obj is not None:
            for attr in ("music_volume", "bgm_volume", "music_vol"):
                if hasattr(obj, attr):
                    try:
                        return max(0.0, min(1.0, float(getattr(obj, attr))))
                    except Exception:
                        pass
            settings = getattr(obj, "settings", None)
            if isinstance(settings, dict):
                for key in ("music_volume", "bgm_volume", "music"):
                    if key in settings:
                        try:
                            return max(0.0, min(1.0, float(settings[key])))
                        except Exception:
                            pass
    return 0.6


def start_custom_background_music(game_obj=None) -> None:
    from ursina import Audio

    _stop_legacy_background_music(game_obj)
    track_path = _resolve_custom_bgm_path()
    if not track_path:
        return

    vol = _get_target_music_volume(game_obj)
    player = globals().get("_USIVKA_CUSTOM_BGM_PLAYER")

    if player is not None:
        try:
            if getattr(player, "clip", None) != track_path:
                player.stop()
                player = None
        except Exception:
            player = None

    if player is None:
        player = Audio(
            track_path,
            loop=True,
            autoplay=True,
            volume=vol,
            pitch=1.0,
        )
        globals()["_USIVKA_CUSTOM_BGM_PLAYER"] = player
    else:
        try:
            player.loop = True
            player.pitch = 1.0
            player.volume = vol
            if not getattr(player, "playing", False):
                player.play()
        except Exception:
            pass


def sync_custom_background_music_volume(game_obj=None) -> None:
    _stop_legacy_background_music(game_obj)
    player = globals().get("_USIVKA_CUSTOM_BGM_PLAYER")
    if player is None:
        start_custom_background_music(game_obj)
        return
    try:
        player.loop = True
        player.pitch = 1.0
        player.volume = _get_target_music_volume(game_obj)
        if not getattr(player, "playing", False):
            player.play()
    except Exception:
        pass

