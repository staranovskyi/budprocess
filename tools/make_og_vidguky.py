# -*- coding: utf-8 -*-
"""Картинка для прев'ю сторінки відгуків у месенджерах і соцмережах: og-vidguky.jpg, 1200×630 (2026-12-12).
Шаблон — tools/og_vidguky.html (фірмовий стиль сайту: IBM Plex Sans/Mono, темний фон, жовтий кут; праворуч абстрактні картки
відгуків без вигаданого тексту). Знімок робить Chromium через Playwright (шрифти з Google Fonts — потрібен інтернет).
Запуск: python tools/make_og_vidguky.py <тека лендингу>  (python з playwright, напр. .venv сервісу)."""
import os
import pathlib
import sys
from playwright.sync_api import sync_playwright

LAND = pathlib.Path(sys.argv[1])
src = (LAND / "tools" / "og_vidguky.html").resolve().as_uri()
png = LAND / "tools" / "_og_vidguky.png"
out = LAND / "og-vidguky.jpg"
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
    page.goto(src, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.fonts.check('700 76px \"IBM Plex Sans\"')"), "шрифт IBM Plex Sans не завантажився"
    page.screenshot(path=str(png), type="png")
    b.close()
from PIL import Image
Image.open(png).convert("RGB").save(out, "JPEG", quality=90, optimize=True, progressive=True)
png.unlink()
print(out, os.path.getsize(out), "байт")
