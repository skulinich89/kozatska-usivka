import math
import random
from ursina import Entity, Vec3, Text, distance
from src.graphics.texture_factory import TextureFactory
from src.core.interfaces import IInteractable
from src.core.event_bus import EventBus
from src.systems.sound_effects import SoundEffectsManager
from src.graphics.mesh_builders import HumanoidBuilder, NpcAppearanceConfig, CowBuilder, WolfBuilder, ChickenBuilder, ChickBuilder
from src.entities.environment import CowManureEntity, CoopDirtEntity, ChickenEggEntity


class NpcEntity(IInteractable):
    def __init__(self, name: str, role: str, position: Vec3, appearance: NpcAppearanceConfig, event_bus: EventBus):
        self.name = name
        self.role = role
        self.event_bus = event_bus

        builder = HumanoidBuilder(position=position, config=appearance)
        self.entity, self.limbs = (
            builder.build_legs()
            .build_torso()
            .build_arms()
            .build_head()
            .get_result()
        )
        Text(
            parent=self.entity,
            text=f"{name}\n({role})",
            position=(0, 2.38, 0),
            origin=(0, 0),
            scale=4.5,
            billboard=True,
        )
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._anim_phase = hash(name) % 10

        _replace_square_npc_with_smooth(self, appearance)

    def update(self, dt: float):
        self._anim_phase += dt * 2.2
        swing = math.sin(self._anim_phase) * 8.0
        self.limbs["left_arm"].rotation_x = swing
        self.limbs["right_arm"].rotation_x = -swing

    def get_prompt(self) -> str:
        return f"[E] Поговорити з {self.name} ({self.role})"

    def interact(self, player) -> None:
        self.event_bus.publish("NPC_TALKED", self)


class ChickEntity(IInteractable):
    """Курча (ціпля), яке вилупилося з незібраного яйця і через 10-15 ігрових хвилин виростає в дорослу курку."""

    def __init__(self, position: Vec3, event_bus: EventBus):
        self.event_bus = event_bus
        self.entity = ChickBuilder(position).build()
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._home = Vec3(position)
        self._angle = random.uniform(0, 6.28)
        self.grow_timer = random.uniform(10 * 60, 15 * 60)

    def update(self, dt: float, game_dt: float):
        if not self.entity.enabled:
            return
        self._angle += dt * 1.8
        nx = max(-13.1, min(-2.9, self._home.x + math.cos(self._angle) * 2.0))
        nz = max(10.6, min(20.6, self._home.z + math.sin(self._angle) * 2.0))
        self.entity.look_at(Vec3(nx, 0, nz))
        self.entity.position = Vec3(nx, 0, nz)

        self.grow_timer -= game_dt
        if self.grow_timer <= 0:
            grow_pos = Vec3(self.entity.x, 0, self.entity.z)
            self.entity.enabled = False
            self.event_bus.publish("CHICK_GREW_UP", grow_pos)

    def get_prompt(self) -> str:
        mins_left = max(1, int(self.grow_timer / 60))
        return f"Маленьке курча (стане дорослою куркою через ~{mins_left} ігр. хв)"

    def interact(self, player) -> None:
        mins_left = max(1, int(self.grow_timer / 60))
        self.event_bus.publish("NOTIFY", f"Це ще маленьке курча! Виросте в курку через ~{mins_left} ігр. хв.")


class ChickenEntity(IInteractable):
    """Доросла курка: несе яйця та утворює послід раз на 5-10 хвилин ігрового часу."""

    def __init__(
        self,
        position: Vec3,
        feather_rgba: tuple[int, int, int, int],
        event_bus: EventBus,
        eggs_list: list | None = None,
        dirt_list: list | None = None,
    ):
        self.event_bus = event_bus
        self.eggs_list = eggs_list if eggs_list is not None else []
        self.dirt_list = dirt_list if dirt_list is not None else []
        self.entity = ChickenBuilder(position, feather_rgba).build()
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._home = Vec3(position)
        self._angle = random.uniform(0, 6.28)
        # Частота появи яєць та посліду збільшена у 2 рази порівняно з v15 (50 - 87.5 ігр. хв для яєць, 55 - 95 ігр. хв для посліду)
        self._egg_timer = random.uniform(50 * 60, 87.5 * 60)
        self._dirt_timer = random.uniform(55 * 60, 95 * 60)

    def update(self, dt: float, game_dt: float):
        if not self.entity.enabled:
            return
        self._angle += dt * 1.1
        nx = max(-13.1, min(-2.9, self._home.x + math.cos(self._angle) * 2.3))
        nz = max(10.6, min(20.6, self._home.z + math.sin(self._angle) * 2.3))
        self.entity.look_at(Vec3(nx, 0, nz))
        self.entity.position = Vec3(nx, 0, nz)

        # Коли яєць у загоні більше 15 (> 15), нові кури вже не несуть
        self._egg_timer -= game_dt
        if self._egg_timer <= 0:
            self._egg_timer = random.uniform(50 * 60, 87.5 * 60)
            active_eggs = [e for e in self.eggs_list if e.enabled]
            if len(active_eggs) <= 15:
                egg_pos = Vec3(
                    self.entity.x + random.uniform(-0.55, 0.55),
                    0,
                    self.entity.z + random.uniform(-0.55, 0.55),
                )
                self.eggs_list.append(ChickenEggEntity(egg_pos, self.event_bus))

        # Коли посліду більше 20 (> 20), новий послід вже не з'являється
        self._dirt_timer -= game_dt
        if self._dirt_timer <= 0:
            self._dirt_timer = random.uniform(55 * 60, 95 * 60)
            active_dirt = [d for d in self.dirt_list if d.enabled]
            if len(active_dirt) <= 20:
                dirt_pos = Vec3(
                    self.entity.x + random.uniform(-0.65, 0.65),
                    0,
                    self.entity.z + random.uniform(-0.65, 0.65),
                )
                self.dirt_list.append(CoopDirtEntity(dirt_pos, self.event_bus))

    def get_prompt(self) -> str:
        return "[E] Зарізати курку та обпатрати пір'я"

    def interact(self, player) -> None:
        self.entity.enabled = False
        self.event_bus.publish("ITEM_COLLECTED", "feathers")
        self.event_bus.publish("RESOURCE_GAINED", ("feathers", 2))
        self.event_bus.publish("RESOURCE_GAINED", ("chicken_meat", 1))
        self.event_bus.publish("NOTIFY", "Курку зарізано та обпатрано (+2 пір'я, +1 курятина)!")


