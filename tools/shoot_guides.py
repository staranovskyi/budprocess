"""Знімки для інструкцій довідника 07, 08 і 11 — з локальних стендів kbp_tool_stage1 (без моделі й без оплат).

Стенди (кожен у своїй порожній теці --dir):
  tools\\demo_stand.py --port 8097
  tools\\review_stand.py --port 8098 --fake "D:\\bud\\budprocess\\Демо\\Відео_Перевірка\\файли\\findings"
  tools\\tender_stand.py --port 8099 --seconds 40 --fake "D:\\bud\\budprocess\\Демо\\Відео_Договірна\\файли\\vor"
Запуск: <kbp_tool_stage1>\\.venv\\Scripts\\python tools/shoot_guides.py avk|review|tender   (три окремі — можна одночасно)
Файли: будова АВК-5 вигадана (tests/test_avk.py), кошториси й томи — знеособлені копії, зроблені для відео.
"""
import glob, io, json, pathlib, sys, tempfile, time
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT.parent / "kbp_tool_stage1"
DEMO = ROOT.parent / "Демо"
EMAIL = "koshtorysnyk@example.com"

# На знімках не має бути справжніх об'єктів, адрес і сум, за якими їх можна знайти (вимога власника 2026-12-29).
# Суми договірної ціни знаходяться на Prozorro, тому їх підмінено так само, як у відео.
TENDER_OBJ = "Капітальний ремонт їдальні громадської будівлі (назву й адресу приховано)"
# Справжні значення — лише в локальному файлі: ця тека публікується разом із сайтом.
HIDE = json.loads((DEMO / "Відео_Договірна" / "підготовка" / "mask_guides.json").read_text(encoding="utf-8"))
MASK = "obj => { const R = " + json.dumps(HIDE["replace"]) + r""".map(x => [new RegExp(x[0], 'g'), x[1]]);
    const w = document.createTreeWalker(document.body, 4); while (w.nextNode()) { let t = w.currentNode.data; for (const [a, b] of R) t = t.replace(a, b); if (t !== w.currentNode.data) w.currentNode.data = t; }
    for (const s of ['#k_obj', '#v_job h1']) { const e = document.querySelector(s); if (e && e.textContent.trim()) e.textContent = obj; } }"""


def snap(pg, name, first, last, pad=(26, 26), left=".desk"):
    """Смуга сторінки від верху first до низу last, на ширину left."""
    pg.add_style_tag(content=".help-fab,header{visibility:hidden!important}")
    pg.mouse.move(2, 2)
    pg.wait_for_timeout(400)
    c = pg.evaluate("""([a,b,l]) => { const r = s => [...document.querySelectorAll(s)].filter(e => e.offsetParent).pop().getBoundingClientRect();
        const A = r(a), B = r(b), L = r(l); return {t: A.top + scrollY, b: B.bottom + scrollY, x: L.left, w: L.width}; }""", [first, last, left])
    png = pg.screenshot(full_page=True, clip={"x": c["x"] - 10, "y": c["t"] - pad[0], "width": c["w"] + 20, "height": c["b"] - c["t"] + pad[0] + pad[1]})
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    im.save(ROOT / "img" / f"{name}.webp", quality=84, method=6)
    print(name, im.size, flush=True)


def avk(pg, ctx):
    sys.path[:0] = [str(APP), str(APP / "tests")]
    import test_avk as t
    base = "http://127.0.0.1:8097"
    M = [t.mat("С124-7", 1, "Арматура А400С, діаметр 20 мм", "т", 50.0, 37500.0, mass=1.0),
         t.mat("С1424-11598", 3, "Бетон С16/20", "м3", 86.0, 3650.0),
         t.mat("С112-28", 1, "Деревина класу С27, 50х150", "м3", 3.0, 13000.0),
         t.mat("С112-28", 4, "Деревина класу С27, 50х200", "м3", 12.0, 13837.66),
         t.mat("С123-198", 0, "Вікно металопластикове", "шт", 16.0, 6800.0),
         t.mat("С1545-66-1", 2, "Кабель для сонячних панелей 1х6 мм2", "м", 100.0, 60.0, mass=0.0001),
         t.mat("С1545-66-1", 3, "Кабель ВВГ 5х4", "м", 40.0, 190.0, mass=0.0005)]
    PC, N = "Ціноутворюючий", "Неціноутворюючий (30%)"
    P = [("С124-7 варіант 1", M[0], PC, (42000.0, 41386.67, 43000.0)), ("С1424-11598 варіант 3", M[1], PC, (4526.59, 4480.0, 4570.0)),
         ("С112-28 варіант 1", M[2], N, (13000.0,)), ("С112-28 варіант 4", M[3], N, (12950.0,)), ("С123-198", M[4], N, (7000.0,)),
         ("С1545-66-1 варіант 2", M[5], N, (65.0,)), ("С1545-66-1 варіант 3", M[6], N, (201.92,))]
    d = pathlib.Path(tempfile.mkdtemp())
    ims, xl = d / "Капремонт_будівлі.ims", d / "price_analysis_exchange_file.xlsx"
    ims.write_bytes(t.make_ims(M))
    xl.write_bytes(t.analysis_xlsx([(c, m["name"], m["unit"], ty, p) for c, m, ty, ps in P for p in ps]))
    pg.goto(base + "/analiz-tsin-v-koshtorys"); pg.wait_for_timeout(1200)
    pg.set_input_files("#fi_i", str(ims)); pg.set_input_files("#fi_p", str(xl)); pg.wait_for_timeout(600)
    snap(pg, "avk-koshtorys", "h1", "#next_go", (6, 14))
    pg.unroute("**/price-analysis/me")      # далі баланс стенда: на 190 грн вистачає
    pg.reload(); pg.wait_for_timeout(1200)
    pg.set_input_files("#fi_i", str(ims)); pg.set_input_files("#fi_p", str(xl)); pg.wait_for_timeout(600)
    pg.click("#next_go"); pg.wait_for_selector("#prev_ok:visible", timeout=30000); pg.wait_for_timeout(500)
    snap(pg, "avk-card", "#steps", "#t_note", (12, 14))
    snap(pg, "avk-perevirka", "#steps", "#p_tot", (16, 30))
    snap(pg, "avk-zminy", "#p_rows_h", "#p_rows_tg", (30, 30))
    pg.fill("#em", "inzhener.koshtorysnyk@example.com"); pg.check("#consent")
    snap(pg, "avk-oplata", "#fname", "#back", (40, 26))
    pg.click("#go"); pg.wait_for_selector("#j_done:visible", timeout=30000); pg.wait_for_timeout(800)
    snap(pg, "avk-rezultat", "#j_title", "#j_howto", (16, 26))


