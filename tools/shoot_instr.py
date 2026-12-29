"""Скріншоти кроків онлайн-сервісу для сторінки /instrukciya — з демо-стенда (tools/demo_stand.py у kbp_tool_stage1).

Стенд:   .venv\\Scripts\\python tools\\demo_stand.py --dir <порожня тека> --port 8097 --seconds 25   (у kbp_tool_stage1)
Запуск:  <kbp_tool_stage1>\\.venv\\Scripts\\python tools/shoot_instr.py [--base http://127.0.0.1:8097]
Знімки → img/instr/NN-назва.png (1280×800, 2x), далі tools/instr_webp.py. Тестовий баланс гостя на знімках — 150 грн, як на сайті
(на стенді 500, щоб вистачило на задачу).
"""
import argparse, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "img" / "instr"
DEMO = pathlib.Path(r"D:\bud\budprocess\Демо")


def steps_1_3(pg, a, shot, guest):
    pg.goto(a.base + "/"); pg.wait_for_timeout(1500)
    shot("01-home")
    pg.locator("button:has-text('Увійти'):visible").first.click(); pg.wait_for_timeout(600)
    pg.locator("input[type=email]:visible").first.fill(a.email)
    shot("02-login")
    guest["on"] = False
    pg.locator("dialog[open] button.btn-amber:visible").first.click(); pg.wait_for_timeout(2500)
    pg.goto(a.base + "/"); pg.wait_for_timeout(1200)

    # файл на головній → сервіс пропонує послугу → «Аналіз цін»
    pg.set_input_files("#hm_fi", a.pvr)
    pg.wait_for_selector("#hm_res [data-go]", timeout=60000); pg.wait_for_timeout(500)
    shot("01b-choice")
    pg.locator("#hm_res [data-go=analysis], #hm_res [data-go=tool]").first.click()
    pg.wait_for_selector("#go:visible", timeout=60000); pg.wait_for_timeout(2500)
    shot("03-cost", "#steps")
    pg.locator("#go").click()
    pg.wait_for_selector("#poslist .act button, #poslist button", timeout=120000); pg.wait_for_timeout(2500)
    print(pg.url, flush=True)
    shot("04-codes", "#steps")

    btn = pg.locator("#poslist button:has-text('Уточнити')").first
    btn.click(); pg.wait_for_timeout(2500)
    pg.evaluate("""() => { const w = document.createTreeWalker(document.getElementById('poslist'), 4), d = [];
        while (w.nextNode()) if (/^\\s*демо:/.test(w.currentNode.data)) d.push(w.currentNode); d.forEach(n => n.data = ''); }""")   # пояснення стенда
    shot("06-manual", "#poslist")
    pg.locator("#poslist button:has-text('Згорнути')").first.click(); pg.wait_for_timeout(500)

    pg.locator("#skip60").check(); pg.wait_for_timeout(600)
    shot("06b-prices-start", "#prices")
    pg.locator("#skip60").uncheck(); pg.wait_for_timeout(600)
    pg.locator("#pr_start").click()
    pg.wait_for_function("() => /[1-9]\\d?\\s*%/.test(document.getElementById('pr_st').textContent)", timeout=60000, polling=500)
    shot("07-prices-progress", "#prices")
    pg.wait_for_selector("#pr_done:visible", timeout=90000); pg.wait_for_timeout(1500)
    shot("08-prices-done", "#prices")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8097")
    ap.add_argument("--pvr", default=str(DEMO / "Демо_ПВР_тестовий_обʼєкт.xlsx"))
    ap.add_argument("--kp", required=True, help="Демо_КП.pdf з теки стенда (--dir): вигаданий постачальник; справжніх КП на знімках не показуємо")
    ap.add_argument("--email", default="kostorys@example.com")
    ap.add_argument("--job", default="", help="дозняти КП, файли й «Мої задачі» у вже готовій задачі цього користувача")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-dev-shm-usage", "--disable-gpu"])
        ctx = b.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=2, locale="uk-UA", timezone_id="Europe/Kyiv")
        pg = ctx.new_page()

        guest = {"on": True}

        def me(route):
            r = route.fetch()
            j = r.json()
            j["trial"] = 150.0
            j["smtp"] = guest["on"]          # вікно входу, як на сайті: лист з посиланням
            route.fulfill(response=r, json=j)
        pg.route("**/price-analysis/me", me)

        def shot(name, sel=None, top=96):
            pg.add_style_tag(content=".help-fab{visibility:hidden!important}")
            pg.mouse.move(5, 795)
            if sel:
                pg.evaluate("([s,t]) => { const e = document.querySelector(s); window.scrollBy(0, e.getBoundingClientRect().top - t); }", [sel, top])
            pg.wait_for_timeout(500)
            pg.screenshot(path=str(OUT / f"{name}.png"))
            print("shot", name, flush=True)

        if a.job:
            guest["on"] = False
            ctx.request.post(a.base + "/price-analysis/login", form={"email": a.email})
            pg.goto(f"{a.base}/analiz-tsin#job={a.job}"); pg.wait_for_selector("#pr_done:visible", timeout=30000); pg.wait_for_timeout(1500)
        else:
            steps_1_3(pg, a, shot, guest)

        pg.set_input_files("#kp_fi", a.kp)
        pg.wait_for_function("() => /Знайдено збігів/.test(document.getElementById('kp_list').innerText)", timeout=60000, polling=500)
        pg.wait_for_timeout(2000)
        shot("10-kp-done", "#kpblk")
        shot("11-files", "#files")
        pg.goto(a.base + "/#tasks"); pg.reload(); pg.wait_for_timeout(2000)
        # міста в назві демо-об'єкта на знімку не показуємо
        pg.evaluate("""() => { const w = document.createTreeWalker(document.body, 4); while (w.nextNode()) if (/м\\. Київ/.test(w.currentNode.data)) w.currentNode.data = w.currentNode.data.replace(/\\s*·\\s*м\\. Київ/, ' (приклад)'); }""")
        shot("13-tasks")
        b.close()


if __name__ == "__main__":
    main()