class CowEntity(IInteractable):
    """
    Корова на фермі: доїти можна лише з відром у руці та не частіше ніж раз на 300 секунд.
    """

    MILK_COOLDOWN_SECONDS = 300.0  # 300 секунд

    def __init__(self, position: Vec3, event_bus: EventBus, manure_list: list, player_state):
        self.event_bus = event_bus
        self.manure_list = manure_list
        self.player_state = player_state
        self.entity, self.head_pivot, self.tail_pivot = CowBuilder(position).build()
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._phase = random.uniform(0, 6.28)
        self._manure_timer = random.uniform(18.0, 32.0)
        self.milk_cooldown = 0.0

    def update(self, dt: float):
        self._phase += dt * 1.4
        self.head_pivot.rotation_x = math.sin(self._phase) * 14.0
        self.tail_pivot.rotation_z = math.sin(self._phase * 2.3) * 18.0
        if self.milk_cooldown > 0:
            self.milk_cooldown = max(0.0, self.milk_cooldown - dt)

        self._manure_timer -= dt
        if self._manure_timer <= 0:
            self._manure_timer = random.uniform(35.0, 55.0)
            active_piles = [m for m in self.manure_list if m.enabled]
            if len(active_piles) < 10:
                drop_pos = Vec3(
                    self.entity.x + random.uniform(-1.1, 1.1),
                    0,
                    self.entity.z - 1.1 + random.uniform(-0.5, 0.5),
                )
                self.manure_list.append(CowManureEntity(drop_pos, self.event_bus, self.player_state))

    def get_prompt(self) -> str:
        if self.milk_cooldown > 0:
            return f"Корова відпочиває після доїння (можна подоїти через {int(self.milk_cooldown)} сек)"
        if not self.player_state.is_holding_bucket:
            return "Візьміть у руку Відро (коліщатко миші), щоб подоїти корову"
        return "[E] Подоїти корову у відро"

    def interact(self, player) -> None:
        if self.milk_cooldown > 0:
            self.event_bus.publish("NOTIFY", f"Цю корову вже подоїли! Зачекайте ще {int(self.milk_cooldown)} сек.")
            return
        if not self.player_state.is_holding_bucket:
            self.event_bus.publish("NOTIFY", "Щоб подоїти корову, оберіть Відро дубове коване коліщатком миші!")
            return
        self.milk_cooldown = self.MILK_COOLDOWN_SECONDS
        SoundEffectsManager.play_cow_moo()
        self.event_bus.publish("ITEM_COLLECTED", "cow_milked")
        self.event_bus.publish("RESOURCE_GAINED", ("milk", 1))
        self.event_bus.publish("NOTIFY", "Ви подоїли корову (+1 Свіже молоко)! Можна злити в бочку поруч.")


