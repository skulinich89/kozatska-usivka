import textwrap
from ursina import Texture, Entity, Text, Button, color, camera, invoke, destroy, application, mouse, window
from src.graphics.texture_factory import TextureFactory
from src.core.player_state import PlayerState, ITEM_CATALOG, CRAFTING_RECIPES, COOKING_RECIPES, SKILL_LABELS
from src.systems.sound_effects import SoundEffectsManager



def _create_parchment_bg_texture() -> Texture:
    import random
    from PIL import Image, ImageDraw, ImageFilter

    w, h = 512, 768
    img = Image.new("RGBA", (w, h), (212, 189, 152, 255))
    px = img.load()
    rng = random.Random(1210)
    for y in range(h):
        ny = y / float(h - 1)
        for x in range(w):
            nx = x / float(w - 1)
            edge = max(abs(nx - 0.5) * 2.0, abs(ny - 0.5) * 2.0)
            vignette = 1.0 - 0.14 * (edge ** 1.6)
            grain = rng.randint(-10, 10)
            r = max(0, min(255, int(216 * vignette + grain)))
            g = max(0, min(255, int(192 * vignette + grain)))
            b = max(0, min(255, int(152 * vignette + grain)))
            px[x, y] = (r, g, b, 255)

    draw = ImageDraw.Draw(img)
    for cy in (195, 365, 535):
        pts = [(w // 2, cy - 11), (w // 2 + 16, cy), (w // 2, cy + 11), (w // 2 - 16, cy)]
        draw.polygon(pts, fill=(118, 126, 74, 150))

    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    return Texture(img)


def _create_hex_button_texture() -> Texture:
    from PIL import Image, ImageDraw

    w, h = 512, 96
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    tip = 34
    poly = [
        (tip, 8),
        (w - tip, 8),
        (w - 6, h // 2),
        (w - tip, h - 8),
        (tip, h - 8),
        (6, h // 2),
    ]
    shadow_poly = [(x, y + 4) for (x, y) in poly]
    draw.polygon(shadow_poly, fill=(65, 48, 30, 120))
    draw.polygon(poly, fill=(224, 214, 194, 255), outline=(112, 96, 74, 255))
    inner = [
        (tip + 3, 13),
        (w - tip - 3, 13),
        (w - 13, h // 2),
        (tip + 3, 16),
    ]
    draw.polygon(inner, fill=(244, 238, 224, 140))
    return Texture(img)


class GameHUD:
    def __init__(self, event_bus, player_state: PlayerState):
        self.event_bus = event_bus
        self.player_state = player_state

        self.status_text = Text(
            text="Літо | 08:24 | Таляри: 50",
            position=(-0.86, 0.47),
            scale=0.86,
            color=color.rgb(255, 232, 165),
        )
        self.vitals_text = Text(
            text="HP: 100/100 | Стаміна: 100/100 | Броня: 2",
            position=(-0.86, 0.41),
            scale=0.82,
            color=color.rgb(155, 235, 165),
        )
        self.active_slot_text = Text(
            text="Активний слот (Коліщатко миші): Ніж кований (x1)",
            position=(-0.86, 0.355),
            scale=0.80,
            color=color.rgb(135, 215, 255),
        )
        self.quest_scroll_offset = 0
        self._cached_quests = []
        self.quest_text = Text(
            text="Активні квести (поговоріть з NPC [E]):\n• Поки немає прийнятих квестів",
            position=(-0.86, 0.295),
            scale=0.74,
            color=color.white,
        )
        # Кнопки скролінгу активних квестів
        q_up = Button(
            parent=camera.ui,
            text="▲",
            text_color=color.black,
            scale=(0.032, 0.028),
            position=(-0.84, 0.312),
            color=color.rgb(215, 198, 148),
            on_click=lambda: self.scroll_quests(-1),
        )
        q_up.text_entity.color = color.black
        q_dn = Button(
            parent=camera.ui,
            text="▼",
            text_color=color.black,
            scale=(0.032, 0.028),
            position=(-0.80, 0.312),
            color=color.rgb(215, 198, 148),
            on_click=lambda: self.scroll_quests(1),
        )
        q_dn.text_entity.color = color.black

        # Панель діалогу з NPC
        panel_tex = TextureFactory.create_ui_panel_texture(
            rgba=(22, 18, 14, 228),
            border_rgba=(188, 148, 68, 255),
        )
        self.dialogue_panel = Entity(
            parent=camera.ui,
            model="quad",
            scale=(0.88, 0.28),
            position=(0, -0.32),
            texture=panel_tex,
            enabled=False,
        )
        self.dialogue_title = Text(
            parent=self.dialogue_panel,
            text="",
            position=(-0.46, 0.38),
            scale=(1.30, 4.2),
            color=color.rgb(255, 215, 92),
        )
        self.dialogue_body = Text(
            parent=self.dialogue_panel,
            text="",
            position=(-0.46, 0.14),
            scale=(1.08, 3.5),
            color=color.rgb(218, 218, 218),
        )
        self.dialogue_options = Text(
            parent=self.dialogue_panel,
            text="[1] Взяти цей квест    [2] Подивитись інший квест    [Q] Закрити діалог",
            position=(-0.46, -0.34),
            scale=(1.05, 3.4),
            color=color.rgb(255, 224, 112),
        )

        self.notification_text = Text(
            text="",
            position=(0, 0.32),
            origin=(0, 0),
            scale=1.0,
            color=color.rgb(160, 255, 175),
        )
        self.prompt_text = Text(
            text="",
            position=(0, -0.14),
            origin=(0, 0),
            scale=1.05,
            color=color.yellow,
        )
        self._catch_card = None
        self.active_npc_name: str | None = None

        # --- МІНІ-ГРА РИБОЛОВЛІ ---
        fish_panel_tex = TextureFactory.create_ui_panel_texture(
            rgba=(18, 28, 38, 235),
            border_rgba=(112, 188, 224, 255),
        )
        self.fishing_panel = Entity(
            parent=camera.ui,
            model="quad",
            scale=(0.66, 0.28),
            position=(0, 0.04),
            texture=fish_panel_tex,
            enabled=False,
        )
        self.fishing_title = Text(
            parent=self.fishing_panel,
            text="КЛЮЄ! Утримуйте рибу в зеленій зоні!",
            position=(0, 0.36),
            origin=(0, 0),
            scale=(1.35, 3.1),
            color=color.rgb(255, 220, 95),
        )
        self.fishing_hint = Text(
            parent=self.fishing_panel,
            text="Затисніть [Пробіл] або [ЛКМ] щоб тягнути вгору, відпустіть — вниз | [Esc] Скасувати",
            position=(0, -0.36),
            origin=(0, 0),
            scale=(1.02, 2.3),
            color=color.rgb(210, 225, 235),
        )
        bar_bg_tex = TextureFactory.create_solid_texture((24, 58, 86, 255), noise=2)
        zone_tex = TextureFactory.create_solid_texture((64, 198, 88, 255), noise=0)
        fish_dot_tex = TextureFactory.create_solid_texture((245, 178, 42, 255), noise=0)
        prog_bg_tex = TextureFactory.create_solid_texture((45, 45, 48, 255), noise=0)
        prog_fill_tex = TextureFactory.create_solid_texture((86, 215, 112, 255), noise=0)

        Entity(parent=self.fishing_panel, model="quad", scale=(0.82, 0.14), position=(0, 0.08), texture=bar_bg_tex)
        self.fishing_zone_bar = Entity(parent=self.fishing_panel, model="quad", scale=(0.24, 0.14), position=(0, 0.08), texture=zone_tex)
        self.fishing_fish_marker = Entity(parent=self.fishing_panel, model="quad", scale=(0.035, 0.18), position=(0, 0.08), texture=fish_dot_tex)

        Entity(parent=self.fishing_panel, model="quad", scale=(0.82, 0.07), position=(0, -0.14), texture=prog_bg_tex)
        self.fishing_progress_bar = Entity(parent=self.fishing_panel, model="quad", scale=(0.30, 0.07), position=(-0.26, -0.14), texture=prog_fill_tex)

        # --- МЕНЮ ІНВЕНТАРЮ / ЛУТУ (TAB) ---
        inv_tex = TextureFactory.create_ui_panel_texture(
            rgba=(22, 18, 14, 242),
            border_rgba=(188, 148, 68, 255),
        )
        self.inventory_panel = Entity(
            parent=camera.ui,
            model="quad",
            scale=(1.22, 0.82),
            position=(0, 0),
            texture=inv_tex,
            enabled=False,
        )
        Text(
            parent=self.inventory_panel,
            text="ІНВЕНТАР ТА ХАРАКТЕРИСТИКИ КОЗАКА (Закрити: TAB або Esc)",
            position=(0, 0.45),
            origin=(0, 0),
            scale=(1.30, 1.8),
            color=color.rgb(255, 215, 95),
        )
        self.inv_tab = "items"  # 'items' або 'skills'
        tab_items_btn = Button(
            parent=self.inventory_panel, text="Вкладка: Інвентар", text_color=color.black,
            scale=(0.24, 0.055), position=(-0.22, 0.39), color=color.rgb(235, 205, 125),
            on_click=lambda: self.switch_inv_tab("items"),
        )
        tab_items_btn.text_entity.color = color.black
        tab_skills_btn = Button(
            parent=self.inventory_panel, text="Вкладка: Навички (10)", text_color=color.black,
            scale=(0.26, 0.055), position=(0.12, 0.39), color=color.rgb(178, 214, 235),
            on_click=lambda: self.switch_inv_tab("skills"),
        )
        tab_skills_btn.text_entity.color = color.black

        self.inv_stats_text = Text(
            parent=self.inventory_panel,
            text="",
            position=(-0.47, 0.31),
            scale=(0.84, 1.20),
            color=color.rgb(185, 232, 185),
        )
        self.skills_display_text = Text(
            parent=self.inventory_panel,
            text="",
            position=(-0.47, 0.22),
            scale=(0.95, 1.35),
            color=color.rgb(238, 232, 212),
            enabled=False,
        )
        self.inv_buttons: list[Button] = []

        # --- МЕНЮ ТОРГІВЛІ В ЯТКАХ (КУПІВЛЯ ТА ПРОДАЖ) ---
        self.trade_panel = Entity(
            parent=camera.ui,
            model="quad",
            scale=(1.26, 0.84),
            position=(0, 0),
            texture=inv_tex,
            enabled=False,
        )
        self.trade_title = Text(
            parent=self.trade_panel,
            text="ТОРГІВЛЯ НА ЯРМАРКУ (Закрити: Esc або Q)",
            position=(0, 0.45),
            origin=(0, 0),
            scale=(1.30, 1.8),
            color=color.rgb(255, 215, 95),
        )
        self.trade_gold_text = Text(
            parent=self.trade_panel,
            text="",
            position=(-0.47, 0.37),
            scale=(0.92, 1.35),
            color=color.rgb(255, 232, 140),
        )
        Text(
            parent=self.trade_panel,
            text="КУПИТИ У ЯТЦІ (оновлюється кожні 20 ігр. хв):",
            position=(-0.47, 0.30),
            scale=(0.86, 1.25),
            color=color.rgb(155, 225, 165),
        )
        Text(
            parent=self.trade_panel,
            text="ПРОДАТИ З ІНВЕНТАРЮ:",
            position=(0.04, 0.30),
            scale=(0.86, 1.25),
            color=color.rgb(245, 195, 125),
        )
        self.trade_buttons: list[Button] = []
        self._current_stall = None
        self.trade_buy_offset = 0
        self.trade_sell_offset = 0

        # Кнопки скролінгу товарів ятки (ліва та права колонки)
        b_up = Button(
            parent=self.trade_panel, text="▲ Вгору", text_color=color.black,
            scale=(0.14, 0.045), position=(-0.10, 0.31), color=color.rgb(205, 225, 195),
            on_click=lambda: self.scroll_trade_buy(-1),
        )
        b_up.text_entity.color = color.black
        b_dn = Button(
            parent=self.trade_panel, text="▼ Вниз", text_color=color.black,
            scale=(0.14, 0.045), position=(-0.10, -0.45), color=color.rgb(205, 225, 195),
            on_click=lambda: self.scroll_trade_buy(1),
        )
        b_dn.text_entity.color = color.black

        s_up = Button(
            parent=self.trade_panel, text="▲ Вгору", text_color=color.black,
            scale=(0.14, 0.045), position=(0.39, 0.31), color=color.rgb(235, 215, 185),
            on_click=lambda: self.scroll_trade_sell(-1),
        )
        s_up.text_entity.color = color.black
        s_dn = Button(
            parent=self.trade_panel, text="▼ Вниз", text_color=color.black,
            scale=(0.14, 0.045), position=(0.39, -0.45), color=color.rgb(235, 215, 185),
            on_click=lambda: self.scroll_trade_sell(1),
        )
        s_dn.text_entity.color = color.black

        # --- СКРИНЯ У СТИЛІ VALHEIM (ПЕРЕНОС ТА ПЕРЕТЯГУВАННЯ РЕЧЕЙ) ---
        self.chest_panel = Entity(
            parent=camera.ui,
            model="quad",
            scale=(1.28, 0.84),
            position=(0, 0),
            texture=inv_tex,
            enabled=False,
        )
        Text(
            parent=self.chest_panel,
            text="СКРИНЯ У ХАТІ (Перетягуйте або натисніть предмет для переносу | Закрити: E або Esc)",
            position=(0, 0.45),
            origin=(0, 0),
            scale=(1.22, 1.75),
            color=color.rgb(255, 215, 95),
        )
        Text(
            parent=self.chest_panel,
            text="ІНВЕНТАР КОЗАКА (перетягніть праворуч у скриню):",
            position=(-0.47, 0.36),
            scale=(0.86, 1.25),
            color=color.rgb(165, 225, 175),
        )
        Text(
            parent=self.chest_panel,
            text="ВМІСТ СКРИНІ (перетягніть ліворуч в інвентар):",
            position=(0.03, 0.36),
            scale=(0.86, 1.25),
            color=color.rgb(245, 205, 130),
        )
        self.chest_drag_badge = Text(
            parent=camera.ui,
            text="",
            position=(0, 0),
            origin=(0, 0),
            scale=0.88,
            color=color.rgb(255, 236, 140),
            enabled=False,
        )
        self.chest_buttons: list[Button] = []
        self._dragging_chest_item: tuple[str, str] | None = None

        # --- МЕНЮ ПЕЧІ (ГОТУВАННЯ ЇЖІ З ДРОВ ТА ІНГРЕДІЄНТІВ) ---
        self.cook_panel = Entity(
            parent=camera.ui,
            model="quad",
            scale=(1.16, 0.74),
            position=(0, 0),
            texture=inv_tex,
            enabled=False,
        )
        Text(
            parent=self.cook_panel,
            text="ПІЧ У ХАТІ — ПРИГОТУВАННЯ СТРАВ (Закрити: Esc або Q)",
            position=(0, 0.42),
            origin=(0, 0),
            scale=(1.35, 1.9),
            color=color.rgb(255, 215, 95),
        )
        self.cook_res_text = Text(
            parent=self.cook_panel,
            text="",
            position=(-0.46, 0.33),
            scale=(0.88, 1.30),
            color=color.rgb(175, 235, 175),
        )
        self.cook_buttons: list[Button] = []

        # --- МЕНЮ КРАФТУ НАЙПРОСТІШИХ ІНСТРУМЕНТІВ ([K]) ---
        self.craft_panel = Entity(
            parent=camera.ui,
            model="quad",
            scale=(1.12, 0.72),
            position=(0, 0),
            texture=inv_tex,
            enabled=False,
        )
        Text(
            parent=self.craft_panel,
            text="КРАФТ ІНСТРУМЕНТІВ (Закрити: K або Esc)",
            position=(0, 0.42),
            origin=(0, 0),
            scale=(1.40, 2.0),
            color=color.rgb(255, 215, 95),
        )
        self.craft_res_text = Text(
            parent=self.craft_panel,
            text="",
            position=(-0.46, 0.33),
            scale=(0.90, 1.35),
            color=color.rgb(175, 235, 175),
        )
        self.craft_buttons: list[Button] = []

        # --- МЕНЮ ПАУЗИ (ESC) ЗА РЕФЕРЕНСОМ ---
        parchment_tex = _create_parchment_bg_texture()
        hex_btn_tex = _create_hex_button_texture()
        audio_box_tex = TextureFactory.create_ui_panel_texture(
            rgba=(226, 214, 190, 252),
            border_rgba=(126, 102, 72, 255),
        )

        self.pause_menu = Entity(
            parent=camera.ui,
            model="quad",
            scale=(0.62, 0.92),
            position=(0, 0),
            texture=parchment_tex,
            enabled=False,
        )

        # Компенсуємо scale=(0.62, 0.92) батьківського pause_menu для великого читабельного тексту
        hex_text_scale = (1.65 / 0.62, (1.55 / 0.92) * 6.0)

        def _make_static_hex_button(label: str, y_pos: float, handler):
            btn = Button(
                parent=self.pause_menu,
                text=label,
                text_color=color.black,
                model="quad",
                texture=hex_btn_tex,
                color=color.white,
                highlight_color=color.white,
                pressed_color=color.white,
                scale=(0.88, 0.115),
                position=(0, y_pos),
                z=-0.02,
                on_click=handler,
            )
            btn.highlight_scale = 1.0
            btn.pressed_scale = 1.0
            if btn.text_entity is not None:
                btn.text_entity.color = color.black
                btn.text_entity.scale = hex_text_scale
                btn.text_entity.z = -0.03

            def _on_enter(b=btn):
                b.scale = (0.88, 0.115)
                if b.text_entity is not None:
                    b.text_entity.color = color.rgb(195, 32, 32)
                    b.text_entity.scale = hex_text_scale

            def _on_exit(b=btn):
                b.scale = (0.88, 0.115)
                if b.text_entity is not None:
                    b.text_entity.color = color.black
                    b.text_entity.scale = hex_text_scale

            btn.on_mouse_enter = _on_enter
            btn.on_mouse_exit = _on_exit
            return btn

        def _make_static_small_button(label: str, pos: tuple[float, float], sc: tuple[float, float], bg_col, handler):
            is_pm = label in ("+", "-")
            pm_mult = 2.0 if is_pm else (2.0 if label.upper() == "X" else 1.0)
            b = Button(
                parent=self._pause_audio_box,
                text=label,
                text_color=color.black,
                scale=sc,
                position=pos,
                z=-0.05,
                color=bg_col,
                highlight_color=bg_col,
                pressed_color=bg_col,
                on_click=handler,
            )
            b.highlight_scale = 1.0
            b.pressed_scale = 1.0
            if b.text_entity is not None:
                b.text_entity.color = color.black
                b.text_entity.scale = ((1.35 / sc[0]) * pm_mult, (1.35 / sc[1]) * pm_mult)
                b.text_entity.z = -0.06

            def _enter(btn_ref=b, fixed_sc=sc):
                btn_ref.scale = fixed_sc
                if btn_ref.text_entity is not None:
                    btn_ref.text_entity.color = color.rgb(195, 32, 32)
                    btn_ref.text_entity.scale = ((1.35 / fixed_sc[0]) * pm_mult, (1.35 / fixed_sc[1]) * pm_mult)

            def _exit(btn_ref=b, fixed_sc=sc):
                btn_ref.scale = fixed_sc
                if btn_ref.text_entity is not None:
                    btn_ref.text_entity.color = color.black
                    btn_ref.text_entity.scale = ((1.35 / fixed_sc[0]) * pm_mult, (1.35 / fixed_sc[1]) * pm_mult)

            b.on_mouse_enter = _enter
            b.on_mouse_exit = _exit
            return b

        _make_static_hex_button("Продовжити гру (Esc)", 0.36, self.toggle_pause_menu)
        _make_static_hex_button("Повний екран (Alt+Enter)", 0.21, self.toggle_fullscreen)
        _make_static_hex_button("Вийти з гри", 0.06, application.quit)

        box_w, box_h = 0.90, 0.45
        self._pause_audio_box = Entity(
            parent=self.pause_menu,
            model="quad",
            texture=audio_box_tex,
            color=color.white,
            scale=(box_w, box_h),
            position=(0, -0.24),
            z=-0.02,
            enabled=True,
        )

        # Компенсуємо scale pause_menu і _pause_audio_box для чіткого великого шрифту
        base_sx = 1.0 / (0.62 * box_w)
        base_sy = 1.0 / (0.92 * box_h)

        Text(
            parent=self._pause_audio_box,
            text="Налаштування аудіо",
            position=(0, 0.38),
            z=-0.05,
            origin=(0, 0),
            scale=(1.22 * base_sx, 1.22 * base_sy),
            color=color.black,
        )

        self._master_vol_label = Text(
            parent=self._pause_audio_box,
            text="",
            position=(-0.45, 0.14),
            z=-0.05,
            origin=(-0.5, 0),
            scale=(1.04 * base_sx, 1.04 * base_sy),
            color=color.black,
        )
        _make_static_small_button("-", (0.25, 0.14), (0.09, 0.14), color.rgb(245, 240, 230), lambda: self._adjust_audio("master", -0.1))
        _make_static_small_button("+", (0.37, 0.14), (0.09, 0.14), color.rgb(245, 240, 230), lambda: self._adjust_audio("master", 0.1))

        self._sfx_vol_label = Text(
            parent=self._pause_audio_box,
            text="",
            position=(-0.45, -0.07),
            z=-0.05,
            origin=(-0.5, 0),
            scale=(1.04 * base_sx, 1.04 * base_sy),
            color=color.black,
        )
        _make_static_small_button("-", (0.25, -0.07), (0.09, 0.14), color.rgb(245, 240, 230), lambda: self._adjust_audio("sfx", -0.1))
        _make_static_small_button("+", (0.37, -0.07), (0.09, 0.14), color.rgb(245, 240, 230), lambda: self._adjust_audio("sfx", 0.1))

        self._music_vol_label = Text(
            parent=self._pause_audio_box,
            text="",
            position=(-0.45, -0.28),
            z=-0.05,
            origin=(-0.5, 0),
            scale=(1.04 * base_sx, 1.04 * base_sy),
            color=color.black,
        )
        self._music_checkbox_btn = _make_static_small_button(
            "X", (0.13, -0.28), (0.08, 0.14), color.rgb(245, 240, 230), self._toggle_music_checkbox
        )
        _make_static_small_button("-", (0.25, -0.28), (0.09, 0.14), color.rgb(245, 240, 230), lambda: self._adjust_audio("music", -0.1))
        _make_static_small_button("+", (0.37, -0.28), (0.09, 0.14), color.rgb(245, 240, 230), lambda: self._adjust_audio("music", 0.1))
        self._refresh_audio_labels()

        event_bus.subscribe("FISH_CAUGHT", self.show_fish_catch_card)
        event_bus.subscribe("QUEST_UPDATED", self.render_quests)
        event_bus.subscribe("NOTIFY", self.show_notification)
        event_bus.subscribe("INVENTORY_CHANGED", self._on_inventory_changed)
        event_bus.subscribe("OPEN_TRADE_MENU", self.open_trade_menu)
        event_bus.subscribe("OPEN_COOK_MENU", self.open_cook_menu)
        event_bus.subscribe("OPEN_CHEST_MENU", self.open_chest_menu)

    @property
    def is_any_modal_open(self) -> bool:
        return (
            self.pause_menu.enabled
            or self.inventory_panel.enabled
            or self.trade_panel.enabled
            or self.craft_panel.enabled
            or self.cook_panel.enabled
            or self.chest_panel.enabled
            or self.fishing_panel.enabled
        )

    def _sync_mouse_lock(self):
        lock = not (self.pause_menu.enabled or self.inventory_panel.enabled or self.trade_panel.enabled or self.craft_panel.enabled or self.cook_panel.enabled or self.chest_panel.enabled)
        mouse.locked = lock
        mouse.visible = not lock

    def toggle_fullscreen(self):
        window.fullscreen = not window.fullscreen

    def _refresh_audio_labels(self):
        m_pct = int(round(SoundEffectsManager.master_volume * 100))
        s_pct = int(round(SoundEffectsManager.sfx_volume * 100))
        mu_pct = int(round(SoundEffectsManager.music_volume * 100))
        self._master_vol_label.text = f"Загальна гучність: {m_pct}%"
        self._sfx_vol_label.text = f"Гучність ефектів: {s_pct}%"
        self._music_vol_label.text = f"Гучність музики: {mu_pct}%"
        if hasattr(self, "_music_checkbox_btn") and self._music_checkbox_btn is not None:
            chk_txt = "X" if SoundEffectsManager.music_enabled else " "
            self._music_checkbox_btn.text = chk_txt
            _x_scale_synced = True
            if self._music_checkbox_btn.text_entity is not None:
                self._music_checkbox_btn.text = chk_txt
                self._music_checkbox_btn.text_entity.color = color.black

    def _adjust_audio(self, channel: str, delta: float):
        if channel == "master":
            SoundEffectsManager.set_volumes(master=SoundEffectsManager.master_volume + delta)
        elif channel == "sfx":
            SoundEffectsManager.set_volumes(sfx=SoundEffectsManager.sfx_volume + delta)
        elif channel == "music":
            SoundEffectsManager.set_volumes(music=SoundEffectsManager.music_volume + delta)
        self._refresh_audio_labels()

    def _toggle_music_checkbox(self):
        SoundEffectsManager.set_volumes(music_enabled=not SoundEffectsManager.music_enabled)
        self._refresh_audio_labels()

    def _toggle_pause_audio_panel(self):
        if hasattr(self, "_pause_audio_box") and self._pause_audio_box is not None:
            self._pause_audio_box.enabled = not self._pause_audio_box.enabled
            if self._pause_audio_box.enabled:
                self._refresh_audio_labels()

    def toggle_pause_menu(self):
        self.pause_menu.enabled = not self.pause_menu.enabled
        if self.pause_menu.enabled:
            self._refresh_audio_labels()
        self._sync_mouse_lock()

    def toggle_craft_menu(self):
        if self.pause_menu.enabled or self.inventory_panel.enabled or self.trade_panel.enabled or self.fishing_panel.enabled:
            return
        self.craft_panel.enabled = not self.craft_panel.enabled
        if self.craft_panel.enabled:
            self.refresh_craft_ui()
        self._sync_mouse_lock()

    def refresh_craft_ui(self):
        ps = self.player_state
        wood_c = ps.inventory.get("wood", 0)
        hay_c = ps.inventory.get("hay", 0)
        scrap_c = ps.inventory.get("iron_scrap", 0)
        self.craft_res_text.text = f"Ваші ресурси: Дрова={wood_c} | Сіно={hay_c} | Брухт заліза={scrap_c}"

        for b in self.craft_buttons:
            destroy(b)
        self.craft_buttons.clear()

        for idx, rec in enumerate(CRAFTING_RECIPES):
            by = 0.20 - idx * 0.115
            can_do = ps.can_craft(rec)
            btn_col = color.rgb(176, 224, 172) if can_do else color.rgb(185, 178, 168)
            btn = Button(
                parent=self.craft_panel,
                text=f"Скрафтити: {rec.description}",
                text_color=color.black,
                scale=(0.88, 0.085),
                position=(0, by),
                color=btn_col,
                on_click=lambda r=rec: self._do_craft(r),
            )
            btn.text_entity.color = color.black
            btn.text_entity.scale = (1.28, 5.5)
            self.craft_buttons.append(btn)

    def _do_craft(self, recipe):
        ok, msg = self.player_state.craft_recipe(recipe)
        self.show_notification(msg)
        if self.craft_panel.enabled:
            self.refresh_craft_ui()

    def toggle_inventory(self):
        if self.pause_menu.enabled or self.trade_panel.enabled or self.fishing_panel.enabled:
            return
        self.inventory_panel.enabled = not self.inventory_panel.enabled
        if self.inventory_panel.enabled:
            self.refresh_inventory_ui()
        if self.craft_panel.enabled:
            self.refresh_craft_ui()
        self._sync_mouse_lock()

    def _on_inventory_changed(self, _):
        self.update_active_slot_hud()
        if self.inventory_panel.enabled:
            self.refresh_inventory_ui()
        if self.craft_panel.enabled:
            self.refresh_craft_ui()
        if self.trade_panel.enabled and self._current_stall:
            self.refresh_trade_ui()

    def update_active_slot_hud(self):
        sel_id = self.player_state.selected_item_id
        if not sel_id:
            self.active_slot_text.text = "Активний слот (Коліщатко): Порожньо"
            return
        item = ITEM_CATALOG[sel_id]
        qty = self.player_state.inventory.get(sel_id, 0)
        hint = ""
        if item.category == "weapon":
            hint = f" [Зброя: урон {self.player_state.attack_damage} — ЛКМ/E бити]"
        elif item.category == "food" or item.hp_restore > 0:
            hint = f" [Їжа: +{item.hp_restore}HP/+{item.stamina_restore}ST — ЛКМ з'їсти]"
        self.active_slot_text.text = f"Активний слот (Коліщатко): {item.name} (x{qty}){hint}"

    def switch_inv_tab(self, tab_name: str):
        self.inv_tab = tab_name
        self.refresh_inventory_ui()

    def open_chest_menu(self, _=None):
        if self.pause_menu.enabled or self.inventory_panel.enabled or self.trade_panel.enabled or self.craft_panel.enabled or self.cook_panel.enabled:
            return
        self.chest_panel.enabled = True
        self._dragging_chest_item = None
        self.chest_drag_badge.enabled = False
        self.refresh_chest_ui()
        self._sync_mouse_lock()

    def close_chest_menu(self):
        self.chest_panel.enabled = False
        self._dragging_chest_item = None
        self.chest_drag_badge.enabled = False
        self._sync_mouse_lock()

    def update_chest_drag_visual(self):
        if not self.chest_panel.enabled:
            self.chest_drag_badge.enabled = False
            return
        if self._dragging_chest_item:
            _, iid = self._dragging_chest_item
            iname = ITEM_CATALOG[iid].name if iid in ITEM_CATALOG else iid
            self.chest_drag_badge.text = f"Перетягується: {iname}"
            self.chest_drag_badge.position = (mouse.x, mouse.y)
            self.chest_drag_badge.enabled = True
        else:
            self.chest_drag_badge.enabled = False

    def _begin_chest_drag(self, source: str, item_id: str):
        self._dragging_chest_item = (source, item_id)
        self.update_chest_drag_visual()

    def finish_chest_drag_on_release(self):
        if not self.chest_panel.enabled or not self._dragging_chest_item:
            return
        src, item_id = self._dragging_chest_item
        self._dragging_chest_item = None
        self.chest_drag_badge.enabled = False

        if src == "inv" and mouse.x > 0.02:
            self._move_inv_to_chest(item_id)
        elif src == "chest" and mouse.x < -0.02:
            self._move_chest_to_inv(item_id)

    def _move_inv_to_chest(self, item_id: str):
        qty = self.player_state.inventory.get(item_id, 0)
        if qty <= 0:
            return
        self.player_state.inventory[item_id] = qty - 1
        if self.player_state.inventory[item_id] <= 0:
            del self.player_state.inventory[item_id]
            if item_id in self.player_state.equipped_gear:
                self.player_state.equipped_gear.remove(item_id)
        self.player_state.chest_storage[item_id] = self.player_state.chest_storage.get(item_id, 0) + 1
        self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
        self.refresh_chest_ui()

    def _move_chest_to_inv(self, item_id: str):
        qty = self.player_state.chest_storage.get(item_id, 0)
        if qty <= 0:
            return
        self.player_state.chest_storage[item_id] = qty - 1
        if self.player_state.chest_storage[item_id] <= 0:
            del self.player_state.chest_storage[item_id]
        self.player_state.inventory[item_id] = self.player_state.inventory.get(item_id, 0) + 1
        self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
        self.refresh_chest_ui()

    def refresh_chest_ui(self):
        for b in self.chest_buttons:
            destroy(b)
        self.chest_buttons.clear()

        ps = self.player_state
        inv_items = [(k, v) for k, v in ps.inventory.items() if v > 0 and k in ITEM_CATALOG]
        for idx, (item_id, qty) in enumerate(inv_items[:8]):
            iname = ITEM_CATALOG[item_id].name
            by = 0.25 - idx * 0.082
            btn = Button(
                parent=self.chest_panel,
                text=f"{iname} (x{qty}) -> [Перетягни або клік]",
                text_color=color.black,
                scale=(0.46, 0.066),
                position=(-0.24, by),
                color=color.rgb(184, 222, 184),
                on_click=lambda iid=item_id: self._move_inv_to_chest(iid),
            )
            btn.on_mouse_down = lambda s="inv", iid=item_id: self._begin_chest_drag(s, iid)
            btn.text_entity.color = color.black
            btn.text_entity.scale = (1.22, 5.8)
            self.chest_buttons.append(btn)

        chest_items = [(k, v) for k, v in ps.chest_storage.items() if v > 0 and k in ITEM_CATALOG]
        for idx, (item_id, qty) in enumerate(chest_items[:8]):
            iname = ITEM_CATALOG[item_id].name
            by = 0.25 - idx * 0.082
            btn = Button(
                parent=self.chest_panel,
                text=f"<- {iname} (x{qty}) [Перетягни або клік]",
                text_color=color.black,
                scale=(0.46, 0.066),
                position=(0.25, by),
                color=color.rgb(236, 208, 156),
                on_click=lambda iid=item_id: self._move_chest_to_inv(iid),
            )
            btn.on_mouse_down = lambda s="chest", iid=item_id: self._begin_chest_drag(s, iid)
            btn.text_entity.color = color.black
            btn.text_entity.scale = (1.22, 5.8)
            self.chest_buttons.append(btn)

    def open_cook_menu(self, _=None):
        if self.pause_menu.enabled or self.inventory_panel.enabled or self.trade_panel.enabled or self.craft_panel.enabled:
            return
        self.cook_panel.enabled = True
        self.refresh_cook_ui()
        self._sync_mouse_lock()

    def close_cook_menu(self):
        self.cook_panel.enabled = False
        self._sync_mouse_lock()

    def refresh_cook_ui(self):
        ps = self.player_state
        w_cnt = ps.inventory.get("wood", 0)
        e_cnt = ps.inventory.get("egg", 0)
        f_cnt = ps.inventory.get("fish", 0)
        wh_cnt = ps.inventory.get("wheat", 0)
        po_cnt = ps.inventory.get("poppy", 0)
        mi_cnt = ps.inventory.get("millet", 0)
        be_cnt = ps.inventory.get("beef", 0)
        ap_cnt = ps.inventory.get("apple", 0)
        self.cook_res_text.text = (
            f"Дрова={w_cnt} | Яйця={e_cnt} | Риба={f_cnt} | Пшениця={wh_cnt} | Мак={po_cnt} | Просо={mi_cnt} | Яловичина={be_cnt} | Яблука={ap_cnt}"
        )
        for b in self.cook_buttons:
            destroy(b)
        self.cook_buttons.clear()

        for idx, rec in enumerate(COOKING_RECIPES):
            by = 0.20 - idx * 0.115
            can_do = ps.can_cook(rec)
            btn = Button(
                parent=self.cook_panel,
                text=f"Зготувати: {rec.label}",
                text_color=color.black,
                scale=(0.90, 0.085),
                position=(0, by),
                color=color.rgb(182, 224, 174) if can_do else color.rgb(185, 178, 168),
                on_click=lambda r=rec: self._do_cook(r),
            )
            btn.text_entity.color = color.black
            btn.text_entity.scale = (1.25, 5.5)
            self.cook_buttons.append(btn)

    def _do_cook(self, recipe):
        ok, msg = self.player_state.cook_recipe(recipe)
        self.show_notification(msg)
        if self.cook_panel.enabled:
            self.refresh_cook_ui()

    def refresh_inventory_ui(self):
        ps = self.player_state
        w_name = ITEM_CATALOG[ps.equipped_weapon].name if ps.equipped_weapon in ITEM_CATALOG else "Немає"
        gear_names = ", ".join(ITEM_CATALOG[g].name for g in ps.equipped_gear if g in ITEM_CATALOG) or "Немає"
        self.inv_stats_text.text = (
            f"Таляри: {ps.talers} | HP: {int(ps.hp)}/{ps.max_hp} | Стаміна: {int(ps.stamina)}/{ps.max_stamina} | Броня: {ps.armor} | Урон: {ps.attack_damage}\n"
            f"Зброя в руках: {w_name}   |   Спорядження: {gear_names}"
        )

        for b in self.inv_buttons:
            destroy(b)
        self.inv_buttons.clear()

        if self.inv_tab == "skills":
            self.skills_display_text.enabled = True
            lines = []
            for sk_key, sk_label in SKILL_LABELS.items():
                lvl = ps.get_skill_level(sk_key)
                xp_val = ps.skill_xp.get(sk_key, 0.0)
                prog_in_lvl = int(xp_val % 25.0)
                lines.append(f"• {sk_label}: Рівень {lvl}  (Досвід: {prog_in_lvl}/25 XP до наступного рівня)")
            self.skills_display_text.text = "\n".join(lines)
            return

        self.skills_display_text.enabled = False
        items = [(k, v) for k, v in ps.inventory.items() if v > 0 and k in ITEM_CATALOG]
        for idx, (item_id, qty) in enumerate(items[:16]):
            item = ITEM_CATALOG[item_id]
            col = idx % 2
            row = idx // 2
            bx = -0.24 if col == 0 else 0.24
            by = 0.14 - row * 0.078

            action_lbl = ""
            if item.category == "food" or item.hp_restore > 0:
                action_lbl = f" [З'їсти: +{item.hp_restore}HP/+{item.stamina_restore}ST]"
            elif item.category == "weapon":
                action_lbl = " [В РУКАХ]" if ps.equipped_weapon == item_id else " [Взяти в руки]"
            elif item.category == "gear":
                action_lbl = " [ОДЯГНЕНО]" if item_id in ps.equipped_gear else " [Одягнути]"

            btn = Button(
                parent=self.inventory_panel,
                text=f"{item.name} (x{qty}){action_lbl}",
                text_color=color.black,
                scale=(0.45, 0.064),
                position=(bx, by),
                color=color.rgb(218, 206, 178),
                on_click=lambda iid=item_id: self._handle_inv_click(iid),
            )
            btn.text_entity.color = color.black
            btn.text_entity.scale = (1.30, 6.0)
            self.inv_buttons.append(btn)

    def _handle_inv_click(self, item_id: str):
        msg = self.player_state.use_or_equip(item_id)
        self.show_notification(msg)

    def scroll_trade_buy(self, delta: int):
        if not self._current_stall:
            return
        available_goods = [iid for iid, cnt in self._current_stall.current_stock.items() if cnt > 0 and iid in ITEM_CATALOG]
        max_off = max(0, len(available_goods) - 7)
        self.trade_buy_offset = max(0, min(max_off, self.trade_buy_offset + delta))
        self.refresh_trade_ui()

    def scroll_trade_sell(self, delta: int):
        ps = self.player_state
        sellable = [k for k, v in ps.inventory.items() if v > 0 and k in ITEM_CATALOG and k != ps.equipped_weapon]
        max_off = max(0, len(sellable) - 7)
        self.trade_sell_offset = max(0, min(max_off, self.trade_sell_offset + delta))
        self.refresh_trade_ui()

    def open_trade_menu(self, stall):
        self._current_stall = stall
        self.trade_buy_offset = 0
        self.trade_sell_offset = 0
        self.trade_title.text = f"{stall.title} — Купівля та Продаж (Коліщатко / ▲▼ для скролу)"
        self.trade_panel.enabled = True
        self.refresh_trade_ui()
        self._sync_mouse_lock()

    def close_trade_menu(self):
        self.trade_panel.enabled = False
        self._current_stall = None
        self._sync_mouse_lock()

    def refresh_trade_ui(self):
        if not self._current_stall:
            return
        ps = self.player_state
        total_avail = sum(self._current_stall.current_stock.values())
        self.trade_gold_text.text = f"Ваші таляри: {ps.talers} тал.   |   Товарів у ятці: {total_avail} од."

        for b in self.trade_buttons:
            destroy(b)
        self.trade_buttons.clear()

        available_goods = [(iid, cnt) for iid, cnt in self._current_stall.current_stock.items() if cnt > 0 and iid in ITEM_CATALOG]
        max_buy_off = max(0, len(available_goods) - 7)
        self.trade_buy_offset = min(self.trade_buy_offset, max_buy_off)
        visible_buy = available_goods[self.trade_buy_offset : self.trade_buy_offset + 7]

        for idx, (item_id, stock_qty) in enumerate(visible_buy):
            item = ITEM_CATALOG[item_id]
            by = 0.21 - idx * 0.084
            btn = Button(
                parent=self.trade_panel,
                text=f"Купити: {item.name} [залиш. {stock_qty}] — {item.buy_price} тал.",
                text_color=color.black,
                scale=(0.47, 0.068),
                position=(-0.24, by),
                color=color.rgb(178, 224, 178),
                on_click=lambda iid=item_id: self._buy_item(iid),
            )
            btn.text_entity.color = color.black
            btn.text_entity.scale = (1.22, 5.8)
            self.trade_buttons.append(btn)

        sellable = [(k, v) for k, v in ps.inventory.items() if v > 0 and k in ITEM_CATALOG and k != ps.equipped_weapon]
        max_sell_off = max(0, len(sellable) - 7)
        self.trade_sell_offset = min(self.trade_sell_offset, max_sell_off)
        visible_sell = sellable[self.trade_sell_offset : self.trade_sell_offset + 7]

        for idx, (item_id, qty) in enumerate(visible_sell):
            item = ITEM_CATALOG[item_id]
            by = 0.21 - idx * 0.084
            btn = Button(
                parent=self.trade_panel,
                text=f"Продати: {item.name} (x{qty}) — +{item.sell_price} тал.",
                text_color=color.black,
                scale=(0.47, 0.068),
                position=(0.25, by),
                color=color.rgb(236, 206, 158),
                on_click=lambda iid=item_id: self._sell_item(iid),
            )
            btn.text_entity.color = color.black
            btn.text_entity.scale = (1.22, 5.8)
            self.trade_buttons.append(btn)

    def _buy_item(self, item_id: str):
        if not self._current_stall:
            return
        stock_qty = self._current_stall.current_stock.get(item_id, 0)
        if stock_qty <= 0:
            self.show_notification("Цей товар закінчився у ятці!")
            return
        item = ITEM_CATALOG[item_id]
        if self.player_state.talers < item.buy_price:
            self.show_notification(f"Бракує талярів! Потрібно {item.buy_price} тал.")
            return
        self.player_state.talers -= item.buy_price
        self._current_stall.current_stock[item_id] = stock_qty - 1
        self.player_state.add_item(item_id, 1)
        self.show_notification(f"Куплено: {item.name} (-{item.buy_price} тал.)!")

    def _sell_item(self, item_id: str):
        qty = self.player_state.inventory.get(item_id, 0)
        if qty <= 0:
            return
        item = ITEM_CATALOG[item_id]
        self.player_state.inventory[item_id] = qty - 1
        if self.player_state.inventory[item_id] <= 0:
            del self.player_state.inventory[item_id]
            if item_id in self.player_state.equipped_gear:
                self.player_state.equipped_gear.remove(item_id)
        self.player_state.talers += item.sell_price
        if self._current_stall:
            self._current_stall.current_stock[item_id] = self._current_stall.current_stock.get(item_id, 0) + 1
        self.event_bus.publish("INVENTORY_CHANGED", self.player_state)
        self.show_notification(f"Продано: {item.name} (+{item.sell_price} тал.)!")

    def update_fishing_minigame_ui(self, session):
        if not session:
            self.fishing_panel.enabled = False
            return
        self.fishing_panel.enabled = True
        self.fishing_title.text = (
            f"На гачку: {session.target_species.name} (Рідкість: {'★' * session.target_species.rarity}) | "
            f"Навик риболовлі: {session.fishing_skill}"
        )
        self.fishing_zone_bar.scale_x = 0.82 * session.zone_width
        self.fishing_zone_bar.x = -0.41 + session.zone_pos * 0.82
        self.fishing_fish_marker.x = -0.41 + session.fish_pos * 0.82
        w = max(0.01, 0.82 * session.progress)
        self.fishing_progress_bar.scale_x = w
        self.fishing_progress_bar.x = -0.41 + w / 2

    def show_dialogue(self, npc_name: str, speaker_title: str, text: str, options_hint: str):
        self.active_npc_name = npc_name
        self.dialogue_title.text = speaker_title
        self.dialogue_body.text = textwrap.fill(text, width=64)
        self.dialogue_options.text = options_hint
        self.dialogue_panel.enabled = True

    def close_dialogue(self):
        self.active_npc_name = None
        self.dialogue_panel.enabled = False

    def show_notification(self, message: str):
        self.notification_text.text = message
        invoke(self._clear_notification, delay=3.8)

    def _clear_notification(self):
        self.notification_text.text = ""

    def scroll_quests(self, delta: int):
        max_off = max(0, len(self._cached_quests) - 4)
        self.quest_scroll_offset = max(0, min(max_off, self.quest_scroll_offset + delta))
        self.render_quests(self._cached_quests)

    def render_quests(self, quests):
        self._cached_quests = list(quests)
        if not self._cached_quests:
            self.quest_scroll_offset = 0
            self.quest_text.text = "      Активні квести (поговоріть з NPC [E]):\n• Поки немає прийнятих квестів"
            return
        max_off = max(0, len(self._cached_quests) - 4)
        self.quest_scroll_offset = min(self.quest_scroll_offset, max_off)
        visible = self._cached_quests[self.quest_scroll_offset : self.quest_scroll_offset + 4]
        lines = [f"      Активні квести ({self.quest_scroll_offset + 1}-{self.quest_scroll_offset + len(visible)} із {len(self._cached_quests)}):"]
        for q in visible:
            mark = "[ГОТОВО — здайте NPC!]" if q.completed else f"[{q.current_count}/{q.required_count}]"
            lines.append(f"• {q.title} ({q.giver}): {mark} (+{q.reward_talers} тал.)")
        self.quest_text.text = "\n".join(lines)

    def show_fish_catch_card(self, caught_fish):
        if self._catch_card:
            destroy(self._catch_card)

        card_tex = TextureFactory.create_ui_panel_texture(
            rgba=(30, 22, 15, 238),
            border_rgba=(212, 168, 64, 255),
        )
        self._catch_card = Entity(
            parent=camera.ui,
            model="quad",
            scale=(0.56, 0.34),
            position=(0, 0.08),
            texture=card_tex,
        )
        Entity(
            parent=self._catch_card,
            model="quad",
            scale=(0.88, 0.56),
            position=(0, 0.14),
            texture=caught_fish.illustration_texture,
        )
        Text(
            parent=self._catch_card,
            text=f"УЛОВ: {caught_fish.species.name}!",
            position=(0, -0.22),
            origin=(0, 0),
            scale=(1.8, 2.9),
            color=color.rgb(255, 215, 95),
        )
        Text(
            parent=self._catch_card,
            text=f"Вага: {caught_fish.weight_kg:.2f} кг  |  Ціна: {caught_fish.price_talers} талярів",
            position=(0, -0.36),
            origin=(0, 0),
            scale=(1.45, 2.4),
            color=color.rgb(220, 220, 220),
        )
        invoke(self._hide_catch_card, delay=4.5)

    def _hide_catch_card(self):
        if self._catch_card:
            destroy(self._catch_card)
            self._catch_card = None
