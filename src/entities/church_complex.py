import math
import random
from ursina import Entity, Vec3, color, time
from src.core.interfaces import IInteractable


class ChurchFontEntity(Entity, IInteractable):
    """Купіль у правому кутку церкви: вміщує 3 відра води, обнуляється щодня."""

    MAX_BUCKETS = 3

    def __init__(self, position: Vec3, event_bus, player_state, water_tex, wood_tex):
        super().__init__(position=position)
        self.event_bus = event_bus
        self.player_state = player_state
        self.fill_count = 0

        Entity(parent=self, model="cube", scale=(1.45, 0.16, 1.45), position=(0, 0.08, 0), texture=wood_tex, collider="box")
        Entity(parent=self, model="cube", scale=(1.45, 0.72, 0.14), position=(0, 0.44, 0.65), texture=wood_tex, collider="box")
        Entity(parent=self, model="cube", scale=(1.45, 0.72, 0.14), position=(0, 0.44, -0.65), texture=wood_tex, collider="box")
        Entity(parent=self, model="cube", scale=(0.14, 0.72, 1.16), position=(-0.65, 0.44, 0), texture=wood_tex, collider="box")
        Entity(parent=self, model="cube", scale=(0.14, 0.72, 1.16), position=(0.65, 0.44, 0), texture=wood_tex, collider="box")

        self.water_mesh = Entity(
            parent=self,
            model="cube",
            scale=(1.14, 0.04, 1.14),
            position=(0, 0.22, 0),
            texture=water_tex,
            color=color.rgba(72, 162, 218, 225),
            enabled=False,
        )
        self._sync_water_level()

    def _sync_water_level(self) -> None:
        if self.fill_count <= 0:
            self.fill_count = 0
            self.water_mesh.enabled = False
            self.water_mesh.scale_y = 0.04
            self.water_mesh.y = 0.22
            return

        ratio = min(1.0, self.fill_count / float(self.MAX_BUCKETS))
        h = 0.12 + 0.34 * ratio
        self.water_mesh.enabled = True
        self.water_mesh.scale_y = h
        self.water_mesh.y = 0.16 + h * 0.5

    def reset_for_new_day(self) -> None:
        if self.fill_count > 0:
            self.fill_count = 0
            self._sync_water_level()
            if self.event_bus is not None:
                self.event_bus.publish("CHURCH_FONT_RESET", 0)

    def get_prompt(self) -> str:
        has_full_bucket = bool(self.player_state and self.player_state.inventory.get("water_bucket", 0) > 0)
        if self.fill_count >= self.MAX_BUCKETS:
            return f"Купіль повна ({self.fill_count}/{self.MAX_BUCKETS} відер води — до наступного дня)"
        if has_full_bucket:
            return f"[E] Залити воду у купіль ({self.fill_count}/{self.MAX_BUCKETS} відер)"
        return f"Купіль ({self.fill_count}/{self.MAX_BUCKETS} відер води — візьміть наповнене відро з водою)"

    def interact(self, player) -> None:
        if self.fill_count >= self.MAX_BUCKETS:
            if self.event_bus is not None:
                self.event_bus.publish("NOTIFY", f"Купіль уже заповнена ({self.MAX_BUCKETS}/{self.MAX_BUCKETS} відер).")
            return

        if not self.player_state or self.player_state.inventory.get("water_bucket", 0) <= 0:
            if self.event_bus is not None:
                self.event_bus.publish("NOTIFY", "Потрібне наповнене відро з водою, щоб заповнити купіль [E].")
            return

        cur_full = self.player_state.inventory.get("water_bucket", 0)
        self.player_state.inventory["water_bucket"] = max(0, cur_full - 1)
        if self.player_state.inventory["water_bucket"] == 0:
            del self.player_state.inventory["water_bucket"]
        self.player_state.inventory["bucket"] = self.player_state.inventory.get("bucket", 0) + 1

        self.fill_count += 1
        self._sync_water_level()

        if self.event_bus is not None:
            self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
            self.event_bus.publish("CHURCH_FONT_FILLED", self.fill_count)
            self.event_bus.publish(
                "NOTIFY",
                f"Ви залили воду у купіль ({self.fill_count}/{self.MAX_BUCKETS}). Відро тепер порожнє.",
            )