class WolfEntity(IInteractable):
    """
    Лісовий вовк у далекому лісі (~30 хат від села).
    Сам переслідує та атакує гравця, коли той підходить на відстань 2 хат (~9.5 метрів)!
    """

    AGGRO_RADIUS = 9.5  # ~2 хати
    ATTACK_RANGE = 2.4

    def __init__(self, position: Vec3, event_bus: EventBus):
        self.event_bus = event_bus
        self.entity, self.legs = WolfBuilder(position).build()
        self.label = Text(parent=self.entity, text="Вовк [60 HP]", position=(0, 1.45, 0), origin=(0, 0), scale=4.0, billboard=True)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._home = Vec3(position)
        self._angle = random.uniform(0, 6.28)
        self.hp = 60
        self._attack_cooldown = 0.0
        self._has_howled = False

    def update(self, dt: float, player_pos: Vec3):
        if not self.entity.enabled:
            return
        if self._attack_cooldown > 0:
            self._attack_cooldown -= dt

        flat_player = Vec3(player_pos.x, 0, player_pos.z)
        dist = distance(self.entity.position, flat_player)

        if dist <= self.AGGRO_RADIUS:
            if not self._has_howled:
                self._has_howled = True
                SoundEffectsManager.play_wolf_howl()
            # Агресія: вовк біжить до гравця й атакує
            self.entity.look_at(flat_player)
            if dist > self.ATTACK_RANGE:
                move_dir = (flat_player - self.entity.position).normalized()
                self.entity.position += move_dir * dt * 4.4
            elif self._attack_cooldown <= 0:
                self._attack_cooldown = 1.6
                SoundEffectsManager.play_wolf_bite()
                self.event_bus.publish("PLAYER_ATTACKED", ("Вовк", 12))
            swing = math.sin(self._angle * 16.0) * 28.0
            self._angle += dt * 1.5
        else:
            self._has_howled = False
            # Спокійне патрулювання лісу
            self._angle += dt * 0.65
            nx = self._home.x + math.cos(self._angle) * 4.0
            nz = self._home.z + math.sin(self._angle) * 4.0
            self.entity.look_at(Vec3(nx, 0, nz))
            self.entity.position = Vec3(nx, 0, nz)
            swing = math.sin(self._angle * 8.0) * 18.0

        for idx, leg in enumerate(self.legs):
            leg.rotation_x = swing if idx % 2 == 0 else -swing

    def get_prompt(self) -> str:
        return f"[E] Атакувати вовка ({self.hp} HP)"

    def take_hit(self, damage: int):
        self.hp -= damage
        if self.hp <= 0:
            self.entity.enabled = False
            self.event_bus.publish("ITEM_COLLECTED", "wolf_hunted")
            self.event_bus.publish("RESOURCE_GAINED", ("wolf_pelt", 1))
            self.event_bus.publish("NOTIFY", "Ви здолали вовка (+1 шкура вовка)!")
        else:
            self.label.text = f"Вовк [{self.hp} HP]"
            self.event_bus.publish("NOTIFY", f"Ви вдарили вовка на {damage} урону! Залишилось {self.hp} HP.")

    def interact(self, player) -> None:
        self.event_bus.publish("PLAYER_STRIKE", self)


class BanditEntity(IInteractable):
    """
    Лісовий розбійник у розширеному лісі.
    Агресивно атакує гравця при наближенні на відстань 2 хат (~9.5 метрів)
    та відновлюється орієнтовно кожні 180-300 секунд після перемоги.
    """

    AGGRO_RADIUS = 9.5  # ~2 хати
    ATTACK_RANGE = 2.5

    def __init__(self, position: Vec3, appearance: NpcAppearanceConfig, event_bus: EventBus):
        self.event_bus = event_bus
        builder = HumanoidBuilder(position=position, config=appearance)
        self.entity, self.limbs = builder.build_legs().build_torso().build_arms().build_head().get_result()
        self.label = Text(parent=self.entity, text="Розбійник [85 HP]", position=(0, 2.35, 0), origin=(0, 0), scale=4.5, billboard=True)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._home = Vec3(position)
        self._angle = random.uniform(0, 6.28)
        self.hp = 85
        self._attack_cooldown = 0.0
        self._respawn_timer = 0.0
        self._noticed_player = False
        self._step_sfx_timer = 0.0

    def update(self, dt: float, player_pos: Vec3):
        if not self.entity.enabled:
            if self._respawn_timer > 0:
                self._respawn_timer -= dt
                if self._respawn_timer <= 0:
                    self.hp = 85
                    self.label.text = "Розбійник [85 HP]"
                    self.entity.position = Vec3(self._home)
                    self.entity.enabled = True
                    self.event_bus.publish("NOTIFY", "У лісі знову з'явився розбійник!")
            return
        if self._attack_cooldown > 0:
            self._attack_cooldown -= dt

        flat_player = Vec3(player_pos.x, 0, player_pos.z)
        dist = distance(self.entity.position, flat_player)

        if dist <= self.AGGRO_RADIUS:
            if not self._noticed_player:
                self._noticed_player = True
                self._step_sfx_timer = 1.2
                SoundEffectsManager.play_bandit_approaching_steps()
            elif self._step_sfx_timer > 0:
                self._step_sfx_timer -= dt
                if self._step_sfx_timer <= 0 and dist > self.ATTACK_RANGE:
                    self._step_sfx_timer = 1.6
                    SoundEffectsManager.play_bandit_approaching_steps()
            self.entity.look_at(flat_player)
            if dist > self.ATTACK_RANGE:
                move_dir = (flat_player - self.entity.position).normalized()
                self.entity.position += move_dir * dt * 3.8
            elif self._attack_cooldown <= 0:
                self._attack_cooldown = 1.8
                SoundEffectsManager.play_bandit_face_punch()
                self.event_bus.publish("PLAYER_ATTACKED", ("Розбійник", 16))
            self._angle += dt * 1.4
            swing = math.sin(self._angle * 12.0) * 24.0
        else:
            self._noticed_player = False
            self._angle += dt * 0.55
            nx = self._home.x + math.cos(self._angle) * 3.5
            nz = self._home.z + math.sin(self._angle) * 3.5
            self.entity.look_at(Vec3(nx, 0, nz))
            self.entity.position = Vec3(nx, 0, nz)
            swing = math.sin(self._angle * 6.0) * 16.0

        self.limbs["left_arm"].rotation_x = swing
        self.limbs["right_arm"].rotation_x = -swing

    def get_prompt(self) -> str:
        return f"[E] Битися з розбійником ({self.hp} HP)"

    def take_hit(self, damage: int):
        self.hp -= damage
        if self.hp <= 0:
            self.entity.enabled = False
            self._respawn_timer = random.uniform(180.0, 300.0)
            self.event_bus.publish("ITEM_COLLECTED", "bandit_defeated")
            self.event_bus.publish("BONUS_TALERS", 20)
            self.event_bus.publish("NOTIFY", "Ви перемогли розбійника (+20 талярів трофеїв)!")
        else:
            self.label.text = f"Розбійник [{self.hp} HP]"
            self.event_bus.publish("NOTIFY", f"Удар по розбійнику (-{damage} HP)! Залишилось {self.hp} HP.")

    def interact(self, player) -> None:
        self.event_bus.publish("PLAYER_STRIKE", self)


