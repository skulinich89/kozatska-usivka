import math
import os
import random
import struct
import wave


class SoundEffectsManager:
    """Генератор та програвач реалістичних звукових ефектів тварин і природи (WAV)."""

    @staticmethod
    def _write_wav(filename: str, samples: list[float], sample_rate: int = 22050, overwrite: bool = True) -> str | None:
        if os.path.exists(filename) and not overwrite:
            return filename
        try:
            with wave.open(filename, "w") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                frames = bytearray()
                for s in samples:
                    clamped = max(-0.95, min(0.95, s))
                    frames.extend(struct.pack("<h", int(clamped * 32767)))
                wf.writeframes(bytes(frames))
            return filename
        except Exception:
            return None

    @classmethod
    def _play_wav(cls, wav_path: str | None) -> None:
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

    @staticmethod
    def _biquad_bandpass(samples: list[float], sr: int, center_hz: float, q: float = 4.5) -> list[float]:
        """Смуговий біквад-фільтр для формування природних формант голосу."""
        w0 = 2.0 * math.pi * center_hz / sr
        alpha = math.sin(w0) / (2.0 * q)
        b0 = alpha
        b1 = 0.0
        b2 = -alpha
        a0 = 1.0 + alpha
        a1 = -2.0 * math.cos(w0)
        a2 = 1.0 - alpha

        nb0, nb1, nb2 = b0 / a0, b1 / a0, b2 / a0
        na1, na2 = a1 / a0, a2 / a0

        out = [0.0] * len(samples)
        x1 = x2 = y1 = y2 = 0.0
        for i, x in enumerate(samples):
            y = nb0 * x + nb1 * x1 + nb2 * x2 - na1 * y1 - na2 * y2
            x2, x1 = x1, x
            y2, y1 = y1, y
            out[i] = y
        return out

    @classmethod
    def play_chicken_cluck(cls) -> None:
        """
        Ритмічне куряче кокання за вашим записом «КоЗвук.m4a»:
        швидкі склади «ко-ко-ко-ко-ко-ко-ка-а...» з паузою та другою серією «ко-ко-ко-ко-ко-ко-ко».
        """
        sr = 22050
        dur = 2.65
        n_samples = int(sr * dur)
        rng = random.Random(717)

        # (start_s, duration_s, base_f0_hz, end_f0_hz, gain)
        syllables = [
            (0.03, 0.095, 315.0, 355.0, 0.85),
            (0.15, 0.095, 325.0, 365.0, 0.88),
            (0.27, 0.095, 335.0, 375.0, 0.90),
            (0.39, 0.095, 342.0, 382.0, 0.92),
            (0.51, 0.095, 350.0, 392.0, 0.94),
            (0.63, 0.095, 360.0, 405.0, 0.96),
            (0.75, 0.105, 378.0, 435.0, 1.00),
            (0.88, 0.230, 445.0, 365.0, 1.08),
            # Пауза перед другою серією
            (1.38, 0.095, 325.0, 365.0, 0.85),
            (1.50, 0.095, 335.0, 375.0, 0.88),
            (1.62, 0.095, 342.0, 382.0, 0.90),
            (1.74, 0.095, 350.0, 390.0, 0.92),
            (1.86, 0.095, 358.0, 398.0, 0.92),
            (1.98, 0.095, 366.0, 404.0, 0.90),
            (2.10, 0.190, 380.0, 330.0, 0.95),
        ]

        glottal = [0.0] * n_samples
        phase = 0.0
        for i in range(n_samples):
            t = i / sr
            active_f0 = None
            env = 0.0
            for t0, w, f_start, f_end, gain in syllables:
                dt = t - t0
                if 0.0 <= dt <= w:
                    p = dt / w
                    active_f0 = f_start + (f_end - f_start) * p
                    # Різкий приголосний поштовх «к» на старті і спад на кінці складу
                    attack = min(1.0, p / 0.12)
                    decay = (1.0 - max(0.0, (p - 0.55) / 0.45)) ** 1.3
                    env = gain * attack * decay
                    break
            if active_f0 is not None:
                phase = (phase + active_f0 / sr) % 1.0
                # Імпульс голосових зв'язок + легкий повітряний шум
                pulse = (1.0 - phase) ** 1.8 - 0.35
                breath = 0.12 * rng.uniform(-1.0, 1.0)
                glottal[i] = env * (pulse + breath)

        # Формантні фільтри курячого «ко/ка» (~680 Гц і ~1450 Гц)
        f1 = cls._biquad_bandpass(glottal, sr, 680.0, q=3.2)
        f2 = cls._biquad_bandpass(glottal, sr, 1450.0, q=3.8)
        mixed = [1.85 * f1[i] + 1.15 * f2[i] + 0.25 * glottal[i] for i in range(n_samples)]
        cls._play_wav(cls._write_wav("sfx_chicken_cluck_v44.wav", mixed, sr, overwrite=True))

    @classmethod
    def play_cow_moo(cls) -> None:
        """
        Протяжне коров'яче «му-у... му-у...» за вашим записом «Музвук.m4a»:
        дві протяжні хвилі з легким природним спадом висоти наприкінці кожного «му».
        """
        sr = 22050
        dur = 2.65
        n_samples = int(sr * dur)
        rng = random.Random(828)

        # Два протяжні «му» (перше довше, друге трохи коротше, з легким спадом тону до кінця кожного)
        moos = [
            (0.05, 1.18, 124.0, 102.0, 1.00),
            (1.36, 1.08, 120.0, 96.0, 0.96),
        ]

        glottal = [0.0] * n_samples
        phase = 0.0
        for i in range(n_samples):
            t = i / sr
            active_f0 = None
            env = 0.0
            for t0, w, f_start, f_end, gain in moos:
                dt = t - t0
                if 0.0 <= dt <= w:
                    p = dt / w
                    # Плавне наростання та м'яке згасання
                    attack = min(1.0, p / 0.16)
                    release = (1.0 - max(0.0, (p - 0.50) / 0.50)) ** 1.35
                    env = gain * attack * release
                    vib = 1.6 * math.sin(2.0 * math.pi * 5.0 * dt)
                    active_f0 = max(75.0, f_start + (f_end - f_start) * (p ** 1.25) + vib)
                    break
            if active_f0 is not None:
                phase = (phase + active_f0 / sr) % 1.0
                # Грудний резонанс голосових зв'язок + м'який шум дихання
                pulse = (1.0 - phase) ** 2.2 - 0.32
                breath = 0.08 * rng.uniform(-1.0, 1.0)
                glottal[i] = env * (pulse + breath)

        # Низькі форманти голосного «у» (~360 Гц і ~760 Гц)
        f1 = cls._biquad_bandpass(glottal, sr, 360.0, q=3.0)
        f2 = cls._biquad_bandpass(glottal, sr, 760.0, q=3.5)
        mixed = [2.2 * f1[i] + 1.05 * f2[i] + 0.25 * glottal[i] for i in range(n_samples)]
        cls._play_wav(cls._write_wav("sfx_cow_moo_v44.wav", mixed, sr, overwrite=True))

    @classmethod
    def play_fish_splash(cls) -> None:
        """Сплеск води, коли гравець спіймав і витягнув рибину з води."""
        sr = 22050
        dur = 1.25
        rng = random.Random(404)
        samples = []
        lp = 0.0
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-t * 3.2) * min(1.0, t / 0.03)
            white = rng.uniform(-1.0, 1.0)
            lp = 0.82 * lp + 0.18 * white
            bubble = 0.25 * math.exp(-((t - 0.18) ** 2) / 0.008) * math.sin(2.0 * math.pi * (420.0 + t * 650.0) * t)
            samples.append(0.85 * env * lp + bubble)
        cls._play_wav(cls._write_wav("sfx_fish_splash.wav", samples, sr, overwrite=False))