class ChurchDoorInteractable(Entity, IInteractable):
    """Двері церкви: відчинені вдень для входу всередину, зачинені вночі."""

    def __init__(self, position: Vec3, inside_pos: Vec3, outside_pos: Vec3, church_ref, event_bus, wood_tex):
        super().__init__(
            model="cube",
            scale=(1.4, 2.35, 0.16),
            position=position,
            texture=wood_tex,
        )
        self.closed_pos = Vec3(position.x, position.y, position.z)
        self.open_pos = Vec3(position.x - 0.85, position.y, position.z + 0.45)
        self.inside_pos = inside_pos
        self.outside_pos = outside_pos
        self.church_ref = church_ref
        self.event_bus = event_bus

    def set_open_state(self, is_open: bool) -> None:
        if is_open:
            self.rotation_y = -78.0
            self.position = Vec3(self.open_pos.x, self.open_pos.y, self.open_pos.z)
            self.collider = None
        else:
            self.rotation_y = 0.0
            self.position = Vec3(self.closed_pos.x, self.closed_pos.y, self.closed_pos.z)
            self.collider = "box"

    def get_prompt(self) -> str:
        if self.church_ref and not self.church_ref.is_daytime:
            return "Церква зачинена на ніч (приходьте вдень)"
        return "[E] Увійти до церкви / вийти надвір"

    def interact(self, player) -> None:
        if self.church_ref and not self.church_ref.is_daytime:
            if self.event_bus is not None:
                self.event_bus.publish("NOTIFY", "Вночі двері церкви зачинені. Заходьте вдень!")
            return

        if player is None:
            return

        # Якщо гравець ближче до центру/глибини церкви — виводимо назовні, інакше заводимо всередину
        if player.z < self.church_ref.z + 4.4:
            player.position = Vec3(self.outside_pos.x, self.outside_pos.y, self.outside_pos.z)
            if self.event_bus is not None:
                self.event_bus.publish("NOTIFY", "Ви вийшли з церкви надвір.")
        else:
            player.position = Vec3(self.inside_pos.x, self.inside_pos.y, self.inside_pos.z)
            if self.event_bus is not None:
                self.event_bus.publish("NOTIFY", "Ви увійшли всередину церкви.")