class HareEntity(IInteractable):
    """Лісовий заєць: швидка мисливська здобич у розширеному лісі."""

    def __init__(self, position: Vec3, event_bus: EventBus):
        self.event_bus = event_bus
        fur_tex = TextureFactory.create_solid_texture((156, 134, 108, 255), noise=12)
        ear_tex = TextureFactory.create_solid_texture((122, 98, 76, 255), noise=8)
        self.entity = Entity(position=position)
        Entity(parent=self.entity, model="sphere", scale=(0.36, 0.34, 0.56), position=(0, 0.24, 0), texture=fur_tex)
        Entity(parent=self.entity, model="sphere", scale=(0.24, 0.24, 0.28), position=(0, 0.38, 0.26), texture=fur_tex)
        Entity(parent=self.entity, model="cube", scale=(0.06, 0.26, 0.08), position=(-0.07, 0.56, 0.24), rotation=(-12, 0, 0), texture=ear_tex)
        Entity(parent=self.entity, model="cube", scale=(0.06, 0.26, 0.08), position=(0.07, 0.56, 0.24), rotation=(-12, 0, 0), texture=ear_tex)
        self.label = Text(parent=self.entity, text="Заєць [25 HP]", position=(0, 0.95, 0), origin=(0, 0), scale=3.5, billboard=True)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._home = Vec3(position)
        self._angle = random.uniform(0, 6.28)
        self.hp = 25

    def update(self, dt: float, player_pos: Vec3):
        if not self.entity.enabled:
            return
        self._angle += dt * 1.35
        nx = self._home.x + math.cos(self._angle) * 5.5
        nz = self._home.z + math.sin(self._angle) * 5.5
        self.entity.look_at(Vec3(nx, 0, nz))
        self.entity.position = Vec3(nx, 0, nz)

    def get_prompt(self) -> str:
        return f"[E] або [ЛКМ] Полювати на зайця ({self.hp} HP)"

    def take_hit(self, damage: int):
        self.hp -= damage
        if self.hp <= 0:
            self.entity.enabled = False
            self.event_bus.publish("RESOURCE_GAINED", ("hare_pelt", 1))
            self.event_bus.publish("SKILL_XP", ("hunting", 12.0))
            self.event_bus.publish("NOTIFY", "Ви вполювали зайця (+1 Шкурка зайця, +12 Полювання)!")
        else:
            self.label.text = f"Заєць [{self.hp} HP]"

    def interact(self, player) -> None:
        self.event_bus.publish("PLAYER_STRIKE", self)


