from dataclasses import dataclass
from ursina import Entity, Vec3, Mesh
from src.graphics.texture_factory import TextureFactory


def create_pyramid_roof_mesh() -> Mesh:
    verts = [
        Vec3(-0.5, 0.0, -0.5),
        Vec3(0.5, 0.0, -0.5),
        Vec3(0.5, 0.0, 0.5),
        Vec3(-0.5, 0.0, 0.5),
        Vec3(0.0, 1.0, 0.0),
    ]
    tris = [
        (0, 1, 4),
        (1, 2, 4),
        (2, 3, 4),
        (3, 0, 4),
        (0, 3, 2),
        (0, 2, 1),
    ]
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 0.5)]
    mesh = Mesh(vertices=verts, triangles=tris, uvs=uvs, mode="triangle")
    mesh.generate_normals()
    return mesh


@dataclass(frozen=True)
class NpcAppearanceConfig:
    face_archetype: str
    skin_rgba: tuple[int, int, int, int]
    torso_texture: object
    sleeve_rgba: tuple[int, int, int, int]
    pants_rgba: tuple[int, int, int, int]
    boot_rgba: tuple[int, int, int, int]
    hat_style: str
    hat_rgba: tuple[int, int, int, int]
    is_long_robe: bool = False
    body_scale: float = 1.0
    has_belt_saber: bool = False
    has_back_musket: bool = False


