# -*- coding: utf-8 -*-
"""Вставляє блок відгуків (tools/reviews_block.html) на сторінки лендингу між мітками <!--reviews-block:start--> … :end-->
(2026-12-15). Повторний запуск оновлює блок на місці. Блок сам ховається, поки опублікованих відгуків (для цієї сторінки) немає.
Стилі й скрипт — усередині блоку в <main>: analiz-tsin.html — основа для довідника, портфоліо й відгуків, але ті беруть з неї лише
<head>, шапку, футер і скрипти після футера, тож блок туди не потрапляє.
Запуск: python tools/insert_reviews_block.py <тека лендингу>"""
import io
import pathlib
import sys

LAND = pathlib.Path(sys.argv[1])
TPL = (LAND / "tools" / "reviews_block.html").read_text(encoding="utf-8").replace("\r\n", "\n").strip()
START, END = "<!--reviews-block:start-->", "<!--reviews-block:end-->"
# сторінка → (послуги для фільтра через кому; порожньо — усі) і перед якою секцією ставити блок, якщо його ще немає
PAGES = {
    "index.html": ("", '<section id="how">'),
    "analiz-tsin.html": ("turnkey,analiz,codes,avk", '<section id="objects">'),
    "koshtorysy.html": ("estimate,review", '<section id="contact">'),
}

for name, (svc, before) in PAGES.items():
    p = LAND / name
    raw = io.open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    s = raw.replace("\r\n", "\n")
    block = START + "\n" + TPL.replace("{svc}", svc) + "\n" + END + "\n\n"
    if START in s:
        a, b = s.index(START), s.index(END) + len(END)
        s = s[:a] + block.rstrip("\n") + s[b:]
    else:
        assert s.count(before) == 1, (name, before)
        s = s.replace(before, block + before)
    io.open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", nl))
    print(name, "ok", svc or "усі послуги")
