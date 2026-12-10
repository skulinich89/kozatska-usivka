"""
Модуль церкви для Panda3D-версії «Козацька Усівка» (Usivka_Pandas3d/church_panda.py).
"""
import math
import random
from panda3d.core import CardMaker, NodePath, Vec3, Vec4


def _rgba(r: int, g: int, b: int, a: int = 255) -> Vec4:
    return Vec4(r / 255.0, g / 255.0, b / 255.0, a / 255.0)


def _make_box(
    loader,
    parent: NodePath,
    sx: float,
    sy: float,
    sz: float,
    pos: tuple[float, float, float],
    col: Vec4,
    hpr: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> NodePath:
    np = parent.attachNewNode("church_box")
    model = loader.loadModel("box")
    model.reparentTo(np)
    model.setPos(-0.5, -0.5, -0.5)
    np.setScale(sx, sy, sz)
    np.setPos(pos[0], pos[1], pos[2])
    np.setHpr(hpr[0], hpr[1], hpr[2])
    np.setColor(col)
    return np


def _make_quad(
    parent: NodePath,
    w: float,
    h: float,
    pos: tuple[float, float, float],
    col: Vec4,
    hpr: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> NodePath:
    cm = CardMaker("church_quad")
    cm.setFrame(-w * 0.5, w * 0.5, -h * 0.5, h * 0.5)
    np = parent.attachNewNode(cm.generate())
    np.setPos(pos[0], pos[1], pos[2])
    np.setHpr(hpr[0], hpr[1], hpr[2])
    np.setColor(col)
    np.setTwoSided(True)
    return np


class PandaChurchController:
    """Керує інтер'єром церкви, дверима день/ніч, кажанами вгорі та купіллю на 3 відра."""

    MAX_BUCKETS = 3

    def __init__(self, app, center: Vec3 = Vec3(0.0, -28.0, 0.0)):
        self.app = app
        self.render = app.render
        self.loader = app.loader
        self.center = center
        self.is_daytime = True
        self._last_day = None
        self.font_buckets = 0

        self._build_interior_and_exterior()
        self._shift_onufrii_right()
        self.sync_day_night(force=True)

    def _build_interior_and_exterior(self) -> None:
        c = self.center
        wall_col = _rgba(232, 224, 206, 255)
        wood_col = _rgba(108, 68, 36, 255)
        roof_col = _rgba(54, 112, 76, 255)
        gold_col = _rgba(228, 178, 42, 255)

        static_np = self.render.attachNewNode("PandaChurchStatic")
        static_np.setPos(c)

        # Підлога та стіни
        _make_box(self.loader, static_np, 10.0, 11.0, 0.2, (0.0, 0.0, 0.1), wood_col)
        _make_box(self.loader, static_np, 10.0, 0.35, 5.2, (0.0, 5.5, 2.6), wall_col)
        _make_box(self.loader, static_np, 0.35, 11.0, 5.2, (-5.0, 0.0, 2.6), wall_col)
        _make_box(self.loader, static_np, 0.35, 11.0, 5.2, (5.0, 0.0, 2.6), wall_col)
        # Передня стіна з отвором по центру під вхід
        _make_box(self.loader, static_np, 3.8, 0.35, 5.2, (-3.1, -5.5, 2.6), wall_col)
        _make_box(self.loader, static_np, 3.8, 0.35, 5.2, (3.1, -5.5, 2.6), wall_col)
        _make_box(self.loader, static_np, 2.4, 0.35, 2.5, (0.0, -5.5, 3.95), wall_col)

        # Дах і купол із хрестом
        _make_box(self.loader, static_np, 10.8, 11.8, 0.35, (0.0, 0.0, 5.35), roof_col)
        _make_box(self.loader, static_np, 3.2, 3.2, 2.4, (0.0, 0.0, 6.7), gold_col)
        _make_box(self.loader, static_np, 0.14, 0.14, 1.1, (0.0, 0.0, 8.4), gold_col)
        _make_box(self.loader, static_np, 0.65, 0.14, 0.14, (0.0, 0.0, 8.6), gold_col)

        # Іконостас ближче до дальньої стіни (+Y)
        _make_box(self.loader, static_np, 5.6, 0.26, 3.4, (0.0, 4.1, 1.8), _rgba(156, 102, 46, 255))
        _make_quad(static_np, 1.25, 2.1, (0.0, 3.95, 1.25), gold_col)

        # З одного боку (-X): образи Божої Матері та Ісуса
        _make_quad(static_np, 1.15, 1.55, (-4.78, 1.6, 2.15), _rgba(152, 42, 48, 255), hpr=(90, 0, 0))
        _make_quad(static_np, 1.15, 1.55, (-4.78, -1.4, 2.15), _rgba(62, 46, 108, 255), hpr=(90, 0, 0))

        # З іншого боку (+X): образ Бога
        _make_quad(static_np, 1.35, 1.75, (4.78, 0.4, 2.15), _rgba(146, 96, 34, 255), hpr=(-90, 0, 0))

        static_np.flattenStrong()

        # Купіль у правому кутку всередині церкви (+X, +Y) на 3 відра води
        self.font_np = self.render.attachNewNode("PandaChurchFont")
        self.font_np.setPos(c.x + 3.85, c.y + 3.65, c.z + 0.2)
        _make_box(self.loader, self.font_np, 1.45, 1.45, 0.16, (0.0, 0.0, 0.08), wood_col)
        _make_box(self.loader, self.font_np, 1.45, 0.14, 0.72, (0.0, 0.65, 0.44), wood_col)
        _make_box(self.loader, self.font_np, 1.45, 0.14, 0.72, (0.0, -0.65, 0.44), wood_col)
        _make_box(self.loader, self.font_np, 0.14, 1.16, 0.72, (-0.65, 0.0, 0.44), wood_col)
        _make_box(self.loader, self.font_np, 0.14, 1.16, 0.72, (0.65, 0.0, 0.44), wood_col)
        self.font_water_np = _make_box(
            self.loader, self.font_np, 1.14, 1.14, 0.12, (0.0, 0.0, 0.24), _rgba(68, 158, 216, 230)
        )
        self.font_water_np.hide()

        # Двері церкви
        self.door_np = _make_box(self.loader, self.render, 1.4, 0.16, 2.35, (c.x, c.y - 5.5, c.z + 1.25), wood_col)

        # Кажани вгорі навколо церкви вночі
        self.bats = []
        rng = random.Random(20261210)
        for idx in range(7):
            bat = self.render.attachNewNode(f"panda_church_bat_{idx}")
            _make_box(self.loader, bat, 0.26, 0.36, 0.16, (0.0, 0.0, 0.0), _rgba(34, 28, 36, 255))
            lw = _make_box(self.loader, bat, 0.55, 0.22, 0.04, (-0.34, 0.0, 0.04), _rgba(26, 22, 28, 255))
            rw = _make_box(self.loader, bat, 0.55, 0.22, 0.04, (0.34, 0.0, 0.04), _rgba(26, 22, 28, 255))
            bat.hide()
            self.bats.append({
                "np": bat,
                "lw": lw,
                "rw": rw,
                "rx": rng.uniform(3.2, 6.8),
                "ry": rng.uniform(3.2, 6.8),
                "z": c.z + 9.8 + rng.uniform(0.0, 2.2),
                "speed": rng.uniform(0.85, 1.55) * (1.0 if idx % 2 == 0 else -1.0),
                "phase": rng.uniform(0.0, math.tau),
            })

    def _shift_onufrii_right(self, dx: float = 3.8) -> None:
        target_x = self.center.x + dx
        target_y = self.center.y - 5.5
        for np in self.render.findAllMatches("**"):
            name_l = np.getName().lower()
            if any(k in name_l for k in ("онуфр", "onufri", "priest", "священ")):
                np.setX(target_x)
                np.setY(target_y)

    def _get_inventory(self) -> dict | None:
        ps = getattr(self.app, "player_state", None)
        if ps is not None and isinstance(getattr(ps, "inventory", None), dict):
            return ps.inventory
        inv = getattr(self.app, "inventory", None)
        return inv if isinstance(inv, dict) else None

    def _detect_day_and_hour(self) -> tuple[int, bool]:
        tm = getattr(self.app, "time_manager", None)
        day_idx = int(getattr(self.app, "day_number", 0) or 0)
        if tm is not None:
            for attr in ("day_count", "day", "days_elapsed", "current_day"):
                if hasattr(tm, attr):
                    try:
                        day_idx = int(getattr(tm, attr))
                        break
                    except Exception:
                        pass

        hour = None
        for src_obj in (tm, self.app):
            if src_obj is None:
                continue
            for attr in ("hour", "game_hour", "hours", "time_of_day", "current_time"):
                if hasattr(src_obj, attr):
                    try:
                        hour = float(getattr(src_obj, attr)) % 24.0
                        break
                    except Exception:
                        pass
            if hour is not None:
                break

        if hour is None:
            return day_idx, True
        return day_idx, (6.0 <= hour < 20.5)

    def reset_font_for_new_day(self) -> None:
        self.font_buckets = 0
        self.font_water_np.hide()

    def sync_day_night(self, force: bool = False) -> None:
        day_idx, daytime = self._detect_day_and_hour()
        if force or self._last_day is None:
            self._last_day = day_idx
        elif day_idx != self._last_day:
            self._last_day = day_idx
            self.reset_font_for_new_day()

        if force or daytime != self.is_daytime:
            self.is_daytime = daytime
            if daytime:
                self.door_np.setPos(self.center.x - 0.85, self.center.y - 5.15, self.center.z + 1.25)
                self.door_np.setH(78.0)
                for b in self.bats:
                    b["np"].hide()
            else:
                self.door_np.setPos(self.center.x, self.center.y - 5.5, self.center.z + 1.25)
                self.door_np.setH(0.0)
                for b in self.bats:
                    b["np"].show()

    def fill_font_with_water_bucket(self) -> tuple[bool, str]:
        if self.font_buckets >= self.MAX_BUCKETS:
            return False, f"Купіль уже повна ({self.font_buckets}/{self.MAX_BUCKETS} відер)."
        inv = self._get_inventory()
        if not inv or inv.get("water_bucket", 0) <= 0:
            return False, "Потрібне наповнене відро з водою."

        inv["water_bucket"] -= 1
        if inv["water_bucket"] <= 0:
            del inv["water_bucket"]
        inv["bucket"] = inv.get("bucket", 0) + 1

        self.font_buckets += 1
        ratio = self.font_buckets / float(self.MAX_BUCKETS)
        h = 0.12 + 0.34 * ratio
        self.font_water_np.setScale(1.14, 1.14, h)
        self.font_water_np.setZ(0.18 + h * 0.5)
        self.font_water_np.show()
        return True, f"Залито воду у купіль ({self.font_buckets}/{self.MAX_BUCKETS}). Відро порожнє."

    def update(self, now_time: float) -> None:
        self.sync_day_night(force=False)
        if not self.is_daytime:
            for b in self.bats:
                ang = b["phase"] + now_time * b["speed"]
                bx = self.center.x + math.cos(ang) * b["rx"]
                by = self.center.y + math.sin(ang) * b["ry"]
                bz = b["z"] + math.sin(ang * 2.2) * 0.45
                b["np"].setPos(bx, by, bz)
                flap = math.sin(now_time * 16.0 + b["phase"]) * 38.0
                b["lw"].setR(flap)
                b["rw"].setR(-flap)