class HumanoidBuilder:
    def __init__(self, position: Vec3, config: NpcAppearanceConfig):
        self.root = Entity(position=position, scale=config.body_scale)
        self.cfg = config
        self._left_arm = None
        self._right_arm = None
        self._left_leg = None
        self._right_leg = None

    def build_legs(self):
        pants_tex = TextureFactory.create_solid_texture(self.cfg.pants_rgba, noise=10)
        boot_tex = TextureFactory.create_solid_texture(self.cfg.boot_rgba, noise=6)

        if self.cfg.is_long_robe:
            robe_tex = TextureFactory.create_solid_texture(self.cfg.pants_rgba, noise=8)
            Entity(parent=self.root, model="cube", scale=(0.62, 0.72, 0.36), position=(0, 0.48, 0), texture=robe_tex)
            self._left_leg = Entity(parent=self.root, position=(-0.15, 0.14, 0))
            Entity(parent=self._left_leg, model="cube", scale=(0.18, 0.24, 0.24), position=(0, 0, 0.03), texture=boot_tex)
            self._right_leg = Entity(parent=self.root, position=(0.15, 0.14, 0))
            Entity(parent=self._right_leg, model="cube", scale=(0.18, 0.24, 0.24), position=(0, 0, 0.03), texture=boot_tex)
        else:
            leg_width = 0.24 if self.cfg.hat_style == "cossack_cap" else 0.19
            self._left_leg = Entity(parent=self.root, position=(-0.16, 0.45, 0))
            Entity(parent=self._left_leg, model="cube", scale=(leg_width, 0.56, leg_width), position=(0, 0.15, 0), texture=pants_tex)
            Entity(parent=self._left_leg, model="cube", scale=(0.20, 0.35, 0.25), position=(0, -0.28, 0.03), texture=boot_tex)

            self._right_leg = Entity(parent=self.root, position=(0.16, 0.45, 0))
            Entity(parent=self._right_leg, model="cube", scale=(leg_width, 0.56, leg_width), position=(0, 0.15, 0), texture=pants_tex)
            Entity(parent=self._right_leg, model="cube", scale=(0.20, 0.35, 0.25), position=(0, -0.28, 0.03), texture=boot_tex)
        return self

    def build_torso(self):
        Entity(
            parent=self.root,
            model="cube",
            scale=(0.58, 0.74, 0.32),
            position=(0, 1.15, 0),
            texture=self.cfg.torso_texture,
        )
        if self.cfg.has_belt_saber:
            # Шабля у піхвах на поясі Сотника (зліва на стегні)
            steel_tex = TextureFactory.create_solid_texture((185, 192, 200, 255), noise=4)
            scabbard_tex = TextureFactory.create_solid_texture((46, 30, 22, 255), noise=6)
            gold_tex = TextureFactory.create_solid_texture((228, 178, 42, 255), noise=4)
            saber_pivot = Entity(parent=self.root, position=(0.33, 0.86, -0.02), rotation=(32, 0, -14))
            Entity(parent=saber_pivot, model="cube", scale=(0.06, 0.88, 0.09), position=(0, -0.35, 0), texture=scabbard_tex)
            Entity(parent=saber_pivot, model="cube", scale=(0.18, 0.05, 0.06), position=(0, 0.10, 0), texture=gold_tex)
            Entity(parent=saber_pivot, model="cube", scale=(0.06, 0.22, 0.06), position=(0, 0.22, 0), texture=steel_tex)

        if self.cfg.has_back_musket:
            # Мушкет через плече за спиною (+Z в локальних координатах моделі)
            wood_stock = TextureFactory.create_solid_texture((104, 62, 32, 255), noise=8)
            barrel_tex = TextureFactory.create_solid_texture((54, 58, 64, 255), noise=6)
            strap_tex = TextureFactory.create_solid_texture((62, 42, 26, 255), noise=4)
            musket_pivot = Entity(parent=self.root, position=(0.0, 1.24, 0.20), rotation=(0, 0, 34))
            # Дерев'яне ложе та приклад
            Entity(parent=musket_pivot, model="cube", scale=(0.09, 0.92, 0.11), position=(0, -0.08, 0), texture=wood_stock)
            # Довгий металевий ствол мушкета
            Entity(parent=musket_pivot, model="cube", scale=(0.05, 1.18, 0.05), position=(0, 0.18, 0.03), texture=barrel_tex)
            # Ремінь через плече по діагоналі грудей
            Entity(parent=self.root, model="cube", scale=(0.62, 0.06, 0.36), position=(0, 1.18, 0), rotation=(0, 0, 34), texture=strap_tex)
        return self

    def build_arms(self):
        sleeve_tex = TextureFactory.create_solid_texture(self.cfg.sleeve_rgba, noise=9)
        skin_tex = TextureFactory.create_solid_texture(self.cfg.skin_rgba, noise=4)

        self._left_arm = Entity(parent=self.root, position=(-0.39, 1.42, 0))
        Entity(parent=self._left_arm, model="cube", scale=(0.17, 0.52, 0.17), position=(0, -0.24, 0), texture=sleeve_tex)
        Entity(parent=self._left_arm, model="cube", scale=(0.14, 0.15, 0.14), position=(0, -0.55, 0), texture=skin_tex)

        self._right_arm = Entity(parent=self.root, position=(0.39, 1.42, 0))
        Entity(parent=self._right_arm, model="cube", scale=(0.17, 0.52, 0.17), position=(0, -0.24, 0), texture=sleeve_tex)
        Entity(parent=self._right_arm, model="cube", scale=(0.14, 0.15, 0.14), position=(0, -0.55, 0), texture=skin_tex)
        return self

    def build_head(self):
        skin_tex = TextureFactory.create_solid_texture(self.cfg.skin_rgba, noise=4)
        face_tex = TextureFactory.create_face_texture(self.cfg.face_archetype, self.cfg.skin_rgba)
        hat_tex = TextureFactory.create_solid_texture(self.cfg.hat_rgba, noise=10)

        head = Entity(
            parent=self.root,
            model="cube",
            scale=(0.40, 0.42, 0.38),
            position=(0, 1.74, 0),
            texture=skin_tex,
        )
        Entity(parent=head, model="quad", scale=(0.98, 0.98), position=(0, 0, -0.52), texture=face_tex, double_sided=True)

        if self.cfg.hat_style == "straw_bryl":
            bryl_tex = TextureFactory.create_thatch_roof_texture()
            Entity(parent=head, model="cube", scale=(1.85, 0.10, 1.85), position=(0, 0.48, 0), texture=bryl_tex)
            Entity(parent=head, model="cube", scale=(1.05, 0.32, 1.05), position=(0, 0.64, 0), texture=bryl_tex)
        elif self.cfg.hat_style == "cossack_cap":
            shlyk_tex = TextureFactory.create_solid_texture((175, 28, 30, 255), noise=6)
            Entity(parent=head, model="cube", scale=(1.15, 0.44, 1.15), position=(0, 0.62, 0), texture=hat_tex)
            Entity(parent=head, model="cube", scale=(0.55, 0.38, 0.55), position=(0.35, 0.72, 0.25), rotation=(0, 0, -25), texture=shlyk_tex)
        elif self.cfg.hat_style == "priest_skufia":
            Entity(parent=head, model="cube", scale=(1.08, 0.42, 1.08), position=(0, 0.60, 0), texture=hat_tex)
        elif self.cfg.hat_style == "kerchief":
            Entity(parent=head, model="cube", scale=(1.14, 0.24, 1.14), position=(0, 0.50, 0.04), texture=hat_tex)
            Entity(parent=head, model="cube", scale=(0.38, 0.55, 0.22), position=(0, 0.15, 0.54), texture=hat_tex)
        elif self.cfg.hat_style == "hagrid_mane":
            # Пишна кошлата шевелюра ззаду та боків і борода внизу — лоб і ніс повністю відкриті!
            hair_tex = TextureFactory.create_solid_texture((38, 25, 18, 255), noise=16)
            Entity(parent=head, model="sphere", scale=(1.25, 1.08, 1.05), position=(0, 0.24, 0.22), texture=hair_tex)
            Entity(parent=head, model="sphere", scale=(1.08, 0.72, 0.68), position=(0, -0.42, 0.05), texture=hair_tex)
        else:
            Entity(parent=head, model="cube", scale=(1.14, 0.32, 1.14), position=(0, 0.56, 0), texture=hat_tex)
        return self

    def get_result(self) -> tuple[Entity, dict]:
        limbs = {
            "left_arm": self._left_arm,
            "right_arm": self._right_arm,
            "left_leg": self._left_leg,
            "right_leg": self._right_leg,
        }
        return self.root, limbs


