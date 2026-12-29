#!/usr/bin/env python3
"""
Generate vertical 9:16 (1080x1920) YouTube Shorts / Facebook Reels in Arabic and Russian
explaining how a corrupted exFAT SD card was diagnosed and repaired on Windows without data loss.

Dependencies:
    pip install edge-tts pillow arabic-reshaper python-bidi numpy
    ffmpeg + ffprobe on PATH
"""

import asyncio
import math
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import arabic_reshaper
import edge_tts
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
BUILD_DIR = ROOT / "build"
OUTPUT_DIR = ROOT / "output"

WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Windows fonts that support Arabic, Cyrillic, and Monospace cleanly
FONT_AR_BOLD = r"C:\Windows\Fonts\tahomabd.ttf"
FONT_AR_REG = r"C:\Windows\Fonts\tahoma.ttf"
FONT_RU_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_RU_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_MONO_BOLD = r"C:\Windows\Fonts\consolab.ttf"


SHORTS_CONFIG: dict[str, dict[str, Any]] = {
    "ar": {
        "voice": "ar-SA-HamedNeural",
        "fallback_voices": ["ar-EG-ShakirNeural", "ar-AE-HamdanNeural"],
        "rate": "+18%",
        "rtl": True,
        "font_bold": FONT_AR_BOLD,
        "font_reg": FONT_AR_REG,
        "badge": "إصلاح كرت الذاكرة | WINDOWS",
        "footer": "بدون فورمات • بدون فقدان بيانات",
        "output": "sd_card_fix_ar.mp4",
        "scenes": [
            {
                "id": "01_hook",
                "bg": "bg_warning.jpg",
                "accent": (255, 110, 80),
                "step_label": "المشكلة",
                "headline": "كرت الذاكرة يطلب إصلاح؟",
                "subline": "لا تفرمته وتضيع ملفاتك!",
                "terminal_title": "Windows PowerShell — Status",
                "terminal_lines": [
                    ("cmd", "PS> Get-Volume -DriveLetter E"),
                    ("dim", "Drive  FileSystem  Health   Status"),
                    ("err", "E:     exFAT       Warning  Full Repair Needed"),
                    ("info", "Size: 119.08 GB | Data: ~3.71 GB (1,075 files)"),
                ],
                "caption": "أصلحت كرت 128GB بدون حذف أي ملف",
                "narration": (
                    "كرت الذاكرة يطلب إصلاح؟ لا تفرمته! "
                    "شاهد كيف أصلحت كرت 128 غيغابايت بدون فقدان أي ملف."
                ),
            },
            {
                "id": "02_inspect",
                "bg": "bg_warning.jpg",
                "accent": (255, 180, 60),
                "step_label": "الخطوة 1: الفحص الآمن",
                "headline": "فحص القرص قبل أي تعديل",
                "subline": "التأكد من الحالة ونوع النظام",
                "terminal_title": "PowerShell — Read-Only Inspection",
                "terminal_lines": [
                    ("cmd", "PS> Get-Disk | Format-Table"),
                    ("out", "Disk 1  Realtek Card Reader  Online  119.08 GB"),
                    ("cmd", "PS> Get-ChildItem E:\\"),
                    ("ok", "DCIM/  Pictures/  Movies/  Documents/  Android/"),
                ],
                "caption": "الملفات كلها قابلة للقراءة وسليمة",
                "narration": (
                    "أول خطوة: فحص آمن عبر باور شيل بأوامر Get-Disk و Get-Volume. "
                    "القرص E بنظام exFAT أظهر تحذيراً، لكن أكثر من ألف ملف كانت سليمة."
                ),
            },
            {
                "id": "03_scan",
                "bg": "bg_warning.jpg",
                "accent": (255, 150, 70),
                "step_label": "الخطوة 2: تشخيص الخطأ",
                "headline": "فحص القراءة فقط بـ CHKDSK",
                "subline": "اكتشاف السبب الحقيقي للتلف",
                "terminal_title": "PowerShell — chkdsk E:",
                "terminal_lines": [
                    ("cmd", "PS> chkdsk E:"),
                    ("err", "Corruption found in volume bitmap."),
                    ("ok", "0 KB in bad sectors."),
                    ("info", "3,888,000 KB in 1,075 files."),
                ],
                "caption": "تلف في خريطة القرص فقط • 0 قطاعات تالفة",
                "narration": (
                    "شغلنا فحص القراءة فقط chkdsk E. "
                    "النتيجة: تلف بسيط في خريطة القرص وصفر قطاعات تالفة، الكرت سليم مادياً."
                ),
            },
            {
                "id": "04_repair",
                "bg": "bg_healthy.jpg",
                "accent": (45, 220, 180),
                "step_label": "الخطوة 3: الإصلاح الفوري",
                "headline": "إصلاح نظام الملفات بأمر واحد",
                "subline": "فصل مؤقت وإصلاح تلقائي بدون فورمات",
                "terminal_title": "PowerShell — chkdsk E: /f /x",
                "terminal_lines": [
                    ("cmd", "PS> chkdsk E: /f /x"),
                    ("dim", "Verifying files and folders... 100%"),
                    ("ok", "Windows has made corrections to the file system."),
                    ("ok", "No further action is required."),
                ],
                "caption": "chkdsk E: /f /x  ←  إصلاح سريع وآمن",
                "narration": (
                    "الحل بأمر واحد: chkdsk E سلاش F سلاش X "
                    "لفصل القرص مؤقتاً وإصلاح نظام الملفات فوراً بدون فورمات."
                ),
            },
            {
                "id": "05_verify",
                "bg": "bg_healthy.jpg",
                "accent": (60, 235, 145),
                "step_label": "النتيجة: تم الإصلاح بنجاح",
                "headline": "الكرت سليم وملفاتك بأمان!",
                "subline": "لا تنسَ الإخراج الآمن دائماً",
                "terminal_title": "PowerShell — Verified Healthy",
                "terminal_lines": [
                    ("cmd", "PS> Get-Volume -DriveLetter E"),
                    ("ok", "E:  exFAT  Healthy  OK  119.08 GB"),
                    ("ok", "chkdsk E: -> Found no problems."),
                    ("info", "Recovered 3 fragments -> E:\\FOUND.000"),
                ],
                "caption": "الكود كامل على GitHub برخصة MIT",
                "narration": (
                    "خلال ثوانٍ رجع الكرت سليماً وكل ملفاتك بأمان، مع استعادة 3 أجزاء في FOUND.000. "
                    "استخدم الإخراج الآمن دائماً، والكود كامل على GitHub!"
                ),
            },
        ],
    },
    "ru": {
        "voice": "ru-RU-DmitryNeural",
        "fallback_voices": ["ru-RU-SvetlanaNeural"],
        "rate": "+14%",
        "rtl": False,
        "font_bold": FONT_RU_BOLD,
        "font_reg": FONT_RU_REG,
        "badge": "РЕМОНТ SD-КАРТЫ | WINDOWS",
        "footer": "Без форматирования • Без потери данных",
        "output": "sd_card_fix_ru.mp4",
        "scenes": [
            {
                "id": "01_hook",
                "bg": "bg_warning.jpg",
                "accent": (255, 110, 80),
                "step_label": "ПРОБЛЕМА",
                "headline": "SD-карта просит исправления?",
                "subline": "Не форматируйте её!",
                "terminal_title": "Windows PowerShell — Status",
                "terminal_lines": [
                    ("cmd", "PS> Get-Volume -DriveLetter E"),
                    ("dim", "Drive  FileSystem  Health   Status"),
                    ("err", "E:     exFAT       Warning  Full Repair Needed"),
                    ("info", "Size: 119.08 GB | Data: ~3.71 GB (1,075 files)"),
                ],
                "caption": "Чиним карту 128 ГБ без удаления файлов",
                "narration": (
                    "Карта памяти требует исправления? Не форматируйте её! "
                    "Смотрите, как я починил SD-карту на 128 гигабайт без потери файлов."
                ),
            },
            {
                "id": "02_inspect",
                "bg": "bg_warning.jpg",
                "accent": (255, 180, 60),
                "step_label": "ШАГ 1: ДИАГНОСТИКА",
                "headline": "Проверяем диск в PowerShell",
                "subline": "Безопасный осмотр без записи",
                "terminal_title": "PowerShell — Read-Only Inspection",
                "terminal_lines": [
                    ("cmd", "PS> Get-Disk | Format-Table"),
                    ("out", "Disk 1  Realtek Card Reader  Online  119.08 GB"),
                    ("cmd", "PS> Get-ChildItem E:\\"),
                    ("ok", "DCIM/  Pictures/  Movies/  Documents/  Android/"),
                ],
                "caption": "Все папки читаются — карта жива",
                "narration": (
                    "Сначала безопасная диагностика в PowerShell: Get-Disk и Get-Volume. "
                    "Диск E с exFAT показал ошибку и требовал ремонта, но все файлы читались."
                ),
            },
            {
                "id": "03_scan",
                "bg": "bg_warning.jpg",
                "accent": (255, 150, 70),
                "step_label": "ШАГ 2: ПОИСК ОШИБКИ",
                "headline": "Сканируем через CHKDSK",
                "subline": "Режим только чтения — ищем причину",
                "terminal_title": "PowerShell — chkdsk E:",
                "terminal_lines": [
                    ("cmd", "PS> chkdsk E:"),
                    ("err", "Corruption found in volume bitmap."),
                    ("ok", "0 KB in bad sectors."),
                    ("info", "3,888,000 KB in 1,075 files."),
                ],
                "caption": "Сбой битовой карты • 0 битых секторов",
                "narration": (
                    "Запускаем проверку только для чтения: chkdsk E. "
                    "Нашли сбой битовой карты тома и ноль битых секторов — карта аппаратно исправна."
                ),
            },
            {
                "id": "04_repair",
                "bg": "bg_healthy.jpg",
                "accent": (45, 220, 180),
                "step_label": "ШАГ 3: ВОССТАНОВЛЕНИЕ",
                "headline": "Чиним одной командой",
                "subline": "Исправление файловой системы на месте",
                "terminal_title": "PowerShell — chkdsk E: /f /x",
                "terminal_lines": [
                    ("cmd", "PS> chkdsk E: /f /x"),
                    ("dim", "Verifying files and folders... 100%"),
                    ("ok", "Windows has made corrections to the file system."),
                    ("ok", "No further action is required."),
                ],
                "caption": "chkdsk E: /f /x  — быстро и без потерь",
                "narration": (
                    "Исправляем одной командой: chkdsk E слэш F слэш X. "
                    "Она размонтирует том и чинит файловую систему на месте."
                ),
            },
            {
                "id": "05_verify",
                "bg": "bg_healthy.jpg",
                "accent": (60, 235, 145),
                "step_label": "ГОТОВО: ДИСК ЗДОРОВ",
                "headline": "Все файлы сохранены!",
                "subline": "Всегда безопасно извлекайте карту",
                "terminal_title": "PowerShell — Verified Healthy",
                "terminal_lines": [
                    ("cmd", "PS> Get-Volume -DriveLetter E"),
                    ("ok", "E:  exFAT  Healthy  OK  119.08 GB"),
                    ("ok", "chkdsk E: -> Found no problems."),
                    ("info", "Recovered 3 fragments -> E:\\FOUND.000"),
                ],
                "caption": "Скрипт и промпт на GitHub (MIT License)",
                "narration": (
                    "Через секунды диск здоров, все 1078 файлов на месте, а 3 фрагмента в FOUND.000. "
                    "Используйте безопасное извлечение! Скрипт на GitHub под MIT."
                ),
            },
        ],
    },
}