class ChurchComplexEntity(Entity):
    """
    Модифікована церква:
    - вхід всередину, двері відчинені вдень і зачинені вночі;
    - вночі над церквою літають кажани;
    - всередині: іконостас біля дальньої стіни, образи Божої Матері та Ісуса з одного боку, образ Бога — з іншого;
    - у правому кутку всередині стоїть купіль на 3 відра води, яка спорожнюється щодня.
    """

    def __init__(self, position: Vec3, event_bus, player_state=None, time_manager=None):
        super().__init__(position=position)
        self.event_bus = event_bus
        self.player_state = player_state
        self.time_manager = time_manager
        self.is_daytime = True
        self._last_day_index = None

        wall_tex = None
        roof_tex = None
        gold_tex = None
        wood_tex = None
        water_tex = None
        icon_mary_tex = None
        icon_jesus_tex = None
        icon_god_tex = None
        iconostasis_tex = None

        try:
            from src.graphics.texture_factory import TextureFactory
            wall_tex = TextureFactory.create_solid_texture((232, 224, 206, 255), noise=8)
            roof_tex = TextureFactory.create_solid_texture((54, 112, 76, 255), noise=8)
            gold_tex = TextureFactory.create_solid_texture((228, 178, 42, 255), noise=6)
            wood_tex = TextureFactory.create_plank_texture((104, 66, 36))
            water_tex = TextureFactory.create_solid_texture((48, 142, 198, 255), noise=4)
            icon_mary_tex = TextureFactory.create_ui_panel_texture(rgba=(138, 42, 48, 255), border_rgba=(226, 182, 54, 255))
            icon_jesus_tex = TextureFactory.create_ui_panel_texture(rgba=(58, 38, 92, 255), border_rgba=(226, 182, 54, 255))
            icon_god_tex = TextureFactory.create_ui_panel_texture(rgba=(96, 68, 28, 255), border_rgba=(238, 194, 58, 255))
            iconostasis_tex = TextureFactory.create_ui_panel_texture(rgba=(124, 76, 34, 255), border_rgba=(228, 182, 48, 255))
        except Exception:
            pass

        Entity(parent=self, model="cube", scale=(10.0, 0.2, 11.0), position=(0, 0.1, 0), texture=wood_tex, collider="box")
        Entity(parent=self, model="cube", scale=(10.0, 5.2, 0.35), position=(0, 2.6, -5.5), texture=wall_tex, collider="box")
        Entity(parent=self, model="cube", scale=(0.35, 5.2, 11.0), position=(-5.0, 2.6, 0), texture=wall_tex, collider="box")
        Entity(parent=self, model="cube", scale=(0.35, 5.2, 11.0), position=(5.0, 2.6, 0), texture=wall_tex, collider="box")
        Entity(parent=self, model="cube", scale=(3.8, 5.2, 0.35), position=(-3.1, 2.6, 5.5), texture=wall_tex, collider="box")
        Entity(parent=self, model="cube", scale=(3.8, 5.2, 0.35), position=(3.1, 2.6, 5.5), texture=wall_tex, collider="box")
        Entity(parent=self, model="cube", scale=(2.4, 2.5, 0.35), position=(0, 3.95, 5.5), texture=wall_tex, collider="box")

        Entity(parent=self, model="cube", scale=(10.8, 0.35, 11.8), position=(0, 5.35, 0), texture=roof_tex)
        Entity(parent=self, model="sphere", scale=(3.4, 3.2, 3.4), position=(0, 6.8, 0), texture=gold_tex)
        Entity(parent=self, model="cube", scale=(0.14, 1.1, 0.14), position=(0, 8.85, 0), texture=gold_tex)
        Entity(parent=self, model="cube", scale=(0.65, 0.14, 0.14), position=(0, 9.05, 0), texture=gold_tex)

        # Іконостас ближче до дальньої стіни
        Entity(
            parent=self,
            model="cube",
            scale=(5.6, 3.4, 0.26),
            position=(0, 1.8, -4.1),
            texture=iconostasis_tex,
            color=color.rgb(156, 102, 46),
            collider="box",
        )
        Entity(parent=self, model="quad", scale=(1.25, 2.1), position=(0, 1.25, -3.95), texture=gold_tex, double_sided=True)
        Entity(parent=self, model="quad", scale=(1.1, 1.35), position=(-1.85, 2.15, -3.95), texture=icon_mary_tex, double_sided=True)
        Entity(parent=self, model="quad", scale=(1.1, 1.35), position=(1.85, 2.15, -3.95), texture=icon_jesus_tex, double_sided=True)

        # З одного боку: образи Божої Матері та Ісуса
        Entity(
            parent=self,
            model="quad",
            scale=(1.15, 1.55),
            position=(-4.78, 2.15, -1.6),
            rotation=(0, 90, 0),
            texture=icon_mary_tex,
            double_sided=True,
        )
        Entity(
            parent=self,
            model="quad",
            scale=(1.15, 1.55),
            position=(-4.78, 2.15, 1.4),
            rotation=(0, 90, 0),
            texture=icon_jesus_tex,
            double_sided=True,
        )

        # З іншого боку: образ Бога
        Entity(
            parent=self,
            model="quad",
            scale=(1.35, 1.75),
            position=(4.78, 2.15, -0.4),
            rotation=(0, -90, 0),
            texture=icon_god_tex,
            double_sided=True,
        )

        # Купіль у правому кутку всередині церкви
        self.font_entity = ChurchFontEntity(
            position=Vec3(position.x + 3.85, position.y + 0.2, position.z - 3.65),
            event_bus=event_bus,
            player_state=player_state,
            water_tex=water_tex,
            wood_tex=wood_tex,
        )

        # Двері церкви
        self.door_entity = ChurchDoorInteractable(
            position=Vec3(position.x, position.y + 1.25, position.z + 5.5),
            inside_pos=Vec3(position.x, max(1.8, position.y + 1.8), position.z + 2.8),
            outside_pos=Vec3(position.x, max(1.8, position.y + 1.8), position.z + 7.3),
            church_ref=self,
            event_bus=event_bus,
            wood_tex=wood_tex,
        )

        # Кажани, що літають вгорі навколо церкви вночі
        self.bats: list[dict] = []
        rng = random.Random(20261210)
        for idx in range(7):
            bat_root = Entity(position=(position.x, position.y + 9.8 + rng.uniform(0.0, 2.2), position.z))
            Entity(parent=bat_root, model="sphere", scale=(0.24, 0.16, 0.36), color=color.rgb(34, 28, 36))
            left_wing = Entity(parent=bat_root, model="cube", scale=(0.55, 0.04, 0.22), position=(-0.32, 0.04, 0), color=color.rgb(26, 22, 28))
            right_wing = Entity(parent=bat_root, model="cube", scale=(0.55, 0.04, 0.22), position=(0.32, 0.04, 0), color=color.rgb(26, 22, 28))
            bat_root.enabled = False
            self.bats.append({
                "root": bat_root,
                "left_wing": left_wing,
                "right_wing": right_wing,
                "radius_x": rng.uniform(3.2, 6.8),
                "radius_z": rng.uniform(3.2, 6.8),
                "speed": rng.uniform(0.85, 1.55) * (1.0 if idx % 2 == 0 else -1.0),
                "phase": rng.uniform(0.0, math.tau),
                "base_y": position.y + 9.8 + rng.uniform(0.0, 2.2),
            })

        self._sync_day_night(force=True)
        _shift_onufrii_right_of_church_door(self, dx=3.6)

    def _detect_day_and_daytime(self) -> tuple[int, bool]:
        tm = self.time_manager
        if tm is None:
            return 0, True

        day_idx = 0
        for attr in ("day_count", "day", "days_elapsed", "current_day"):
            if hasattr(tm, attr):
                try:
                    day_idx = int(getattr(tm, attr))
                    break
                except Exception:
                    pass

        hour = None
        for h_attr in ("hour", "game_hour", "hours"):
            if hasattr(tm, h_attr):
                try:
                    hour = float(getattr(tm, h_attr))
                    break
                except Exception:
                    pass

        if hour is None:
            for t_attr in ("time_of_day", "current_time", "clock_hours", "game_seconds"):
                if hasattr(tm, t_attr):
                    try:
                        val = float(getattr(tm, t_attr))
                        hour = (val / 3600.0) % 24.0 if t_attr == "game_seconds" else val % 24.0
                        break
                    except Exception:
                        pass

        if hour is None and hasattr(tm, "is_night"):
            return day_idx, (not bool(getattr(tm, "is_night")))

        if hour is None:
            return day_idx, True

        return day_idx, (6.0 <= hour < 20.5)

    def _sync_day_night(self, force: bool = False) -> None:
        day_idx, daytime = self._detect_day_and_daytime()
        if force or self._last_day_index is None:
            self._last_day_index = day_idx
        elif day_idx != self._last_day_index:
            self._last_day_index = day_idx
            self.font_entity.reset_for_new_day()

        if force or daytime != self.is_daytime:
            self.is_daytime = daytime
            self.door_entity.set_open_state(is_open=daytime)
            for b in self.bats:
                b["root"].enabled = not daytime

    def update(self) -> None:
        _ = float(time.dt) if time.dt else 0.016
        self._sync_day_night(force=False)
        if not self.is_daytime:
            now_t = float(time.time()) if hasattr(time, "time") else 0.0
            for b in self.bats:
                ang = b["phase"] + now_t * b["speed"]
                b["root"].x = self.x + math.cos(ang) * b["radius_x"]
                b["root"].z = self.z + math.sin(ang) * b["radius_z"]
                b["root"].y = b["base_y"] + math.sin(ang * 2.2) * 0.45
                b["root"].rotation_y = -math.degrees(ang) + (0.0 if b["speed"] >= 0 else 180.0)
                flap = math.sin(now_t * 16.0 + b["phase"]) * 38.0
                b["left_wing"].rotation_z = flap
                b["right_wing"].rotation_z = -flap