class CowBuilder:
    def __init__(self, position: Vec3):
        self.root = Entity(position=position)
        self.head_pivot = None
        self.tail_pivot = None

    def build(self) -> tuple[Entity, Entity, Entity]:
        hide_tex = TextureFactory.create_cow_hide_texture()
        skin_tex = TextureFactory.create_solid_texture((228, 178, 168, 255), noise=4)
        hoof_tex = TextureFactory.create_solid_texture((44, 36, 32, 255), noise=4)
        horn_tex = TextureFactory.create_solid_texture((215, 202, 168, 255), noise=4)
        eye_white_tex = TextureFactory.create_solid_texture((245, 245, 240, 255), noise=0)
        pupil_tex = TextureFactory.create_solid_texture((22, 18, 16, 255), noise=0)

        Entity(parent=self.root, model="cube", scale=(0.95, 0.92, 1.65), position=(0, 0.98, 0), texture=hide_tex)
        Entity(parent=self.root, model="sphere", scale=(0.45, 0.32, 0.48), position=(0, 0.50, -0.35), texture=skin_tex)

        for lx in (-0.32, 0.32):
            for lz in (-0.58, 0.58):
                Entity(parent=self.root, model="cube", scale=(0.18, 0.58, 0.18), position=(lx, 0.34, lz), texture=hide_tex)
                Entity(parent=self.root, model="cube", scale=(0.20, 0.12, 0.22), position=(lx, 0.06, lz + 0.02), texture=hoof_tex)

        self.head_pivot = Entity(parent=self.root, position=(0, 1.15, 0.85))
        Entity(parent=self.head_pivot, model="cube", scale=(0.48, 0.52, 0.55), position=(0, 0.02, 0.22), texture=hide_tex)
        Entity(parent=self.head_pivot, model="cube", scale=(0.42, 0.26, 0.24), position=(0, -0.10, 0.52), texture=skin_tex)

        for side in (-1, 1):
            Entity(parent=self.head_pivot, model="cube", scale=(0.06, 0.11, 0.11), position=(side * 0.245, 0.11, 0.32), texture=eye_white_tex)
            Entity(parent=self.head_pivot, model="cube", scale=(0.07, 0.06, 0.06), position=(side * 0.250, 0.11, 0.34), texture=pupil_tex)

        Entity(parent=self.head_pivot, model="cube", scale=(0.08, 0.24, 0.08), position=(-0.24, 0.34, 0.18), rotation=(0, 0, 22), texture=horn_tex)
        Entity(parent=self.head_pivot, model="cube", scale=(0.08, 0.24, 0.08), position=(0.24, 0.34, 0.18), rotation=(0, 0, -22), texture=horn_tex)
        Entity(parent=self.head_pivot, model="cube", scale=(0.22, 0.10, 0.12), position=(-0.32, 0.16, 0.18), texture=hide_tex)
        Entity(parent=self.head_pivot, model="cube", scale=(0.22, 0.10, 0.12), position=(0.32, 0.16, 0.18), texture=hide_tex)

        self.tail_pivot = Entity(parent=self.root, position=(0, 1.25, -0.84))
        Entity(parent=self.tail_pivot, model="cube", scale=(0.08, 0.65, 0.08), position=(0, -0.32, 0), texture=hide_tex)
        Entity(parent=self.tail_pivot, model="cube", scale=(0.14, 0.18, 0.14), position=(0, -0.68, 0), texture=hoof_tex)

        return self.root, self.head_pivot, self.tail_pivot


class ChickenBuilder:
    def __init__(self, position: Vec3, feather_rgba: tuple[int, int, int, int]):
        self.root = Entity(position=position)
        self.feather_rgba = feather_rgba

    def build(self) -> Entity:
        body_tex = TextureFactory.create_solid_texture(self.feather_rgba, noise=12)
        comb_tex = TextureFactory.create_solid_texture((195, 32, 32, 255), noise=4)
        beak_tex = TextureFactory.create_solid_texture((228, 174, 42, 255), noise=2)
        eye_tex = TextureFactory.create_solid_texture((20, 20, 20, 255), noise=0)

        Entity(parent=self.root, model="sphere", scale=(0.34, 0.32, 0.44), position=(0, 0.28, 0), texture=body_tex)
        Entity(parent=self.root, model="cube", scale=(0.06, 0.20, 0.28), position=(-0.18, 0.28, 0), texture=body_tex)
        Entity(parent=self.root, model="cube", scale=(0.06, 0.20, 0.28), position=(0.18, 0.28, 0), texture=body_tex)
        Entity(parent=self.root, model="cube", scale=(0.14, 0.22, 0.14), position=(0, 0.42, -0.22), rotation=(-25, 0, 0), texture=body_tex)
        Entity(parent=self.root, model="sphere", scale=(0.18, 0.20, 0.18), position=(0, 0.48, 0.18), texture=body_tex)
        Entity(parent=self.root, model="cube", scale=(0.04, 0.10, 0.12), position=(0, 0.60, 0.18), texture=comb_tex)
        Entity(parent=self.root, model="cube", scale=(0.06, 0.05, 0.10), position=(0, 0.46, 0.30), texture=beak_tex)
        Entity(parent=self.root, model="cube", scale=(0.03, 0.03, 0.03), position=(-0.08, 0.50, 0.22), texture=eye_tex)
        Entity(parent=self.root, model="cube", scale=(0.03, 0.03, 0.03), position=(0.08, 0.50, 0.22), texture=eye_tex)
        Entity(parent=self.root, model="cube", scale=(0.03, 0.16, 0.03), position=(-0.07, 0.08, 0), texture=beak_tex)
        Entity(parent=self.root, model="cube", scale=(0.03, 0.16, 0.03), position=(0.07, 0.08, 0), texture=beak_tex)
        return self.root