class FoxEntity(IInteractable):
    """Руда лисиця у розширеному лісі: не нападає на персонажа та тримається осторонь, як і заєць."""

    SHY_RADIUS = 10.5

    def __init__(self, position: Vec3, event_bus: EventBus):
        self.event_bus = event_bus
        fox_tex = TextureFactory.create_solid_texture((208, 92, 34, 255), noise=14)
        tail_tex = TextureFactory.create_solid_texture((238, 232, 222, 255), noise=6)
        self.entity = Entity(position=position)
        Entity(parent=self.entity, model="cube", scale=(0.40, 0.42, 0.92), position=(0, 0.46, 0), texture=fox_tex)
        Entity(parent=self.entity, model="cube", scale=(0.30, 0.28, 0.34), position=(0, 0.62, 0.52), texture=fox_tex)
        Entity(parent=self.entity, model="cube", scale=(0.16, 0.16, 0.55), position=(0, 0.48, -0.62), rotation=(22, 0, 0), texture=tail_tex)
        self.label = Text(parent=self.entity, text="Лисиця [40 HP]", position=(0, 1.25, 0), origin=(0, 0), scale=3.8, billboard=True)
        self.entity.collider = "box"
        self.entity.interactable_ref = self
        self._home = Vec3(position)
        self._angle = random.uniform(0, 6.28)
        self.hp = 40

    def update(self, dt: float, player_pos: Vec3):
        if not self.entity.enabled:
            return
        flat_p = Vec3(player_pos.x, 0, player_pos.z)
        flat_self = Vec3(self.entity.x, 0, self.entity.z)
        dist = distance(flat_self, flat_p)
        if dist < self.SHY_RADIUS:
            away_vec = flat_self - flat_p
            if away_vec.length() > 0.01:
                away_dir = away_vec.normalized()
                target = flat_self + away_dir * 3.0
                self.entity.look_at(Vec3(target.x, self.entity.y, target.z))
                self.entity.position += away_dir * dt * 5.2
        else:
            self._angle += dt * 0.85
            nx = self._home.x + math.cos(self._angle) * 5.0
            nz = self._home.z + math.sin(self._angle) * 5.0
            self.entity.look_at(Vec3(nx, self.entity.y, nz))
            self.entity.position = Vec3(nx, self.entity.y, nz)

    def get_prompt(self) -> str:
        return f"[E] або [ЛКМ] Полювати на лисицю ({self.hp} HP)"

    def take_hit(self, damage: int):
        SoundEffectsManager.play_fox_yelp()
        self.hp -= damage
        if self.hp <= 0:
            self.entity.enabled = False
            self.event_bus.publish("RESOURCE_GAINED", ("fox_pelt", 1))
            self.event_bus.publish("SKILL_XP", ("hunting", 16.0))
            self.event_bus.publish("NOTIFY", "Ви вполювали лисицю (+1 Хутро лисиці, +16 Полювання)!")
        else:
            self.label.text = f"Лисиця [{self.hp} HP]"

    def interact(self, player) -> None:
        self.event_bus.publish("PLAYER_STRIKE", self)


def _build_humanlike_npc_rig(root_entity, cfg, head_pos, torso_pos, left_arm_pos, right_arm_pos, left_leg_pos, right_leg_pos, textures_dict):
    """Додає анатомічні деталі (шия, плечі, риси обличчя, волосся/головний убір, пояс, чоботи) поверх базового ригу."""
    try:
        from ursina import Entity, color
        b_scale = float(getattr(cfg, "body_scale", 1.0) or 1.0)
        is_robe = bool(getattr(cfg, "is_long_robe", False))
        archetype = getattr(cfg, "face_archetype", "")
        hat_style = getattr(cfg, "hat_style", "")

        skin_col = color.rgba(*getattr(cfg, "skin_rgba", (210, 165, 128, 255)))
        sleeve_col = color.rgba(*getattr(cfg, "sleeve_rgba", (140, 120, 95, 255)))
        boot_col = color.rgba(*getattr(cfg, "boot_rgba", (48, 32, 22, 255)))
        hat_col = color.rgba(*getattr(cfg, "hat_rgba", (60, 45, 35, 255)))

        # Шия між тулубом і головою
        Entity(
            parent=root_entity,
            model="cube",
            scale=(0.20 * b_scale, 0.16 * b_scale, 0.20 * b_scale),
            position=(head_pos.x, head_pos.y - 0.24 * b_scale, head_pos.z),
            color=skin_col,
        )

        # Плечовий пояс і пояс на талії
        Entity(
            parent=root_entity,
            model="cube",
            scale=(0.68 * b_scale, 0.14 * b_scale, 0.34 * b_scale),
            position=(torso_pos.x, torso_pos.y + 0.30 * b_scale, torso_pos.z),
            color=sleeve_col,
        )
        belt_color = color.rgba(88, 54, 26, 255) if not is_robe else color.rgba(52, 46, 42, 255)
        Entity(
            parent=root_entity,
            model="cube",
            scale=(0.56 * b_scale, 0.08 * b_scale, 0.32 * b_scale),
            position=(torso_pos.x, torso_pos.y - 0.18 * b_scale, torso_pos.z),
            color=belt_color,
        )

        # Округліша форма голови + ніс і брови/борода залежно від типажу
        Entity(
            parent=root_entity,
            model="sphere",
            scale=(0.38 * b_scale, 0.42 * b_scale, 0.38 * b_scale),
            position=(head_pos.x, head_pos.y + 0.02 * b_scale, head_pos.z),
            color=skin_col,
        )
        Entity(
            parent=root_entity,
            model="cube",
            scale=(0.06 * b_scale, 0.08 * b_scale, 0.08 * b_scale),
            position=(head_pos.x, head_pos.y - 0.01 * b_scale, head_pos.z - 0.20 * b_scale),
            color=skin_col,
        )
        brow_col = color.rgba(46, 32, 22, 255) if archetype != "lord" else color.rgba(165, 155, 140, 255)
        Entity(
            parent=root_entity,
            model="cube",
            scale=(0.24 * b_scale, 0.03 * b_scale, 0.03 * b_scale),
            position=(head_pos.x, head_pos.y + 0.08 * b_scale, head_pos.z - 0.19 * b_scale),
            color=brow_col,
        )

        if archetype in ("dark_beard", "hagrid_forester", "priest"):
            beard_h = 0.28 if archetype == "hagrid_forester" else 0.16
            beard_w = 0.34 if archetype == "hagrid_forester" else 0.24
            beard_col = color.rgba(42, 28, 18, 255) if archetype != "priest" else color.rgba(140, 130, 120, 255)
            Entity(
                parent=root_entity,
                model="sphere",
                scale=(beard_w * b_scale, beard_h * b_scale, 0.20 * b_scale),
                position=(head_pos.x, head_pos.y - (0.12 + beard_h * 0.25) * b_scale, head_pos.z - 0.12 * b_scale),
                color=beard_col,
            )

        if hat_style == "hagrid_mane":
            Entity(
                parent=root_entity,
                model="sphere",
                scale=(0.56 * b_scale, 0.54 * b_scale, 0.50 * b_scale),
                position=(head_pos.x, head_pos.y + 0.06 * b_scale, head_pos.z + 0.04 * b_scale),
                color=hat_col,
            )
        elif hat_style == "straw_bryl":
            Entity(
                parent=root_entity,
                model="sphere",
                scale=(0.76 * b_scale, 0.04 * b_scale, 0.76 * b_scale),
                position=(head_pos.x, head_pos.y + 0.20 * b_scale, head_pos.z),
                color=hat_col,
            )

        # Чоботи внизу ніг та кисті на кінцях рук
        for leg_p in (left_leg_pos, right_leg_pos):
            Entity(
                parent=root_entity,
                model="cube",
                scale=(0.21 * b_scale, 0.22 * b_scale, 0.28 * b_scale),
                position=(leg_p.x, 0.11 * b_scale, leg_p.z - 0.03 * b_scale),
                color=boot_col,
            )
        for arm_p in (left_arm_pos, right_arm_pos):
            Entity(
                parent=root_entity,
                model="sphere",
                scale=(0.14 * b_scale, 0.14 * b_scale, 0.14 * b_scale),
                position=(arm_p.x, arm_p.y - 0.34 * b_scale, arm_p.z),
                color=skin_col,
            )
    except Exception:
        pass


