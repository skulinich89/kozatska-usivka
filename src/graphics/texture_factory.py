import random
from PIL import Image, ImageDraw
from ursina import Texture


class TextureFactory:
    _cache: dict[str, Texture] = {}

    @classmethod
    def create_solid_texture(cls, rgba: tuple[int, int, int, int], noise: int = 8) -> Texture:
        key = f"solid_{rgba}_{noise}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (64, 64), rgba)
        if noise > 0 and rgba[3] > 200:
            draw = ImageDraw.Draw(img)
            rng = random.Random(hash((rgba, noise)))
            r, g, b, a = rgba
            for _ in range(180):
                x = rng.randint(0, 63)
                y = rng.randint(0, 63)
                d = rng.randint(-noise, noise)
                col = (
                    max(0, min(255, r + d)),
                    max(0, min(255, g + d)),
                    max(0, min(255, b + d)),
                    a,
                )
                draw.point((x, y), fill=col)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_ui_panel_texture(cls, rgba: tuple[int, int, int, int], border_rgba: tuple[int, int, int, int]) -> Texture:
        key = f"ui_panel_{rgba}_{border_rgba}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 128), rgba)
        draw = ImageDraw.Draw(img)
        draw.rectangle([2, 2, 253, 125], outline=border_rgba, width=4)
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_log_wall_texture(cls) -> Texture:
        key = "ostriv_log_wall"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 128), (118, 78, 44, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(808)
        for y in range(0, 128, 16):
            shade = rng.randint(-12, 12)
            col = (118 + shade, 78 + shade, 44 + shade, 255)
            draw.rectangle([0, y, 256, y + 14], fill=col)
            draw.line([(0, y + 14), (256, y + 14)], fill=(58, 36, 18, 255), width=2)
            draw.line([(0, y + 3), (256, y + 3)], fill=(142, 98, 58, 255), width=1)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_plank_texture(cls, base_rgb: tuple[int, int, int] = (138, 96, 54)) -> Texture:
        key = f"planks_{base_rgb}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (*base_rgb, 255))
        draw = ImageDraw.Draw(img)
        r, g, b = base_rgb
        for x in range(0, 128, 16):
            draw.line([(x, 0), (x, 128)], fill=(max(0, r - 36), max(0, g - 28), max(0, b - 18), 255), width=2)
        for y in (32, 96):
            draw.line([(0, y), (128, y)], fill=(max(0, r - 45), max(0, g - 35), max(0, b - 24), 255), width=2)
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_awning_texture(cls, stripe_rgb: tuple[int, int, int]) -> Texture:
        key = f"awning_{stripe_rgb}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (242, 234, 214, 255))
        draw = ImageDraw.Draw(img)
        for x in range(0, 128, 32):
            draw.rectangle([x, 0, x + 16, 128], fill=(*stripe_rgb, 255))
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_hay_texture(cls) -> Texture:
        key = "ostriv_hay"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (218, 186, 74, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(404)
        for _ in range(950):
            x = rng.randint(0, 127)
            y = rng.randint(0, 127)
            col = rng.choice([
                (234, 202, 84, 255),
                (205, 168, 58, 255),
                (186, 148, 48, 255),
                (224, 174, 62, 255),
            ])
            draw.line([(x, y), (x + rng.randint(-6, 6), y + rng.randint(-6, 6))], fill=col, width=2)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_cow_hide_texture(cls) -> Texture:
        key = "animal_cow_hide"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (242, 238, 230, 255))
        draw = ImageDraw.Draw(img)
        spots = [
            [12, 16, 56, 62],
            [68, 10, 118, 52],
            [24, 70, 74, 118],
            [82, 68, 122, 112],
        ]
        for box in spots:
            draw.ellipse(box, fill=(122, 66, 36, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_wolf_fur_texture(cls) -> Texture:
        key = "animal_wolf_fur"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (94, 98, 104, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(909)
        for _ in range(900):
            x = rng.randint(0, 127)
            y = rng.randint(0, 127)
            s = rng.randint(-26, 26)
            draw.line([(x, y), (x + 4, y + 1)], fill=(94 + s, 98 + s, 104 + s, 255), width=2)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_bandit_outfit_texture(cls) -> Texture:
        key = "outfit_bandit"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (54, 42, 36, 255))
        draw = ImageDraw.Draw(img)
        draw.line([(0, 0), (128, 128)], fill=(28, 22, 18, 255), width=10)
        draw.line([(128, 0), (0, 128)], fill=(28, 22, 18, 255), width=10)
        draw.rectangle([0, 92, 128, 110], fill=(128, 32, 28, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_shepherd_vest_texture(cls) -> Texture:
        key = "outfit_shepherd_vest"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (146, 142, 132, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(501)
        for _ in range(600):
            x = rng.randint(0, 127)
            y = rng.randint(0, 127)
            s = rng.randint(-14, 14)
            draw.line([(x, y), (x + 2, y)], fill=(146 + s, 142 + s, 132 + s, 255), width=1)

        sheepskin = (212, 186, 142, 255)
        wool_trim = (238, 232, 218, 255)
        draw.rectangle([0, 4, 48, 124], fill=sheepskin)
        draw.rectangle([80, 4, 128, 124], fill=sheepskin)
        draw.rectangle([44, 4, 51, 124], fill=wool_trim)
        draw.rectangle([77, 4, 84, 124], fill=wool_trim)

        for y in range(12, 118, 14):
            draw.polygon([(22, y), (29, y + 6), (22, y + 12), (15, y + 6)], fill=(178, 28, 28, 255))
            draw.point((22, y + 6), fill=(25, 25, 25, 255))
            draw.polygon([(106, y), (113, y + 6), (106, y + 12), (99, y + 6)], fill=(178, 28, 28, 255))
            draw.point((106, y + 6), fill=(25, 25, 25, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_woman_vyshyvanka_texture(cls, skirt_rgb: tuple[int, int, int] = (145, 32, 36)) -> Texture:
        key = f"outfit_woman_{skirt_rgb}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (236, 230, 218, 255))
        draw = ImageDraw.Draw(img)
        draw.arc([38, 4, 90, 34], start=0, end=180, fill=(185, 24, 28, 255), width=5)
        for y in range(28, 68, 10):
            draw.polygon([(46, y), (52, y + 4), (46, y + 8), (40, y + 4)], fill=(178, 28, 28, 255))
            draw.polygon([(82, y), (88, y + 4), (82, y + 8), (76, y + 4)], fill=(178, 28, 28, 255))
        draw.rectangle([0, 72, 128, 128], fill=(*skirt_rgb, 255))
        draw.rectangle([28, 76, 100, 128], fill=(242, 236, 224, 255))
        draw.rectangle([28, 114, 100, 122], fill=(178, 28, 28, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_cossack_zhupan_texture(cls) -> Texture:
        key = "outfit_cossack_zhupan"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (168, 26, 28, 255))
        draw = ImageDraw.Draw(img)
        for x in range(0, 128, 16):
            draw.line([(x, 0), (x, 128)], fill=(138, 18, 20, 255), width=2)
        draw.line([(64, 0), (64, 128)], fill=(95, 14, 16, 255), width=3)
        for y in range(16, 92, 16):
            draw.rectangle([48, y, 80, y + 4], fill=(224, 182, 54, 255))
        draw.rectangle([0, 92, 128, 114], fill=(214, 164, 42, 255))
        draw.rectangle([0, 98, 128, 108], fill=(34, 48, 88, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_blacksmith_apron_texture(cls) -> Texture:
        key = "outfit_blacksmith"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (218, 212, 198, 255))
        draw = ImageDraw.Draw(img)
        # Шкіряний ковальський фартух
        draw.rectangle([22, 18, 106, 128], fill=(84, 52, 32, 255), outline=(48, 28, 16, 255), width=3)
        draw.line([(26, 0), (42, 22)], fill=(64, 38, 22, 255), width=5)
        draw.line([(102, 0), (86, 22)], fill=(64, 38, 22, 255), width=5)
        tex = Texture(img)
        cls._cache[key] = tex
        return tex


    @classmethod
    def create_hagrid_coat_texture(cls) -> Texture:
        """Текстура довгого масивного кожуха/пальта лісника у стилі Геґріда."""
        key = "outfit_hagrid_coat"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (74, 48, 30, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(612)
        for _ in range(700):
            x = rng.randint(0, 127)
            y = rng.randint(0, 127)
            s = rng.randint(-15, 15)
            draw.line([(x, y), (x + 1, y + 4)], fill=(74 + s, 48 + s, 30 + s, 255), width=2)
        # Хутряний комір та облямівка бортів
        draw.rectangle([48, 0, 80, 128], fill=(96, 66, 42, 255))
        draw.rectangle([0, 0, 128, 18], fill=(108, 76, 48, 255))
        # Широкий шкіряний пояс із мідною пряжкою
        draw.rectangle([0, 82, 128, 102], fill=(38, 26, 18, 255))
        draw.rectangle([52, 80, 76, 104], outline=(198, 152, 48, 255), width=4)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_priest_cassock_texture(cls) -> Texture:
        key = "outfit_priest_cassock"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (24, 24, 28, 255))
        draw = ImageDraw.Draw(img)
        for x in range(8, 128, 20):
            draw.line([(x, 0), (x, 128)], fill=(38, 38, 44, 255), width=2)
        draw.line([(44, 0), (64, 34), (84, 0)], fill=(225, 185, 55, 255), width=2)
        draw.rectangle([62, 34, 66, 62], fill=(235, 195, 60, 255))
        draw.rectangle([54, 42, 74, 46], fill=(235, 195, 60, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_lord_kaftan_texture(cls) -> Texture:
        key = "outfit_lord_kaftan"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (34, 52, 98, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([56, 0, 72, 128], fill=(108, 72, 42, 255))
        draw.rectangle([0, 0, 128, 14], fill=(108, 72, 42, 255))
        for y in range(22, 95, 18):
            draw.ellipse([60, y, 68, y + 6], fill=(232, 192, 58, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_ground_texture(cls, season_name: str) -> Texture:
        key = f"ground_{season_name}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 256))
        draw = ImageDraw.Draw(img)
        rng = random.Random(hash(season_name) + 42)

        if season_name == "WINTER":
            img.paste((218, 228, 240, 255), [0, 0, 256, 256])
            for _ in range(420):
                x = rng.randint(0, 252)
                y = rng.randint(0, 252)
                shade = rng.randint(-14, 14)
                col = (218 + shade, 228 + shade, 240 + shade, 255)
                draw.ellipse([x, y, x + rng.randint(6, 18), y + rng.randint(4, 12)], fill=col)
        else:
            palettes = {
                "SUMMER": ((56, 118, 42), (42, 95, 32), (82, 146, 54)),
                "SPRING": ((74, 148, 52), (56, 122, 38), (112, 178, 68)),
                "AUTUMN": ((128, 108, 44), (102, 82, 34), (168, 126, 48)),
            }
            base, dark_blade, light_blade = palettes.get(season_name, palettes["SUMMER"])
            img.paste((*base, 255), [0, 0, 256, 256])
            for _ in range(950):
                x = rng.randint(0, 254)
                y = rng.randint(0, 254)
                col = dark_blade if rng.random() < 0.5 else light_blade
                draw.line([(x, y), (x + rng.randint(-2, 2), y - rng.randint(4, 9))], fill=(*col, 255), width=2)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_dirt_path_texture(cls) -> Texture:
        key = "dirt_path"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 256), (126, 98, 64, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(101)
        for _ in range(500):
            x = rng.randint(4, 124)
            y = rng.randint(0, 255)
            s = rng.randint(-18, 18)
            draw.ellipse([x, y, x + rng.randint(3, 8), y + rng.randint(3, 8)], fill=(126 + s, 98 + s, 64 + s, 255))
        for y in range(0, 256, 4):
            draw.rectangle([0, y, rng.randint(6, 14), y + 4], fill=(64, 118, 44, 255))
            draw.rectangle([128 - rng.randint(6, 14), y, 128, y + 4], fill=(64, 118, 44, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_thatch_roof_texture(cls) -> Texture:
        key = "thatch_roof"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 256), (208, 168, 62, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(777)

        for row_y in range(0, 256, 16):
            draw.line([(0, row_y), (256, row_y)], fill=(135, 108, 48, 255), width=2)

        straw_colors = [
            (226, 184, 58, 255),
            (214, 168, 48, 255),
            (218, 128, 42, 255),
            (198, 112, 38, 255),
            (142, 138, 126, 255),
            (118, 114, 105, 255),
        ]
        for _ in range(1800):
            x = rng.randint(0, 255)
            y = rng.randint(0, 255)
            col = rng.choices(straw_colors, weights=[32, 28, 16, 10, 9, 5], k=1)[0]
            draw.line([(x, y), (x + rng.randint(-1, 1), y + rng.randint(8, 18))], fill=col, width=2)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_shingle_roof_texture(cls) -> Texture:
        key = "shingle_roof"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 256), (92, 56, 34, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(303)
        for y in range(0, 256, 16):
            for x in range(0, 256, 24):
                s = rng.randint(-12, 12)
                draw.rectangle([x, y, x + 22, y + 14], fill=(92 + s, 56 + s, 34 + s, 255), outline=(58, 34, 20, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_face_texture(cls, archetype: str, skin_rgba: tuple[int, int, int, int]) -> Texture:
        key = f"face_{archetype}_{skin_rgba}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), skin_rgba)
        draw = ImageDraw.Draw(img)
        sr, sg, sb, _ = skin_rgba
        nose_col = (max(0, sr - 28), max(0, sg - 28), max(0, sb - 28), 255)

        if archetype == "hagrid_forester":
            # Стиль Геґріда: відкритий чистий лоб і ніс (без волосся на лобі та носі), густі брови й кошлата борода знизу
            draw.rectangle([22, 0, 106, 38], fill=skin_rgba)
            draw.rectangle([0, 0, 20, 128], fill=(36, 24, 18, 255))
            draw.rectangle([108, 0, 128, 128], fill=(36, 24, 18, 255))
            draw.rectangle([28, 44, 52, 50], fill=(32, 22, 16, 255))
            draw.rectangle([76, 44, 100, 50], fill=(32, 22, 16, 255))
            draw.ellipse([35, 54, 49, 66], fill=(34, 24, 18, 255))
            draw.ellipse([79, 54, 93, 66], fill=(34, 24, 18, 255))
            # Кошлата борода на нижній частині обличчя (не на лобі й не на носі)
            draw.ellipse([14, 82, 114, 134], fill=(40, 27, 20, 255))
            draw.arc([48, 88, 80, 102], start=10, end=170, fill=(168, 88, 78, 255), width=3)

        elif archetype == "dark_beard":
            draw.rectangle([0, 0, 128, 28], fill=(32, 24, 20, 255))
            draw.rectangle([28, 44, 52, 50], fill=(32, 24, 20, 255))
            draw.rectangle([76, 44, 100, 50], fill=(32, 24, 20, 255))
            draw.ellipse([34, 54, 48, 66], fill=(40, 28, 20, 255))
            draw.ellipse([80, 54, 94, 66], fill=(40, 28, 20, 255))
            draw.polygon([(22, 85), (106, 85), (96, 126), (32, 126)], fill=(45, 35, 30, 195))
            draw.rectangle([46, 94, 82, 99], fill=(155, 85, 75, 255))

        elif archetype == "fair_youth":
            draw.rectangle([0, 0, 128, 24], fill=(125, 95, 62, 255))
            draw.rectangle([30, 46, 52, 50], fill=(110, 82, 52, 255))
            draw.rectangle([76, 46, 98, 50], fill=(110, 82, 52, 255))
            draw.ellipse([35, 54, 47, 65], fill=(70, 95, 115, 255))
            draw.ellipse([81, 54, 93, 65], fill=(70, 95, 115, 255))
            draw.arc([44, 86, 84, 104], start=10, end=170, fill=(158, 78, 72, 255), width=4)

        elif archetype == "tall_smile":
            draw.rectangle([0, 0, 128, 24], fill=(72, 48, 30, 255))
            draw.rectangle([28, 45, 52, 50], fill=(68, 44, 28, 255))
            draw.rectangle([76, 45, 100, 50], fill=(68, 44, 28, 255))
            draw.ellipse([34, 54, 46, 64], fill=(52, 68, 82, 255))
            draw.ellipse([82, 54, 94, 64], fill=(52, 68, 82, 255))
            draw.polygon([(34, 86), (64, 80), (94, 86), (98, 102), (82, 92), (64, 88), (46, 92), (30, 102)], fill=(65, 42, 26, 255))
            draw.chord([44, 90, 84, 108], start=0, end=180, fill=(245, 245, 240, 255))

        elif archetype == "priest":
            draw.rectangle([0, 0, 128, 26], fill=(210, 210, 215, 255))
            draw.rectangle([30, 46, 52, 51], fill=(195, 195, 200, 255))
            draw.rectangle([76, 46, 98, 51], fill=(195, 195, 200, 255))
            draw.ellipse([35, 55, 47, 65], fill=(55, 70, 85, 255))
            draw.ellipse([81, 55, 93, 65], fill=(55, 70, 85, 255))
            draw.polygon([(20, 84), (108, 84), (92, 128), (36, 128)], fill=(225, 225, 230, 255))

        elif archetype == "lord":
            draw.rectangle([0, 0, 128, 24], fill=(95, 72, 54, 255))
            draw.rectangle([28, 45, 52, 50], fill=(85, 64, 48, 255))
            draw.rectangle([76, 45, 100, 50], fill=(85, 64, 48, 255))
            draw.ellipse([34, 54, 46, 65], fill=(60, 75, 95, 255))
            draw.ellipse([82, 54, 94, 65], fill=(60, 75, 95, 255))
            draw.polygon([(38, 84), (90, 84), (86, 94), (42, 94)], fill=(88, 66, 48, 255))

        elif archetype == "woman_elder":
            draw.rectangle([0, 0, 128, 24], fill=(205, 205, 210, 255))
            draw.rectangle([30, 46, 52, 50], fill=(165, 165, 170, 255))
            draw.rectangle([76, 46, 98, 50], fill=(165, 165, 170, 255))
            draw.ellipse([35, 54, 47, 64], fill=(65, 85, 105, 255))
            draw.ellipse([81, 54, 93, 64], fill=(65, 85, 105, 255))
            draw.arc([46, 86, 82, 102], start=10, end=170, fill=(165, 82, 78, 255), width=3)

        elif archetype == "woman_young":
            draw.rectangle([0, 0, 128, 24], fill=(92, 58, 34, 255))
            draw.rectangle([30, 45, 52, 49], fill=(82, 50, 28, 255))
            draw.rectangle([76, 45, 98, 49], fill=(82, 50, 28, 255))
            draw.ellipse([35, 54, 47, 64], fill=(58, 92, 64, 255))
            draw.ellipse([81, 54, 93, 64], fill=(58, 92, 64, 255))
            draw.ellipse([24, 72, 40, 84], fill=(215, 118, 112, 140))
            draw.ellipse([88, 72, 104, 84], fill=(215, 118, 112, 140))
            draw.arc([44, 86, 84, 104], start=10, end=170, fill=(185, 58, 62, 255), width=4)

        elif archetype == "bandit":
            draw.rectangle([0, 0, 128, 30], fill=(20, 20, 22, 255))
            draw.line([(26, 42), (54, 50)], fill=(20, 20, 22, 255), width=5)
            draw.line([(102, 42), (74, 50)], fill=(20, 20, 22, 255), width=5)
            draw.ellipse([34, 54, 48, 65], fill=(160, 32, 32, 255))
            draw.ellipse([80, 54, 94, 65], fill=(160, 32, 32, 255))
            draw.rectangle([16, 76, 112, 128], fill=(28, 28, 32, 255))

        draw.polygon([(64, 62), (58, 80), (70, 80)], fill=nose_col)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_foliage_texture(cls, species: str, season_color: tuple[int, int, int]) -> Texture:
        key = f"foliage_dense_{species}_{season_color}"
        if key in cls._cache:
            return cls._cache[key]

        r, g, b = season_color
        if species in ("pine", "spruce") and season_color != (218, 228, 240):
            r, g, b = (28, 76, 42) if species == "spruce" else (46, 94, 48)

        img = Image.new("RGBA", (128, 128), (max(0, r - 18), max(0, g - 18), max(0, b - 18), 255))
        draw = ImageDraw.Draw(img)

        rng = random.Random(hash(species))
        for _ in range(135):
            cx = rng.randint(6, 122)
            cy = rng.randint(6, 122)
            shade = rng.randint(-28, 28)
            col = (
                max(0, min(255, r + shade)),
                max(0, min(255, g + shade)),
                max(0, min(255, b + shade)),
                255,
            )

            if species == "oak":
                draw.ellipse([cx - 14, cy - 8, cx + 14, cy + 8], fill=col)
                draw.ellipse([cx - 8, cy - 12, cx + 8, cy + 12], fill=col)
            elif species in ("pine", "spruce"):
                for dx, dy in [(-10, -6), (10, -6), (-8, 8), (8, 8), (0, -11)]:
                    draw.line([(cx, cy), (cx + dx, cy + dy)], fill=col, width=2)
            elif species == "acacia":
                for ox in (-8, 0, 8):
                    draw.ellipse([cx + ox - 4, cy - 3, cx + ox + 4, cy + 3], fill=col)
            elif species in ("apple", "pear", "plum"):
                draw.ellipse([cx - 11, cy - 8, cx + 11, cy + 8], fill=col)
            elif species == "cherry":
                draw.polygon([(cx - 14, cy), (cx, cy - 5), (cx + 14, cy), (cx, cy + 5)], fill=col)
            else:
                draw.polygon([(cx, cy - 11), (cx - 10, cy + 7), (cx + 10, cy + 7)], fill=col)
                draw.ellipse([cx - 8, cy - 4, cx + 8, cy + 8], fill=col)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex


    @classmethod
    def create_lime_whitewash_texture(cls) -> Texture:
        """Текстура глини, побіленої вапном (світлий кремово-вапняний колір стін хати)."""
        key = "lime_whitewash_wall"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 128), (238, 233, 218, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(616)
        for _ in range(700):
            x = rng.randint(0, 255)
            y = rng.randint(0, 127)
            s = rng.randint(-8, 6)
            draw.point((x, y), fill=(238 + s, 233 + s, 218 + s, 255))
        # Вапняний цоколь знизу
        draw.rectangle([0, 108, 256, 128], fill=(214, 206, 188, 255))
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_painted_house_texture(cls) -> Texture:
        """Текстура розмальованої української хати (вапняна побілка + квітковий/орнаментальний розпис)."""
        key = "painted_ukrainian_house"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 128), (236, 231, 216, 255))
        draw = ImageDraw.Draw(img)
        # Синя та червона смуги розпису під стріхою і над призьбою
        draw.rectangle([0, 16, 256, 20], fill=(38, 86, 152, 255))
        draw.rectangle([0, 104, 256, 108], fill=(178, 34, 34, 255))
        for x in range(12, 256, 32):
            # Квіти-розети та листочки
            draw.ellipse([x - 6, 86, x + 6, 98], fill=(186, 36, 36, 255))
            draw.ellipse([x - 2, 90, x + 2, 94], fill=(236, 188, 42, 255))
            draw.ellipse([x - 12, 92, x - 5, 98], fill=(56, 124, 52, 255))
            draw.ellipse([x + 5, 92, x + 12, 98], fill=(56, 124, 52, 255))
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_dark_wood_roof_texture(cls) -> Texture:
        """Дерев'яний дах чорно-коричневого кольору для скирд/оборогів та господарських споруд."""
        key = "dark_brown_wood_roof"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (42, 28, 22, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(919)
        for y in range(0, 128, 12):
            for x in range(0, 128, 16):
                d = rng.randint(-10, 8)
                col = (max(12, 42 + d), max(8, 28 + d), max(6, 22 + d), 255)
                draw.rectangle([x, y, x + 14, y + 10], fill=col, outline=(22, 14, 10, 255))
        tex = Texture(img)
        cls._cache[key] = tex
        return tex


    @classmethod
    def create_linen_bedsheet_texture(cls) -> Texture:
        """Лляне полотняне простирадло з червоно-чорною українською вишивкою по краю."""
        key = "linen_bedsheet_tex"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (236, 230, 214, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(313)
        for _ in range(450):
            x = rng.randint(0, 127)
            y = rng.randint(0, 127)
            s = rng.randint(-8, 8)
            draw.point((x, y), fill=(236 + s, 230 + s, 214 + s, 255))
        # Вишитий орнамент на полотні
        for x in range(8, 120, 16):
            draw.polygon([(x + 6, 18), (x + 12, 24), (x + 6, 30), (x, 24)], fill=(176, 28, 30, 255))
            draw.point((x + 6, 24), fill=(25, 25, 25, 255))
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_traditional_stove_texture(cls) -> Texture:
        """Традиційна українська піч (побілена глина, чавунна плита, черінь/топка, дровник знизу)."""
        key = "ukrainian_stove_front"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (234, 228, 212, 255))
        draw = ImageDraw.Draw(img)
        # Темна арка печі (черінь) у верхній частині
        draw.pieslice([32, 16, 96, 72], start=180, end=360, fill=(44, 34, 28, 255))
        draw.rectangle([32, 42, 96, 56], fill=(44, 34, 28, 255))
        # Чавунна варильна плита з конфорками
        draw.rectangle([16, 56, 112, 68], fill=(46, 48, 52, 255))
        # Чавунні дверцята топки та піддувала
        draw.rectangle([28, 74, 58, 96], fill=(38, 40, 44, 255), outline=(88, 92, 98, 255), width=2)
        draw.rectangle([68, 76, 96, 94], fill=(38, 40, 44, 255), outline=(88, 92, 98, 255), width=2)
        # Дровник у нижній ніші печі
        draw.rectangle([20, 102, 108, 124], fill=(54, 38, 24, 255))
        for lx in range(28, 102, 14):
            draw.ellipse([lx, 106, lx + 11, 120], fill=(148, 104, 58, 255), outline=(82, 52, 26, 255))
        tex = Texture(img)
        cls._cache[key] = tex
        return tex


    @classmethod
    def create_detailed_meadow_grass_texture(cls, rgba: tuple[int, int, int, int], seed_val: int = 88) -> Texture:
        """Деталізована текстура трави з пучками стебел, відтінками та дрібними польовими квіточками."""
        key = f"detailed_grass_{rgba}_{seed_val}"
        if key in cls._cache:
            return cls._cache[key]

        r, g, b, a = rgba
        img = Image.new("RGBA", (128, 128), (max(0, r - 12), max(0, g - 10), max(0, b - 8), a))
        draw = ImageDraw.Draw(img)
        rng = random.Random(seed_val)

        # Багато вертикальних травинок і колосків
        for _ in range(720):
            x = rng.randint(0, 127)
            y = rng.randint(4, 127)
            h_blade = rng.randint(5, 16)
            tilt = rng.randint(-3, 3)
            d = rng.randint(-22, 24)
            blade_col = (
                max(0, min(255, r + d)),
                max(0, min(255, g + d)),
                max(0, min(255, b + d)),
                a,
            )
            draw.line([(x, y), (x + tilt, max(0, y - h_blade))], fill=blade_col, width=2)

        # Дрібні польові цятки-квіточки серед трави (як на референсі)
        for _ in range(48):
            fx = rng.randint(4, 123)
            fy = rng.randint(4, 123)
            flower_col = rng.choice([(248, 246, 236, 255), (245, 212, 72, 255), (225, 198, 238, 255)])
            draw.ellipse([fx - 2, fy - 2, fx + 2, fy + 2], fill=flower_col)

        tex = Texture(img)
        cls._cache[key] = tex
        return tex


    @classmethod
    def create_wattle_fence_texture(cls) -> Texture:
        """Текстура традиційного українського плетеного тину з лози/гілок."""
        key = "wattle_fence_tex"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (118, 84, 48, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(515)
        for y in range(0, 128, 8):
            shade = rng.randint(-18, 16)
            col = (max(30, 118 + shade), max(22, 84 + shade), max(12, 48 + shade), 255)
            for x in range(0, 128, 16):
                arch_y = y + (3 if (x // 16) % 2 == 0 else -3)
                draw.line([(x, arch_y), (x + 16, y + (3 if ((x + 16) // 16) % 2 == 0 else -3))], fill=col, width=5)
                draw.line([(x, arch_y + 2), (x + 16, y + (5 if ((x + 16) // 16) % 2 == 0 else -1))], fill=(56, 36, 18, 255), width=1)
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_fresh_green_hay_texture(cls) -> Texture:
        """Зелена текстура свіжої завантаженої трави у сушарці/стодолі до повного висихання."""
        key = "fresh_green_hay_tex"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (94, 158, 52, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(626)
        for _ in range(900):
            x = rng.randint(0, 127)
            y = rng.randint(0, 127)
            col = rng.choice([
                (112, 178, 62, 255),
                (78, 138, 42, 255),
                (128, 188, 68, 255),
                (66, 122, 36, 255),
            ])
            draw.line([(x, y), (x + rng.randint(-5, 5), y + rng.randint(-5, 5))], fill=col, width=2)
        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_blackberry_bush_texture(cls) -> Texture:
        """Кущ ожини за референсом: яскраве зелене листя, темні фіолетові та рожево-червоні ягоди."""
        key = "blackberry_bush_ref_tex"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (128, 128), (88, 146, 54, 255))
        draw = ImageDraw.Draw(img)
        rng = random.Random(737)

        # Листя куща ожини
        for _ in range(110):
            lx = rng.randint(8, 120)
            ly = rng.randint(8, 120)
            s = rng.randint(-20, 22)
            leaf_col = (max(20, min(255, 96 + s)), max(35, min(255, 156 + s)), max(15, min(255, 56 + s)), 255)
            draw.ellipse([lx - 11, ly - 7, lx + 11, ly + 7], fill=leaf_col)

        # Ягоди ожини: стиглі темно-фіолетові та незрілі рожево-червоні
        berry_spots = [
            (46, 36, (44, 18, 58, 255)),
            (64, 44, (192, 92, 96, 255)),
            (38, 66, (186, 84, 88, 255)),
            (58, 74, (52, 20, 64, 255)),
            (78, 62, (198, 102, 102, 255)),
            (48, 92, (42, 16, 54, 255)),
            (84, 88, (176, 78, 84, 255)),
        ]
        for bx, by, bcol in berry_spots:
            draw.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=bcol)
            draw.ellipse([bx - 3, by - 3, bx + 2, by + 2], fill=(225, 145, 150, 255) if bcol[0] > 120 else (92, 46, 112, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_ornament_wall_texture(cls) -> Texture:
        key = "ukrainian_ornament_wall"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (256, 128), (235, 228, 212, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 96, 256, 100], fill=(175, 28, 28, 255))
        draw.rectangle([0, 120, 256, 124], fill=(175, 28, 28, 255))
        for x in range(8, 256, 24):
            draw.polygon([(x + 8, 102), (x + 16, 110), (x + 8, 118), (x, 110)], fill=(185, 28, 28, 255))
            draw.ellipse([x + 6, 108, x + 10, 112], fill=(25, 25, 28, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex

    @classmethod
    def create_fish_illustration(cls, fish_id: str, body_color: tuple[int, int, int], fin_color: tuple[int, int, int]) -> Texture:
        key = f"fish_card_{fish_id}"
        if key in cls._cache:
            return cls._cache[key]

        img = Image.new("RGBA", (320, 160), (242, 232, 210, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([4, 4, 315, 155], outline=(110, 75, 42, 255), width=4)

        if fish_id == "crayfish":
            draw.ellipse([100, 60, 220, 100], fill=(165, 48, 35, 255))
            draw.polygon([(215, 70), (260, 55), (260, 105), (215, 90)], fill=(145, 38, 28, 255))
            draw.ellipse([55, 42, 105, 65], fill=(185, 55, 40, 255))
            draw.ellipse([55, 95, 105, 118], fill=(185, 55, 40, 255))
        elif fish_id == "loach":
            draw.rounded_rectangle([55, 68, 255, 94], radius=14, fill=body_color)
            draw.polygon([(250, 72), (285, 58), (285, 104), (250, 90)], fill=fin_color)
            for x in range(80, 240, 22):
                draw.line([(x, 70), (x + 8, 92)], fill=(70, 52, 30, 255), width=3)
        else:
            body_box = [65, 45, 235, 115] if fish_id != "pike" else [45, 58, 245, 102]
            draw.ellipse(body_box, fill=body_color, outline=(50, 45, 40, 255), width=2)
            tail_x = 230 if fish_id != "pike" else 240
            draw.polygon([(tail_x, 80), (tail_x + 48, 46), (tail_x + 38, 80), (tail_x + 48, 114)], fill=fin_color)
            draw.polygon([(125, 48), (155, 25), (185, 48)], fill=fin_color)
            draw.polygon([(135, 112), (160, 134), (180, 112)], fill=fin_color)
            eye_x = 92 if fish_id != "pike" else 72
            draw.arc([eye_x + 12, 54, eye_x + 32, 106], start=-75, end=75, fill=(60, 50, 45, 255), width=3)
            draw.ellipse([eye_x - 6, 66, eye_x + 8, 80], fill=(250, 245, 210, 255))
            draw.ellipse([eye_x - 3, 69, eye_x + 5, 77], fill=(20, 20, 20, 255))

        tex = Texture(img)
        cls._cache[key] = tex
        return tex