class ChickBuilder:
    """Патерн Builder для маленького жовтого курчати (ціпляти), яке вилуплюється з яйця."""

    def __init__(self, position: Vec3):
        self.root = Entity(position=position)

    def build(self) -> Entity:
        down_tex = TextureFactory.create_solid_texture((245, 212, 58, 255), noise=10)
        beak_tex = TextureFactory.create_solid_texture((232, 138, 36, 255), noise=2)
        eye_tex = TextureFactory.create_solid_texture((18, 18, 18, 255), noise=0)

        # Пухнастий жовтий тулуб та голова
        Entity(parent=self.root, model="sphere", scale=(0.18, 0.17, 0.22), position=(0, 0.14, 0), texture=down_tex)
        Entity(parent=self.root, model="sphere", scale=(0.12, 0.12, 0.12), position=(0, 0.24, 0.09), texture=down_tex)
        # Маленькі крильця
        Entity(parent=self.root, model="cube", scale=(0.03, 0.10, 0.13), position=(-0.09, 0.14, 0), texture=down_tex)
        Entity(parent=self.root, model="cube", scale=(0.03, 0.10, 0.13), position=(0.09, 0.14, 0), texture=down_tex)
        # Дзьобик та очі
        Entity(parent=self.root, model="cube", scale=(0.04, 0.03, 0.06), position=(0, 0.23, 0.16), texture=beak_tex)
        Entity(parent=self.root, model="cube", scale=(0.02, 0.02, 0.02), position=(-0.05, 0.25, 0.12), texture=eye_tex)
        Entity(parent=self.root, model="cube", scale=(0.02, 0.02, 0.02), position=(0.05, 0.25, 0.12), texture=eye_tex)
        # Тонкі лапки
        Entity(parent=self.root, model="cube", scale=(0.02, 0.08, 0.02), position=(-0.04, 0.04, 0), texture=beak_tex)
        Entity(parent=self.root, model="cube", scale=(0.02, 0.08, 0.02), position=(0.04, 0.04, 0), texture=beak_tex)
        return self.root


class WolfBuilder:
    def __init__(self, position: Vec3):
        self.root = Entity(position=position)
        self.legs: list[Entity] = []

    def build(self) -> tuple[Entity, list[Entity]]:
        fur_tex = TextureFactory.create_wolf_fur_texture()
        dark_fur = TextureFactory.create_solid_texture((56, 60, 66, 255), noise=8)
        eye_tex = TextureFactory.create_solid_texture((235, 195, 38, 255), noise=0)
        fang_tex = TextureFactory.create_solid_texture((245, 245, 240, 255), noise=0)

        Entity(parent=self.root, model="cube", scale=(0.48, 0.50, 1.15), position=(0, 0.62, 0), texture=fur_tex)
        Entity(parent=self.root, model="cube", scale=(0.52, 0.54, 0.46), position=(0, 0.66, 0.34), texture=dark_fur)

        for lx in (-0.17, 0.17):
            for lz in (-0.40, 0.40):
                leg = Entity(parent=self.root, position=(lx, 0.42, lz))
                Entity(parent=leg, model="cube", scale=(0.12, 0.44, 0.12), position=(0, -0.20, 0), texture=fur_tex)
                self.legs.append(leg)

        Entity(parent=self.root, model="cube", scale=(0.38, 0.36, 0.38), position=(0, 0.80, 0.68), texture=fur_tex)
        Entity(parent=self.root, model="cube", scale=(0.24, 0.20, 0.30), position=(0, 0.74, 0.96), texture=dark_fur)
        Entity(parent=self.root, model="cube", scale=(0.06, 0.06, 0.06), position=(-0.11, 0.84, 0.88), texture=eye_tex)
        Entity(parent=self.root, model="cube", scale=(0.06, 0.06, 0.06), position=(0.11, 0.84, 0.88), texture=eye_tex)
        Entity(parent=self.root, model="cube", scale=(0.04, 0.08, 0.04), position=(-0.07, 0.65, 1.06), texture=fang_tex)
        Entity(parent=self.root, model="cube", scale=(0.04, 0.08, 0.04), position=(0.07, 0.65, 1.06), texture=fang_tex)
        Entity(parent=self.root, model="cube", scale=(0.10, 0.18, 0.08), position=(-0.13, 1.04, 0.64), texture=dark_fur)
        Entity(parent=self.root, model="cube", scale=(0.10, 0.18, 0.08), position=(0.13, 1.04, 0.64), texture=dark_fur)
        Entity(parent=self.root, model="cube", scale=(0.16, 0.16, 0.56), position=(0, 0.56, -0.78), rotation=(28, 0, 0), texture=dark_fur)

        return self.root, self.legs