def _sculpt_smooth_human_body(npc_obj, cfg) -> None:
    """Робить обличчя та тіло NPC плавнішими, зменшуючи квадратні кубічні блоки ригу."""
    try:
        from ursina import Entity, color, Vec3

        root = getattr(npc_obj, "entity", None)
        if root is None:
            return

        b_scale = float(getattr(cfg, "body_scale", 1.0) or 1.0)
        is_robe = bool(getattr(cfg, "is_long_robe", False))
        archetype = str(getattr(cfg, "face_archetype", "") or "")
        hat_style = str(getattr(cfg, "hat_style", "") or "")

        skin_rgba = getattr(cfg, "skin_rgba", (214, 168, 130, 255))
        sleeve_rgba = getattr(cfg, "sleeve_rgba", (145, 120, 92, 255))
        pants_rgba = getattr(cfg, "pants_rgba", (62, 58, 54, 255))
        boot_rgba = getattr(cfg, "boot_rgba", (46, 30, 20, 255))
        hat_rgba = getattr(cfg, "hat_rgba", (58, 42, 32, 255))

        skin_col = color.rgba(*skin_rgba)
        sleeve_col = color.rgba(*sleeve_rgba)
        pants_col = color.rgba(*pants_rgba)
        boot_col = color.rgba(*boot_rgba)
        hat_col = color.rgba(*hat_rgba)

        # Ховаємо або максимально звужуємо стандартні квадратні частини, якщо вони створені як Entity
        for part_name in ("head", "torso", "left_arm", "right_arm", "left_leg", "right_leg"):
            part = getattr(npc_obj, part_name, None)
            if isinstance(part, Entity) and part is not root:
                part.enabled = False

        # Плавний контейнер для анатомічної фігури
        body_np = Entity(parent=root, name="smooth_human_rig")

        # 1. Ноги: плавні стегна та гомілки замість квадратних брусків
        leg_h = 0.78 * b_scale
        for side_sign, tag in ((-1.0, "l"), (1.0, "r")):
            x_off = side_sign * 0.16 * b_scale
            # Стегно (округла форма)
            Entity(
                parent=body_np,
                name=f"thigh_{tag}",
                model="sphere",
                scale=(0.21 * b_scale, 0.44 * b_scale, 0.23 * b_scale),
                position=(x_off, leg_h * 0.72, 0.0),
                color=pants_col,
            )
            # Гомілка (трохи тонша і плавна)
            Entity(
                parent=body_np,
                name=f"shin_{tag}",
                model="sphere",
                scale=(0.17 * b_scale, 0.42 * b_scale, 0.17 * b_scale),
                position=(x_off, leg_h * 0.36, 0.0),
                color=boot_col if is_robe else pants_col,
            )
            # Чобіт із заокругленим носком
            Entity(
                parent=body_np,
                name=f"boot_{tag}",
                model="sphere",
                scale=(0.18 * b_scale, 0.15 * b_scale, 0.27 * b_scale),
                position=(x_off, 0.08 * b_scale, -0.04 * b_scale),
                color=boot_col,
            )

        # 2. Торс: звужена талія, ширші груди/плечі та плавний силует
        waist_y = (leg_h + 0.14) * b_scale
        chest_y = (leg_h + 0.56) * b_scale
        shoulder_y = (leg_h + 0.78) * b_scale

        # Таз / пояс
        Entity(
            parent=body_np,
            model="sphere",
            scale=(0.48 * b_scale, 0.26 * b_scale, 0.30 * b_scale),
            position=(0.0, waist_y, 0.0),
            color=pants_col if not is_robe else sleeve_col,
        )
        # Основний корпус / груди
        Entity(
            parent=body_np,
            model="sphere",
            scale=(0.58 * b_scale, 0.56 * b_scale, 0.34 * b_scale),
            position=(0.0, chest_y, 0.0),
            color=sleeve_col,
        )
        # Якщо довгий одяг (свита, ряса, кожух) — плавна нижня пола
        if is_robe:
            Entity(
                parent=body_np,
                model="sphere",
                scale=(0.64 * b_scale, 0.68 * b_scale, 0.42 * b_scale),
                position=(0.0, (leg_h * 0.62) * b_scale, 0.0),
                color=sleeve_col,
            )

        # Плавна лінія плечей
        for side_sign in (-1.0, 1.0):
            Entity(
                parent=body_np,
                model="sphere",
                scale=(0.24 * b_scale, 0.20 * b_scale, 0.24 * b_scale),
                position=(side_sign * 0.28 * b_scale, shoulder_y, 0.0),
                color=sleeve_col,
            )

        # Шия
        neck_y = (leg_h + 0.96) * b_scale
        Entity(
            parent=body_np,
            model="sphere",
            scale=(0.17 * b_scale, 0.16 * b_scale, 0.17 * b_scale),
            position=(0.0, neck_y, 0.0),
            color=skin_col,
        )

        # 3. Руки: плавні плечі, передпліччя та кисті
        for side_sign in (-1.0, 1.0):
            ax = side_sign * 0.36 * b_scale
            Entity(
                parent=body_np,
                model="sphere",
                scale=(0.16 * b_scale, 0.34 * b_scale, 0.16 * b_scale),
                position=(ax, (leg_h + 0.54) * b_scale, 0.0),
                color=sleeve_col,
            )
            Entity(
                parent=body_np,
                model="sphere",
                scale=(0.14 * b_scale, 0.30 * b_scale, 0.14 * b_scale),
                position=(ax * 1.04, (leg_h + 0.24) * b_scale, -0.02 * b_scale),
                color=skin_col if not is_robe else sleeve_col,
            )
            Entity(
                parent=body_np,
                model="sphere",
                scale=(0.12 * b_scale, 0.13 * b_scale, 0.13 * b_scale),
                position=(ax * 1.05, (leg_h + 0.05) * b_scale, -0.03 * b_scale),
                color=skin_col,
            )

        # 4. Голова та плавні риси обличчя (без квадратної голови й гострих граней)
        head_y = (leg_h + 1.24) * b_scale
        face_np = Entity(parent=body_np, name="smooth_face", position=(0.0, head_y, 0.0))

        # Овальна голова (витягнута по вертикалі)
        Entity(
            parent=face_np,
            model="sphere",
            scale=(0.36 * b_scale, 0.46 * b_scale, 0.38 * b_scale),
            position=(0.0, 0.0, 0.0),
            color=skin_col,
        )
        # Легкі щоки / підборіддя для м'якшого контуру обличчя
        Entity(
            parent=face_np,
            model="sphere",
            scale=(0.28 * b_scale, 0.20 * b_scale, 0.26 * b_scale),
            position=(0.0, -0.10 * b_scale, -0.05 * b_scale),
            color=skin_col,
        )
        # Округлий ніс
        Entity(
            parent=face_np,
            model="sphere",
            scale=(0.07 * b_scale, 0.08 * b_scale, 0.10 * b_scale),
            position=(0.0, -0.01 * b_scale, -0.19 * b_scale),
            color=skin_col,
        )
        # Очі (дві невеликі темні сфери)
        eye_col = color.rgba(28, 24, 22, 255)
        for ex in (-0.09 * b_scale, 0.09 * b_scale):
            Entity(
                parent=face_np,
                model="sphere",
                scale=(0.05 * b_scale, 0.05 * b_scale, 0.04 * b_scale),
                position=(ex, 0.04 * b_scale, -0.17 * b_scale),
                color=eye_col,
            )

        # Брови та вуса/борода за типажем
        hair_dark = color.rgba(48, 32, 20, 255) if archetype != "lord" else color.rgba(155, 145, 130, 255)
        for bx in (-0.09 * b_scale, 0.09 * b_scale):
            Entity(
                parent=face_np,
                model="sphere",
                scale=(0.08 * b_scale, 0.025 * b_scale, 0.03 * b_scale),
                position=(bx, 0.09 * b_scale, -0.175 * b_scale),
                color=hair_dark,
            )

        if archetype in ("tall_smile", "dark_beard", "priest", "bandit"):
            # Плавні вуса
            for mx in (-0.055 * b_scale, 0.055 * b_scale):
                Entity(
                    parent=face_np,
                    model="sphere",
                    scale=(0.08 * b_scale, 0.035 * b_scale, 0.05 * b_scale),
                    position=(mx, -0.065 * b_scale, -0.18 * b_scale),
                    color=hair_dark,
                )

        if archetype in ("dark_beard", "hagrid_forester", "priest"):
            beard_scale_y = 0.34 if archetype == "hagrid_forester" else 0.22
            beard_scale_xz = 0.38 if archetype == "hagrid_forester" else 0.28
            Entity(
                parent=face_np,
                model="sphere",
                scale=(beard_scale_xz * b_scale, beard_scale_y * b_scale, 0.26 * b_scale),
                position=(0.0, -0.17 * b_scale, -0.11 * b_scale),
                color=hair_dark,
            )

        # Головний убір або зачіска
        if hat_style == "hagrid_mane":
            Entity(
                parent=face_np,
                model="sphere",
                scale=(0.54 * b_scale, 0.56 * b_scale, 0.50 * b_scale),
                position=(0.0, 0.05 * b_scale, 0.04 * b_scale),
                color=hat_col,
            )
        elif hat_style == "straw_bryl":
            Entity(
                parent=face_np,
                model="sphere",
                scale=(0.78 * b_scale, 0.03 * b_scale, 0.78 * b_scale),
                position=(0.0, 0.16 * b_scale, 0.0),
                color=hat_col,
            )
            Entity(
                parent=face_np,
                model="sphere",
                scale=(0.36 * b_scale, 0.18 * b_scale, 0.36 * b_scale),
                position=(0.0, 0.21 * b_scale, 0.0),
                color=hat_col,
            )
        elif hat_style == "kerchief":
            Entity(
                parent=face_np,
                model="sphere",
                scale=(0.43 * b_scale, 0.44 * b_scale, 0.44 * b_scale),
                position=(0.0, 0.04 * b_scale, 0.02 * b_scale),
                color=hat_col,
            )
        else:
            Entity(
                parent=face_np,
                model="sphere",
                scale=(0.39 * b_scale, 0.22 * b_scale, 0.40 * b_scale),
                position=(0.0, 0.15 * b_scale, 0.0),
                color=hat_col,
            )

        npc_obj._smooth_body_np = body_np
    except Exception:
        pass


