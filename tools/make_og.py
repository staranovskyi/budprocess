# -*- coding: utf-8 -*-
"""Картинки для прев'ю в месенджерах і соцмережах (1200×630) з HTML-шаблонів tools/og_*.html (2026-12-12).
Знімок робить Chromium через Playwright (шрифти IBM Plex з Google Fonts — потрібен інтернет), далі JPEG.
Запуск: python tools/make_og.py <тека лендингу> <шаблон, напр. og_main.html> <вихідний файл, напр. og-image-3.jpg>
(python з playwright і pillow, напр. .venv сервісу). Нова картинка — нова назва файлу: месенджери кешують прев'ю за адресою."""
import os
import pathlib
import sys
from playwright.sync_api import sync_playwright
from PIL import Image

LAND, TPL, OUT = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
src = (LAND / "tools" / TPL).resolve().as_uri()
png = LAND / "tools" / "_og.png"
out = LAND / OUT
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
    page.goto(src, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.fonts.check('700 60px \"IBM Plex Sans\"')"), "шрифт IBM Plex Sans не завантажився"
    page.screenshot(path=str(png), type="png")
    b.close()
Image.open(png).convert("RGB").save(out, "JPEG", quality=90, optimize=True, progressive=True)
png.unlink()
print(out, os.path.getsize(out), "байт")