class OstrivFarmBuilder:
    @staticmethod
    def build_cowshed_and_paddock(position: Vec3) -> Entity:
        root = Entity(position=position)
        log_tex = TextureFactory.create_log_wall_texture()
        thatch_tex = TextureFactory.create_thatch_roof_texture()
        wood_tex = TextureFactory.create_solid_texture((96, 62, 34, 255), noise=10)
        hay_tex = TextureFactory.create_hay_texture()

        Entity(parent=root, model="cube", scale=(8.5, 3.1, 5.0), position=(0, 1.55, 0), texture=log_tex, collider="box")
        for gx in (-2.0, 2.0):
            Entity(parent=root, model="cube", scale=(1.5, 2.2, 0.15), position=(gx, 1.1, 2.55), texture=wood_tex)

        Entity(
            parent=root,
            model=create_pyramid_roof_mesh(),
            scale=(9.4, 2.4, 5.8),
            position=(0, 3.05, 0),
            texture=thatch_tex,
            double_sided=True,
        )

        for px in (-3.8, 0.0, 3.8):
            Entity(parent=root, model="cube", scale=(0.24, 2.4, 0.24), position=(px, 1.2, 4.2), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(8.2, 0.18, 2.2), position=(0, 2.45, 3.4), rotation=(14, 0, 0), texture=thatch_tex)
        Entity(parent=root, model="cube", scale=(6.8, 0.65, 0.8), position=(0, 0.35, 3.4), texture=wood_tex, collider="box")
        Entity(parent=root, model="cube", scale=(6.5, 0.35, 0.65), position=(0, 0.72, 3.4), texture=hay_tex)

        fence_posts = [
            (-5.5, 3.0), (-5.5, 7.0), (-5.5, 11.0), (-5.5, 15.0),
            (-1.5, 15.0), (2.5, 15.0), (6.5, 15.0),
            (6.5, 11.0), (6.5, 7.0), (6.5, 3.0),
        ]
        for fx, fz in fence_posts:
            Entity(parent=root, model="cube", scale=(0.22, 1.35, 0.22), position=(fx, 0.68, fz), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.10, 0.12, 12.2), position=(-5.5, 0.55, 9.0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.10, 0.12, 12.2), position=(-5.5, 1.05, 9.0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.10, 0.12, 12.2), position=(6.5, 0.55, 9.0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.10, 0.12, 12.2), position=(6.5, 1.05, 9.0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(12.2, 0.12, 0.10), position=(0.5, 0.55, 15.0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(12.2, 0.12, 0.10), position=(0.5, 1.05, 15.0), texture=wood_tex)

        return root

    @staticmethod
    def build_hay_barn(position: Vec3) -> tuple[Entity, list[Entity]]:
        root = Entity(position=position)
        log_tex = TextureFactory.create_log_wall_texture()
        thatch_tex = TextureFactory.create_thatch_roof_texture()
        wood_tex = TextureFactory.create_solid_texture((96, 62, 34, 255), noise=10)
        hay_tex = TextureFactory.create_hay_texture()

        Entity(parent=root, model="cube", scale=(6.2, 3.0, 0.35), position=(0, 1.5, -2.6), texture=log_tex, collider="box")
        Entity(parent=root, model="cube", scale=(0.35, 3.0, 5.4), position=(-2.95, 1.5, 0), texture=log_tex, collider="box")
        Entity(parent=root, model="cube", scale=(0.35, 3.0, 5.4), position=(2.95, 1.5, 0), texture=log_tex, collider="box")
        Entity(parent=root, model="cube", scale=(6.2, 0.45, 0.35), position=(0, 2.8, 2.6), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.16, 2.5, 1.4), position=(-3.1, 1.25, 3.2), rotation=(0, -35, 0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.16, 2.5, 1.4), position=(3.1, 1.25, 3.2), rotation=(0, 35, 0), texture=wood_tex)

        Entity(
            parent=root,
            model=create_pyramid_roof_mesh(),
            scale=(6.9, 2.3, 6.0),
            position=(0, 2.98, 0),
            texture=thatch_tex,
            double_sided=True,
        )

        hay_stacks: list[Entity] = []
        stack_positions = [
            Vec3(-1.4, 0.75, -0.8),
            Vec3(1.4, 0.75, -0.8),
            Vec3(-1.4, 0.75, 1.0),
            Vec3(1.4, 0.75, 1.0),
            Vec3(0.0, 1.45, -0.4),
        ]
        for idx, sp in enumerate(stack_positions):
            st = Entity(
                parent=root,
                model="cube",
                scale=(2.3, 1.4, 1.7),
                position=sp,
                texture=hay_tex,
                enabled=(idx == 0),
            )
            hay_stacks.append(st)

        return root, hay_stacks

    @staticmethod
    def build_hay_dryer(position: Vec3) -> tuple[Entity, Entity]:
        root = Entity(position=position)
        wood_tex = TextureFactory.create_solid_texture((96, 62, 34, 255), noise=10)
        thatch_tex = TextureFactory.create_thatch_roof_texture()
        hay_tex = TextureFactory.create_hay_texture()

        for sx in (-1.1, 1.1):
            for sz in (-1.1, 1.1):
                Entity(parent=root, model="cube", scale=(0.18, 3.6, 0.18), position=(sx, 1.8, sz), texture=wood_tex)

        for py in (0.9, 1.6, 2.3):
            Entity(parent=root, model="cube", scale=(2.4, 0.10, 0.10), position=(0, py, -1.1), texture=wood_tex)
            Entity(parent=root, model="cube", scale=(2.4, 0.10, 0.10), position=(0, py, 1.1), texture=wood_tex)
            Entity(parent=root, model="cube", scale=(0.10, 0.10, 2.4), position=(-1.1, py, 0), texture=wood_tex)
            Entity(parent=root, model="cube", scale=(0.10, 0.10, 2.4), position=(1.1, py, 0), texture=wood_tex)

        dark_wood_roof_tex = TextureFactory.create_dark_wood_roof_texture()
        Entity(
            parent=root,
            model=create_pyramid_roof_mesh(),
            scale=(2.9, 1.15, 2.9),
            position=(0, 3.45, 0),
            texture=dark_wood_roof_tex,
            double_sided=True,
        )

        hay_bundle = Entity(
            parent=root,
            model="cube",
            scale=(2.0, 1.85, 2.0),
            position=(0, 1.55, 0),
            texture=hay_tex,
        )
        return root, hay_bundle

    @staticmethod
    def build_chicken_coop_and_run(position: Vec3) -> tuple[Entity, Entity]:
        """Курник із великим загоном (у 3 рази більшим за площею для великого стада курей)."""
        root = Entity(position=position)
        log_tex = TextureFactory.create_log_wall_texture()
        thatch_tex = TextureFactory.create_thatch_roof_texture()
        wood_tex = TextureFactory.create_solid_texture((96, 62, 34, 255), noise=10)
        millet_tex = TextureFactory.create_solid_texture((226, 198, 72, 255), noise=14)

        Entity(parent=root, model="cube", scale=(4.2, 2.4, 3.2), position=(0, 1.35, 0), texture=log_tex, collider="box")
        Entity(parent=root, model="cube", scale=(0.85, 1.15, 0.12), position=(0, 0.78, 1.62), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.55, 0.08, 1.4), position=(0, 0.25, 2.1), rotation=(24, 0, 0), texture=wood_tex)
        Entity(
            parent=root,
            model=create_pyramid_roof_mesh(),
            scale=(4.9, 1.55, 3.9),
            position=(0, 2.52, 0),
            texture=thatch_tex,
            double_sided=True,
        )

        Entity(parent=root, model="cube", scale=(2.2, 0.24, 0.55), position=(0, 0.12, 3.8), texture=wood_tex)
        millet_fill = Entity(parent=root, model="cube", scale=(2.0, 0.15, 0.42), position=(0, 0.21, 3.8), texture=millet_tex, enabled=False)

        # Огорожа для курей і курчат у стилі плетеного тину (ширина 11 м x довжина 11 м)
        wattle_tex = TextureFactory.create_wattle_fence_texture()
        posts = [
            (-5.5, 1.8), (-5.5, 4.5), (-5.5, 7.2), (-5.5, 9.9), (-5.5, 12.6),
            (-2.75, 12.6), (0.0, 12.6), (2.75, 12.6),
            (5.5, 12.6), (5.5, 9.9), (5.5, 7.2), (5.5, 4.5), (5.5, 1.8),
        ]
        for px, pz in posts:
            Entity(parent=root, model="cube", scale=(0.16, 1.18, 0.16), position=(px, 0.59, pz), texture=wood_tex)
        # Полотна плетеного тину по лівому, правому та задньому краях загону
        Entity(parent=root, model="cube", scale=(0.14, 0.95, 10.8), position=(-5.5, 0.52, 7.2), texture=wattle_tex, collider="box")
        Entity(parent=root, model="cube", scale=(0.14, 0.95, 10.8), position=(5.5, 0.52, 7.2), texture=wattle_tex, collider="box")
        Entity(parent=root, model="cube", scale=(11.0, 0.95, 0.14), position=(0, 0.52, 12.6), texture=wattle_tex, collider="box")

        return root, millet_fill

    @staticmethod
    def build_milk_barrel(position: Vec3) -> tuple[Entity, Entity]:
        """Дерев'яна бочка з обручами для заквашування молока у кисляк та сметану."""
        root = Entity(position=position)
        stave_tex = TextureFactory.create_plank_texture((126, 82, 42))
        hoop_tex = TextureFactory.create_solid_texture((44, 46, 50, 255), noise=6)
        milk_tex = TextureFactory.create_solid_texture((245, 242, 232, 255), noise=2)

        Entity(parent=root, model="cube", scale=(0.95, 1.25, 0.95), position=(0, 0.62, 0), texture=stave_tex, collider="box")
        Entity(parent=root, model="cube", scale=(0.99, 0.08, 0.99), position=(0, 0.28, 0), texture=hoop_tex)
        Entity(parent=root, model="cube", scale=(0.99, 0.08, 0.99), position=(0, 0.96, 0), texture=hoop_tex)
        liquid_surface = Entity(parent=root, model="cube", scale=(0.84, 0.04, 0.84), position=(0, 1.24, 0), texture=milk_tex, enabled=False)
        return root, liquid_surface

    @staticmethod
    def build_cheese_press(position: Vec3) -> tuple[Entity, Entity]:
        """Дерев'яний гвинтовий прес для відтискання кисляку та виготовлення сиру з коров'ячого молока."""
        root = Entity(position=position)
        wood_tex = TextureFactory.create_plank_texture((118, 76, 38))
        stone_tex = TextureFactory.create_solid_texture((108, 104, 98, 255), noise=12)
        curd_tex = TextureFactory.create_solid_texture((238, 212, 92, 255), noise=5)

        # Стіл-основа, дві вертикальні стійки та верхня балка
        Entity(parent=root, model="cube", scale=(1.5, 0.65, 1.1), position=(0, 0.32, 0), texture=wood_tex, collider="box")
        Entity(parent=root, model="cube", scale=(0.16, 1.5, 0.16), position=(-0.62, 1.35, 0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.16, 1.5, 0.16), position=(0.62, 1.35, 0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(1.5, 0.18, 0.24), position=(0, 2.05, 0), texture=wood_tex)
        # Дерев'яний гвинт та кам'яний гніт преса
        Entity(parent=root, model="cube", scale=(0.14, 0.95, 0.14), position=(0, 1.55, 0), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(0.68, 0.24, 0.68), position=(0, 1.12, 0), texture=stone_tex)
        # Дерев'яна форма з кисляком / готовим сиром
        cheese_form = Entity(parent=root, model="cube", scale=(0.62, 0.28, 0.62), position=(0, 0.78, 0), texture=curd_tex, enabled=False)
        return root, cheese_form

    @staticmethod
    def build_granary_warehouse(position: Vec3) -> Entity:
        root = Entity(position=position)
        log_tex = TextureFactory.create_log_wall_texture()
        thatch_tex = TextureFactory.create_thatch_roof_texture()
        stone_tex = TextureFactory.create_solid_texture((98, 94, 90, 255), noise=12)
        wood_tex = TextureFactory.create_solid_texture((86, 52, 28, 255), noise=8)

        for sx in (-2.4, 0.0, 2.4):
            for sz in (-1.8, 1.8):
                Entity(parent=root, model="cube", scale=(0.45, 0.45, 0.45), position=(sx, 0.22, sz), texture=stone_tex)

        Entity(parent=root, model="cube", scale=(5.8, 2.8, 4.4), position=(0, 1.82, 0), texture=log_tex, collider="box")
        Entity(parent=root, model="cube", scale=(2.2, 0.35, 1.2), position=(0, 0.22, 2.6), texture=wood_tex)
        Entity(parent=root, model="cube", scale=(1.3, 2.0, 0.16), position=(0, 1.45, 2.24), texture=wood_tex)
        Entity(
            parent=root,
            model=create_pyramid_roof_mesh(),
            scale=(6.6, 2.1, 5.2),
            position=(0, 3.20, 0),
            texture=thatch_tex,
            double_sided=True,
        )
        return root

    @staticmethod
    def build_fishing_pier(position: Vec3) -> Entity:
        root = Entity(position=position)
        plank_tex = TextureFactory.create_plank_texture((128, 86, 46))
        post_tex = TextureFactory.create_solid_texture((78, 50, 26, 255), noise=10)

        Entity(parent=root, model="cube", scale=(3.2, 0.22, 7.5), position=(0, 0.35, 3.2), texture=plank_tex, collider="box")
        for px in (-1.35, 1.35):
            for pz in (0.4, 3.2, 6.2):
                Entity(parent=root, model="cube", scale=(0.24, 1.4, 0.24), position=(px, 0.55, pz), texture=post_tex)
        Entity(parent=root, model="cube", scale=(0.10, 0.10, 6.2), position=(1.35, 1.15, 3.2), texture=post_tex)
        Entity(parent=root, model="cube", scale=(0.65, 0.85, 0.65), position=(-1.0, 0.85, 5.8), texture=plank_tex)
        return root

    @staticmethod
    def build_market_stall(position: Vec3, stripe_rgb: tuple[int, int, int], is_smithy: bool = False) -> Entity:
        root = Entity(position=position)
        plank_tex = TextureFactory.create_plank_texture((136, 94, 52))
        awning_tex = TextureFactory.create_awning_texture(stripe_rgb)
        post_tex = TextureFactory.create_solid_texture((86, 54, 28, 255), noise=8)
        iron_tex = TextureFactory.create_solid_texture((64, 68, 74, 255), noise=10)

        Entity(parent=root, model="cube", scale=(3.4, 1.05, 1.3), position=(0, 0.52, 0), texture=plank_tex, collider="box")
        for px in (-1.55, 1.55):
            Entity(parent=root, model="cube", scale=(0.14, 2.5, 0.14), position=(px, 1.25, -0.55), texture=post_tex)
            Entity(parent=root, model="cube", scale=(0.14, 2.2, 0.14), position=(px, 1.10, 0.55), texture=post_tex)
        Entity(parent=root, model="cube", scale=(3.7, 0.10, 1.8), position=(0, 2.38, 0), rotation=(12, 0, 0), texture=awning_tex)

        if is_smithy:
            # Ковадло, шабля, кольчуга та вудка біля ятки Коваля
            Entity(parent=root, model="cube", scale=(0.75, 0.55, 0.42), position=(2.1, 0.28, 0), texture=iron_tex)
            Entity(parent=root, model="cube", scale=(0.95, 0.08, 0.14), position=(-0.8, 1.10, 0), rotation=(0, 25, 0), texture=iron_tex)
            Entity(parent=root, model="cube", scale=(0.65, 0.26, 0.45), position=(0.3, 1.18, 0), texture=iron_tex)
        else:
            cheese_tex = TextureFactory.create_solid_texture((236, 198, 62, 255), noise=4)
            honey_tex = TextureFactory.create_solid_texture((186, 112, 34, 255), noise=6)
            linen_tex = TextureFactory.create_solid_texture((238, 232, 218, 255), noise=6)
            Entity(parent=root, model="cube", scale=(0.45, 0.22, 0.45), position=(-1.0, 1.16, 0), texture=cheese_tex)
            Entity(parent=root, model="sphere", scale=(0.38, 0.42, 0.38), position=(-0.25, 1.22, 0), texture=honey_tex)
            Entity(parent=root, model="cube", scale=(0.65, 0.24, 0.35), position=(0.55, 1.16, 0), texture=linen_tex)
            Entity(parent=root, model="sphere", scale=(0.40, 0.25, 0.40), position=(1.2, 1.15, 0), texture=linen_tex)
        return root

    @staticmethod
    def build_wattle_yard(center: Vec3, width: float, depth: float, gate_width: float = 2.6) -> Entity:
        """Плетений тин навколо дворика хати або церкви з хвірткою/проходом спереду (+Z)."""
        root = Entity(position=center)
        wattle_tex = TextureFactory.create_wattle_fence_texture()
        post_tex = TextureFactory.create_solid_texture((86, 54, 28, 255), noise=8)
        hw = width / 2.0
        hd = depth / 2.0
        h_fence = 1.05

        # Задня стіна тину (-Z)
        Entity(parent=root, model="cube", scale=(width, h_fence, 0.14), position=(0, h_fence / 2, -hd), texture=wattle_tex, collider="box")
        # Ліва та права стіни тину (-X, +X)
        Entity(parent=root, model="cube", scale=(0.14, h_fence, depth), position=(-hw, h_fence / 2, 0), texture=wattle_tex, collider="box")
        Entity(parent=root, model="cube", scale=(0.14, h_fence, depth), position=(hw, h_fence / 2, 0), texture=wattle_tex, collider="box")

        # Передня стіна тину (+Z) з проходом (хвірткою) по центру
        side_seg = max(0.8, (width - gate_width) / 2.0)
        Entity(parent=root, model="cube", scale=(side_seg, h_fence, 0.14), position=(-(gate_width / 2.0 + side_seg / 2.0), h_fence / 2, hd), texture=wattle_tex, collider="box")
        Entity(parent=root, model="cube", scale=(side_seg, h_fence, 0.14), position=((gate_width / 2.0 + side_seg / 2.0), h_fence / 2, hd), texture=wattle_tex, collider="box")

        # Кілки тину по кутах та біля хвіртки
        for px, pz in [
            (-hw, -hd), (0, -hd), (hw, -hd),
            (-hw, 0), (hw, 0),
            (-hw, hd), (-gate_width / 2.0, hd), (gate_width / 2.0, hd), (hw, hd),
        ]:
            Entity(parent=root, model="cube", scale=(0.18, 1.32, 0.18), position=(px, 0.66, pz), texture=post_tex)
        return root