def _shift_onufrii_right_of_church_door(root_obj=None, dx: float = 3.6) -> None:
    """Зміщує сутність Онуфрія вправо відносно церковних дверей, щоб не заважав проходу."""
    try:
        from ursina import scene, Vec3
        from src.entities.church_complex import ChurchComplexEntity

        church_pos = None
        for ent in getattr(scene, "entities", []):
            if isinstance(ent, ChurchComplexEntity):
                church_pos = ent.position
                break
        if church_pos is None:
            church_pos = Vec3(0, 0, -28)

        target_pos = Vec3(church_pos.x + dx, church_pos.y, church_pos.z + 5.5)
        keywords = ("онуфр", "onufri", "priest", "священ")

        for ent in getattr(scene, "entities", []):
            name_l = str(getattr(ent, "name", "")).lower()
            label_l = str(getattr(ent, "display_name", "")).lower()
            role_l = str(getattr(ent, "role", "")).lower()
            if any(k in name_l or k in label_l or k in role_l for k in keywords):
                ent.position = Vec3(target_pos.x, ent.y, target_pos.z)
                if hasattr(ent, "home_position"):
                    ent.home_position = Vec3(target_pos.x, ent.y, target_pos.z)
                if hasattr(ent, "anchor_pos"):
                    ent.anchor_pos = Vec3(target_pos.x, ent.y, target_pos.z)
    except Exception:
        pass