def shape_line(text: str, rtl: bool) -> str:
    if not rtl:
        return text
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    rtl: bool,
) -> list[str]:
    words = text.split(" ")
    lines: list[str] = []
    cur: list[str] = []
    for word in words:
        trial = " ".join(cur + [word])
        shaped = shape_line(trial, rtl)
        bbox = draw.textbbox((0, 0), shaped, font=font)
        if (bbox[2] - bbox[0]) <= max_width or not cur:
            cur.append(word)
        else:
            lines.append(" ".join(cur))
            cur = [word]
    if cur:
        lines.append(" ".join(cur))
    return [shape_line(line, rtl) for line in lines]


def load_bg(bg_name: str) -> Image.Image:
    bg_path = ASSETS_DIR / bg_name
    if not bg_path.exists():
        alt = bg_path.with_suffix(".png")
        if alt.exists():
            bg_path = alt
    if bg_path.exists():
        img = Image.open(bg_path).convert("RGB")
        scale = max(WIDTH / img.width, HEIGHT / img.height)
        resized = img.resize(
            (int(round(img.width * scale)), int(round(img.height * scale))),
            Image.Resampling.LANCZOS,
        )
        left = (resized.width - WIDTH) // 2
        top = (resized.height - HEIGHT) // 2
        return resized.crop((left, top, left + WIDTH, top + HEIGHT))

    arr = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    y = np.linspace(0, 1, HEIGHT)[:, None]
    arr[:, :, 0] = (11 + 14 * y).astype(np.uint8)
    arr[:, :, 1] = (16 + 22 * y).astype(np.uint8)
    arr[:, :, 2] = (32 + 36 * y).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def draw_rounded_rect(
    overlay: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
    width: int = 2,
) -> None:
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def build_frame(
    bg: Image.Image,
    lang_cfg: dict[str, Any],
    scene: dict[str, Any],
    scene_idx: int,
    total_scenes: int,
    visible_lines: int,
) -> Image.Image:
    """Compose a full 1080x1920 RGB frame for a scene at `visible_lines` revealed."""
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    rtl: bool = lang_cfg["rtl"]
    accent: tuple[int, int, int] = scene["accent"]

    # Dark readability scrim over upper & middle areas, revealing glowing microSD card below
    grad = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    ys = np.linspace(0.0, 1.0, HEIGHT)[:, None]
    alpha = np.where(
        ys < 0.72,
        195 - 35 * (ys / 0.72),
        160 * (1.0 - (ys - 0.72) / 0.28) + 75,
    )
    grad[:, :, 0] = 8
    grad[:, :, 1] = 12
    grad[:, :, 2] = 24
    grad[:, :, 3] = np.clip(alpha, 55, 215).astype(np.uint8)
    overlay = Image.alpha_composite(overlay, Image.fromarray(grad, mode="RGBA"))
    draw = ImageDraw.Draw(overlay)

    f_badge = ImageFont.truetype(lang_cfg["font_bold"], 30)
    f_step = ImageFont.truetype(lang_cfg["font_bold"], 36)
    f_head = ImageFont.truetype(lang_cfg["font_bold"], 68)
    f_sub = ImageFont.truetype(lang_cfg["font_reg"], 42)
    f_term_title = ImageFont.truetype(FONT_MONO_BOLD, 28)
    f_term = ImageFont.truetype(FONT_MONO_BOLD, 30)
    f_cap = ImageFont.truetype(lang_cfg["font_bold"], 40)
    f_foot = ImageFont.truetype(lang_cfg["font_reg"], 28)

    # 1. Segmented progress bar
    bar_y = 95
    bar_margin = 70
    gap = 14
    seg_w = (WIDTH - 2 * bar_margin - gap * (total_scenes - 1)) // total_scenes
    for i in range(total_scenes):
        x0 = bar_margin + i * (seg_w + gap)
        x1 = x0 + seg_w
        fill = (*accent, 255) if i <= scene_idx else (255, 255, 255, 65)
        draw.rounded_rectangle((x0, bar_y, x1, bar_y + 10), radius=5, fill=fill)

    # 2. Top badge
    badge_text = shape_line(lang_cfg["badge"], rtl)
    bb = draw.textbbox((0, 0), badge_text, font=f_badge)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx0, bx1 = (WIDTH - bw) // 2 - 34, (WIDTH + bw) // 2 + 34
    by0, by1 = 140, 140 + bh + 30
    draw_rounded_rect(
        overlay,
        (bx0, by0, bx1, by1),
        radius=28,
        fill=(18, 28, 48, 210),
        outline=(*accent, 220),
        width=3,
    )
    draw = ImageDraw.Draw(overlay)
    draw.text(((WIDTH - bw) // 2, by0 + 13), badge_text, font=f_badge, fill=(235, 245, 255, 255))

    # 3. Step pill
    step_text = shape_line(f"{scene['step_label']}  ({scene_idx + 1}/{total_scenes})", rtl)
    sb = draw.textbbox((0, 0), step_text, font=f_step)
    sw = sb[2] - sb[0]
    draw.text(((WIDTH - sw) // 2, 240), step_text, font=f_step, fill=(*accent, 255))

    # 4. Headline
    head_lines = wrap_text(draw, scene["headline"], f_head, WIDTH - 120, rtl)
    y_cursor = 310
    for line in head_lines:
        lb = draw.textbbox((0, 0), line, font=f_head)
        lw, lh = lb[2] - lb[0], lb[3] - lb[1]
        draw.text(((WIDTH - lw) // 2 + 3, y_cursor + 4), line, font=f_head, fill=(0, 0, 0, 180))
        draw.text(((WIDTH - lw) // 2, y_cursor), line, font=f_head, fill=(255, 255, 255, 255))
        y_cursor += lh + 22

    # 5. Subline
    sub_lines = wrap_text(draw, scene["subline"], f_sub, WIDTH - 140, rtl)
    y_cursor += 12
    for line in sub_lines:
        lb = draw.textbbox((0, 0), line, font=f_sub)
        lw, lh = lb[2] - lb[0], lb[3] - lb[1]
        draw.text(((WIDTH - lw) // 2, y_cursor), line, font=f_sub, fill=(195, 215, 235, 245))
        y_cursor += lh + 16

    # 6. Terminal card
    card_x0, card_x1 = 64, WIDTH - 64
    card_y0 = max(610, y_cursor + 38)
    card_y1 = card_y0 + 460

    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle(
        (card_x0 - 8, card_y0 - 8, card_x1 + 8, card_y1 + 8),
        radius=34,
        fill=(*accent, 55),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    overlay = Image.alpha_composite(overlay, glow)

    draw_rounded_rect(
        overlay,
        (card_x0, card_y0, card_x1, card_y1),
        radius=28,
        fill=(12, 17, 29, 238),
        outline=(*accent, 195),
        width=3,
    )
    draw = ImageDraw.Draw(overlay)

    title_bar_h = 64
    draw.rounded_rectangle(
        (card_x0 + 2, card_y0 + 2, card_x1 - 2, card_y0 + title_bar_h),
        radius=26,
        fill=(22, 31, 50, 245),
    )
    draw.rectangle(
        (card_x0 + 2, card_y0 + title_bar_h - 20, card_x1 - 2, card_y0 + title_bar_h),
        fill=(22, 31, 50, 245),
    )
    for idx, col in enumerate([(255, 95, 86, 255), (255, 189, 46, 255), (39, 201, 63, 255)]):
        cx, cy = card_x0 + 36 + idx * 32, card_y0 + 32
        draw.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=col)

    draw.text(
        (card_x0 + 145, card_y0 + 18),
        scene["terminal_title"],
        font=f_term_title,
        fill=(165, 185, 215, 255),
    )

    color_map = {
        "cmd": (110, 220, 255, 255),
        "out": (235, 242, 250, 255),
        "dim": (145, 165, 195, 240),
        "err": (255, 115, 95, 255),
        "ok": (80, 245, 155, 255),
        "info": (255, 215, 110, 255),
    }
    ty = card_y0 + title_bar_h + 36
    max_term_w = (card_x1 - card_x0) - 64
    for kind, text in scene["terminal_lines"][:visible_lines]:
        col = color_map.get(kind, (235, 242, 250, 255))
        font_use = f_term
        tb = draw.textbbox((0, 0), text, font=font_use)
        if (tb[2] - tb[0]) > max_term_w:
            font_use = ImageFont.truetype(FONT_MONO_BOLD, 25)
        draw.text((card_x0 + 32, ty), text, font=font_use, fill=col)
        ty += 82

    # 7. Takeaway pill
    cap_y0 = card_y1 + 52
    cap_lines = wrap_text(draw, scene["caption"], f_cap, WIDTH - 170, rtl)
    total_cap_h = sum(
        (draw.textbbox((0, 0), ln, font=f_cap)[3] - draw.textbbox((0, 0), ln, font=f_cap)[1]) + 14
        for ln in cap_lines
    )
    cap_y1 = cap_y0 + total_cap_h + 44
    draw_rounded_rect(
        overlay,
        (74, cap_y0, WIDTH - 74, cap_y1),
        radius=24,
        fill=(15, 24, 42, 225),
        outline=(*accent, 235),
        width=3,
    )
    draw = ImageDraw.Draw(overlay)
    cy = cap_y0 + 22
    for ln in cap_lines:
        lb = draw.textbbox((0, 0), ln, font=f_cap)
        lw, lh = lb[2] - lb[0], lb[3] - lb[1]
        draw.text(((WIDTH - lw) // 2, cy), ln, font=f_cap, fill=(255, 255, 255, 255))
        cy += lh + 14

    # 8. Footer tagline
    foot_text = shape_line(lang_cfg["footer"], rtl)
    fb = draw.textbbox((0, 0), foot_text, font=f_foot)
    fw = fb[2] - fb[0]
    draw.text(((WIDTH - fw) // 2, HEIGHT - 155), foot_text, font=f_foot, fill=(185, 205, 225, 210))

    return Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


async def synth_with_retry(
    text: str,
    voices: list[str],
    rate: str,
    out_mp3: Path,
) -> str:
    last_err: Exception | None = None
    for voice in voices:
        for attempt in range(1, 5):
            try:
                comm = edge_tts.Communicate(text, voice=voice, rate=rate)
                await comm.save(str(out_mp3))
                if out_mp3.exists() and out_mp3.stat().st_size > 1000:
                    return voice
            except Exception as exc:
                last_err = exc
                print(f"  retry {attempt}/4 for {voice}: {exc}", flush=True)
                await asyncio.sleep(1.5 * attempt)
    raise RuntimeError(f"TTS failed for all voices {voices}: {last_err}")


async def generate_tts_for_lang(lang: str, cfg: dict[str, Any]) -> list[tuple[Path, float]]:
    audio_dir = BUILD_DIR / lang / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    voices = [cfg["voice"], *cfg.get("fallback_voices", [])]
    results: list[tuple[Path, float]] = []
    for scene in cfg["scenes"]:
        out_mp3 = audio_dir / f"{scene['id']}.mp3"
        used_voice = await synth_with_retry(scene["narration"], voices, cfg["rate"], out_mp3)
        dur = probe_duration(out_mp3)
        results.append((out_mp3, dur))
        print(f"[{lang}] TTS {scene['id']} ({used_voice}): {dur:.2f}s", flush=True)
    return results


def generate_ambient_bed(duration_sec: float, out_wav: Path) -> None:
    """Synthesize a clean, subtle dark-tech ambient chord bed to sit softly under the narration."""
    sr = 48000
    n = int(sr * duration_sec)
    t = np.linspace(0, duration_sec, n, endpoint=False, dtype=np.float64)

    freqs = [110.0, 164.81, 246.94, 261.63]
    sig = np.zeros(n, dtype=np.float64)
    for i, f in enumerate(freqs):
        lfo = 0.65 + 0.35 * np.sin(2.0 * math.pi * (0.18 + 0.05 * i) * t + i)
        sig += (0.25 / (i + 1)) * lfo * np.sin(2.0 * math.pi * f * t)

    pulse_env = np.exp(-((t % 0.5) * 14.0))
    sig += 0.14 * pulse_env * np.sin(2.0 * math.pi * 55.0 * t)

    fade = int(sr * 0.6)
    if n > 2 * fade:
        sig[:fade] *= np.linspace(0.0, 1.0, fade)
        sig[-fade:] *= np.linspace(1.0, 0.0, fade)

    sig = sig / (np.max(np.abs(sig)) + 1e-9) * 0.14
    pcm = (sig * 32767.0).astype(np.int16)
    stereo = np.column_stack((pcm, pcm)).ravel()

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def render_video_for_lang(lang: str, cfg: dict[str, Any], audio_items: list[tuple[Path, float]]) -> Path:
    work_dir = BUILD_DIR / lang
    frames_dir = work_dir / "frames"
    preview_dir = work_dir / "previews"
    frames_dir.mkdir(parents=True, exist_ok=True)
    preview_dir.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    bgs: dict[str, Image.Image] = {}
    for sc in cfg["scenes"]:
        if sc["bg"] not in bgs:
            bgs[sc["bg"]] = load_bg(sc["bg"])

    # Build padded per-scene WAVs and concatenate into full voice track
    pad_sec = 0.30
    scene_durs: list[float] = []
    padded_wavs: list[Path] = []
    for idx, (mp3_path, dur) in enumerate(audio_items):
        tail = 0.70 if idx == len(audio_items) - 1 else pad_sec
        scene_durs.append(dur + tail)
        wav_path = work_dir / f"scene_{idx:02d}.wav"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(mp3_path),
                "-af", f"apad=pad_dur={tail:.3f},loudnorm=I=-15:TP=-1.5:LRA=11",
                "-ar", "48000", "-ac", "2",
                str(wav_path),
            ],
            check=True,
        )
        padded_wavs.append(wav_path)

    concat_audio = work_dir / "audio_concat.txt"
    concat_audio.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in padded_wavs),
        encoding="utf-8",
    )
    voice_full = work_dir / "voice_full.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_audio),
            "-c:a", "pcm_s16le", str(voice_full),
        ],
        check=True,
    )

    total_dur = probe_duration(voice_full)
    bed_wav = work_dir / "ambient_bed.wav"
    generate_ambient_bed(total_dur, bed_wav)

    mixed_wav = work_dir / "mixed_audio.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(voice_full),
            "-i", str(bed_wav),
            "-filter_complex",
            "[0:a]volume=1.0[v];[1:a]volume=0.22[b];[v][b]amix=inputs=2:duration=first:dropout_transition=1[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "2",
            str(mixed_wav),
        ],
        check=True,
    )

    # Render progressive terminal-reveal stills (just 4 stills per scene = 20 PNGs total!)
    # and assemble in FFmpeg with crisp timing and subtle fade-in per scene — ~10x faster!
    video_concat_lines: list[str] = []
    total_scenes = len(cfg["scenes"])
    last_frame_path: Path | None = None

    for sc_idx, (sc, sc_dur) in enumerate(zip(cfg["scenes"], scene_durs)):
        bg = bgs[sc["bg"]]
        num_lines = len(sc["terminal_lines"])
        reveal_window = sc_dur * 0.52
        step_dur = reveal_window / max(1, num_lines - 1) if num_lines > 1 else sc_dur
        hold_dur = max(0.5, sc_dur - reveal_window)

        for vis in range(1, num_lines + 1):
            img = build_frame(bg, cfg, sc, sc_idx, total_scenes, vis)
            frame_path = frames_dir / f"{sc['id']}_l{vis}.png"
            img.save(frame_path)
            if vis == num_lines:
                img.save(preview_dir / f"{sc['id']}.png")
            dur = hold_dur if vis == num_lines else step_dur
            video_concat_lines.append(f"file '{frame_path.as_posix()}'")
            video_concat_lines.append(f"duration {dur:.4f}")
            last_frame_path = frame_path

    if last_frame_path is not None:
        video_concat_lines.append(f"file '{last_frame_path.as_posix()}'")

    video_concat = work_dir / "video_concat.txt"
    video_concat.write_text("\n".join(video_concat_lines) + "\n", encoding="utf-8")

    out_mp4 = OUTPUT_DIR / cfg["output"]
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(video_concat),
            "-i", str(mixed_wav),
            "-vf", f"fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.0, total_dur - 0.45):.2f}:d=0.45",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19",
            "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart",
            "-shortest",
            str(out_mp4),
        ],
        check=True,
    )

    final_dur = probe_duration(out_mp4)
    print(f"[{lang}] Rendered {out_mp4} ({final_dur:.2f}s, {out_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)
    return out_mp4


async def main() -> None:
    targets = sys.argv[1:] if len(sys.argv) > 1 else ["ar", "ru"]
    for lang in targets:
        if lang not in SHORTS_CONFIG:
            raise SystemExit(f"Unknown language '{lang}'. Choose from: {list(SHORTS_CONFIG)}")
        cfg = SHORTS_CONFIG[lang]
        audio_items = await generate_tts_for_lang(lang, cfg)
        render_video_for_lang(lang, cfg, audio_items)


if __name__ == "__main__":
    asyncio.run(main())