def _rgb255(rgb_tuple):
    from ursina import color
    if not rgb_tuple or len(rgb_tuple) < 3:
        return color.rgb(0.84, 0.68, 0.54)
    r, g, b = float(rgb_tuple[0]), float(rgb_tuple[1]), float(rgb_tuple[2])
    if max(r, g, b) > 1.0:
        return color.rgb(r / 255.0, g / 255.0, b / 255.0)
    return color.rgb(r, g, b)


def _replace_square_npc_with_smooth(npc_obj, cfg) -> None:
    """Відновлює цілісний силует NPC без зайвих 'кульок/еліпсоїдів' на тілі та обличчі."""
    try:
        from ursina import Entity

        root = getattr(npc_obj, "entity", None)
        if root is None:
            return

        # Повертаємо стандартні дочірні частини моделі, якщо вони були вимкнені
        for child in list(getattr(root, "children", [])):
            cname = str(getattr(child, "name", "") or "")
            if cname.startswith(("smooth_", "s1_")):
                child.enabled = False
                child.parent = None
            else:
                child.enabled = True

        b_scale = float(getattr(cfg, "body_scale", 1.0) or 1.0)
        hat_style = str(getattr(cfg, "hat_style", "") or "")
        hat_col = _rgb255(getattr(cfg, "hat_rgba", (176, 40, 38, 255)))

        # Акуратний головний убір лише поверх голови (не закриваючи обличчя)
        head_ent = getattr(npc_obj, "head", None)
        if isinstance(head_ent, Entity):
            cap = Entity(
                parent=head_ent,
                name="npc_clean_headdress",
                model="cube",
                scale=(1.06, 0.22, 1.06) if hat_style != "straw_bryl" else (1.55, 0.10, 1.55),
                position=(0.0, 0.56, 0.04 if hat_style == "kerchief" else 0.0),
                color=hat_col,
            )
            if b_scale != 1.0:
                cap.scale = (cap.scale.x, cap.scale.y, cap.scale.z)
    except Exception:
        pass