def review(pg, ctx):
    base, F = "http://127.0.0.1:8098", DEMO / "Відео_Перевірка" / "файли"
    ctx.request.post(base + "/price-analysis/login", form={"email": EMAIL})
    pg.goto(base + "/perevirka-koshtorysu"); pg.wait_for_timeout(1200)
    est = [p for p in glob.glob(str(F / "*.pdf")) if p.endswith("-К.pdf")]
    pg.set_input_files("#fi_e", est); pg.wait_for_selector("#k_next:visible", timeout=60000); pg.wait_for_timeout(400)
    print(pg.inner_text("#k_obj"), "|", pg.inner_text("#k_meta"), flush=True)
    pg.evaluate("() => { document.getElementById('k_obj').textContent = 'Будівництво громадської будівлі (назву й адресу приховано)'; }")
    snap(pg, "review-koshtorys", "#s2", "#s2", (4, 4))
    if "short" in sys.argv:
        return
    pg.click("#k_next"); pg.wait_for_selector("#drop_v:visible", timeout=30000)
    pg.set_input_files("#fi_v", [p for p in glob.glob(str(F / "*.pdf")) if p not in est])
    pg.wait_for_function("() => { const b = document.getElementById('v_next'); return b.offsetParent && !b.disabled; }", timeout=90000, polling=500)
    pg.click("#v_next"); pg.wait_for_selector("#c_go:visible", timeout=30000); pg.wait_for_timeout(1000)
    print(pg.inner_text("#s4")[:900], flush=True)
    snap(pg, "review-vartist", "#s4", "#s4", (4, 4))


def tender(pg, ctx):
    base, F = "http://127.0.0.1:8099", DEMO / "Відео_Договірна" / "файли"
    ctx.request.post(base + "/price-analysis/login", form={"email": EMAIL})
    pg.goto(base + "/perevirka-dohovirnoi-tsiny"); pg.wait_for_timeout(1200)
    pg.set_input_files("#fi_e", glob.glob(str(F / "кошторис" / "*"))); pg.wait_for_selector("#k_next:visible", timeout=60000); pg.wait_for_timeout(400)
    pg.evaluate(MASK, TENDER_OBJ)
    snap(pg, "tnd-koshtorys", "#s2", "#k_rows", (4, 30))
    pg.click("#k_next"); pg.wait_for_selector("#drop_v:visible", timeout=30000)
    pg.set_input_files("#fi_v", glob.glob(str(F / "тд" / "*.pdf")))
    pg.wait_for_function("() => { const b = document.getElementById('v_next'); return b.offsetParent && !b.disabled; }", timeout=90000, polling=500)
    pg.click("#v_next"); pg.wait_for_selector("#c_go:visible", timeout=30000); pg.wait_for_timeout(1000)
    print(pg.inner_text("#s4")[:900], flush=True)
    snap(pg, "tnd-vartist", "#s4", "#s4", (4, 4))
    pg.click("#c_go")
    pg.wait_for_function("() => /сторінка (1[0-9]|[2-9][0-9]) з/.test(document.getElementById('j_run_t').textContent)", timeout=60000, polling=300)
    print(pg.inner_text("#v_job")[:400], flush=True)
    pg.evaluate(MASK, TENDER_OBJ)
    snap(pg, "tnd-progres", "#v_job", "#j_run_h", (10, 30), "#v_job")
    pg.wait_for_selector("#j_done:visible", timeout=90000); pg.wait_for_timeout(1500)
    pg.evaluate(MASK, TENDER_OBJ)
    snap(pg, "tnd-zvit", "#j_done", "#r_more_box", (4, 20), "#v_job")
    im = Image.open(ROOT / "img" / "tnd-zvit.webp")
    im.crop((0, 0, 1200, 630)).save(ROOT / "img" / "tnd-card.webp", quality=84, method=6)
    t = pg.inner_text("body")
    print("витік:", [x for x in HIDE["leak"] if x in t.replace("\u00a0", " ")])


if __name__ == "__main__":
    what = sys.argv[1]
    t0 = time.time()
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-gpu"])
        ctx = b.new_context(viewport={"width": 1240, "height": 900}, device_scale_factor=2, locale="uk-UA", timezone_id="Europe/Kyiv")
        pg = ctx.new_page()

        def me(route):          # тестовий баланс гостя — як на сайті
            x = route.fetch(); j = x.json(); j["trial"] = 150.0
            route.fulfill(response=x, json=j)
        pg.route("**/price-analysis/me", me)
        try:
            {"avk": avk, "review": review, "tender": tender}[what](pg, ctx)
        finally:
            b.close()
            print(what, round(time.time() - t0), "с")
