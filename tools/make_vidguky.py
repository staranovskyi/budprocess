# -*- coding: utf-8 -*-
"""Сторінка відгуків лендингу budprocess.com/vidguky (2026-12-11, рішення власника: відгуки на основному сайті, не в сервісі).
Оболонка (head, шапка, футер, скрипти) береться з analiz-tsin.html, як у make_portfolio.py.
Лендинг статичний (GitHub Pages), тому відгуки сторінка бере з сервісу: GET https://app.budprocess.com/price-analysis/reviews
(CORS для budprocess.com відкритий у kbp_tool/main.py). Написати відгук — у сервісі (app.budprocess.com/vidguky#write):
писати можуть лише ті, хто увійшов, а вхід є тільки там. Локально (tools/serve.py, localhost:8787) API — ?api=<адреса>,
типово демо-стенд http://localhost:8091.
Запуск: python tools/make_vidguky.py <тека лендингу>."""
import html
import io
import re
import sys

LAND = sys.argv[1]
src = io.open(LAND + r"\analiz-tsin.html", encoding="utf-8", newline="").read()
NL = "\r\n" if "\r\n" in src else "\n"
src = src.replace("\r\n", "\n")
ea = lambda s: html.escape(s, quote=True)

TITLE = "Відгуки про BudProcess: аналіз цін, коди КБП, кошториси | BudProcess"
DESC = ("Відгуки клієнтів про BudProcess: аналіз цін для ЄДЕССБ, коди КБП, ціни в кошторис АВК-5, "
        "перевірка кошторису.")
OG = "Відгуки про BudProcess"
URL = "https://budprocess.com/vidguky"

head, rest = src.split("<main>", 1)
tail = rest.split("</main>", 1)[1]
head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(TITLE)}</title>", head, count=1, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{ea(DESC)}">', head, count=1)
head = re.sub(r'<meta name="keywords" content="[^"]*">\n', "", head, count=1)
head = head.replace('href="https://budprocess.com/analiz-tsin">', f'href="{URL}">', 1)
head = re.sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>" + URL, head, count=1)
for prop in ('property="og:title"', 'name="twitter:title"'):
    head = re.sub(r"(<meta " + prop + r' content=")[^"]*', lambda m: m.group(1) + ea(OG), head, count=1)
for prop in ('property="og:description"', 'name="twitter:description"'):
    head = re.sub(r"(<meta " + prop + r' content=")[^"]*', lambda m: m.group(1) + ea(DESC), head, count=1)
ld = ('<script type="application/ld+json">\n{\n"@context": "https://schema.org",\n"@type": "WebPage",\n'
      f'"name": "Відгуки про BudProcess",\n"url": "{URL}",\n"description": "{DESC}",\n'
      '"isPartOf": { "@type": "WebSite", "name": "BudProcess", "url": "https://budprocess.com/" }\n}\n</script>')
head, n = re.subn(r'<script type="application/ld\+json">.*?</script>', lambda m: ld, head, count=1, flags=re.S)
assert n == 1
assert '<a href="/analiz-tsin" aria-current="page">' in head
head = head.replace('<a href="/analiz-tsin" aria-current="page">', '<a href="/analiz-tsin">', 1)
tail = tail.replace('<a class="btn btn-line" href="#contact">Під ключ</a>', '<a class="btn btn-line" href="/analiz-tsin#contact">Під ключ</a>', 1)
assert head.count('<a href="/vidguky">Відгуки</a>') == 1      # пункт верхнього меню (футер — у tail)
head = head.replace('<a href="/vidguky">Відгуки</a>', '<a href="/vidguky" aria-current="page">Відгуки</a>', 1)

CSS_PAGE = '''[hidden]{display:none !important}
/* шапка як на «Контактах»: крихти, великий заголовок зліва, підзаголовок */
.rv-top{padding-top:36px}
.crumbs{font-family:"IBM Plex Mono",monospace;font-size:12.5px;color:var(--muted);margin-bottom:18px}
.crumbs a{text-decoration:none;color:var(--muted)}.crumbs a:hover{color:var(--ink)}
.rv-top h1{font-size:clamp(28px,4.4vw,42px);line-height:1.15;margin:0 0 14px;max-width:none;text-align:left}
.rv-top .lead{font-size:18px;color:var(--muted);margin:0}
#reviews{padding:28px 0 72px}
.rv-grid{display:grid;grid-template-columns:300px minmax(0,1fr);gap:28px;align-items:start}
.rv-side{position:sticky;top:96px}
.rv-box{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:24px 22px 22px;box-shadow:var(--shadow)}
.rv-avg{display:flex;align-items:center;gap:14px}
.rv-avg big{font-size:48px;font-weight:600;line-height:1;letter-spacing:-.02em}
.rv-avg small{display:block;color:var(--muted);font-size:14px;margin-top:4px}
.rv-stars{position:relative;display:inline-block;color:#DAD5C8;font-size:18px;letter-spacing:2px;line-height:1;white-space:nowrap}
.rv-stars i{position:absolute;inset:0 auto 0 0;overflow:hidden;color:var(--amber-dark);font-style:normal}
.rv-avg .rv-stars{font-size:22px}
.rv-dist{list-style:none;margin:18px 0 0;padding:0;display:grid;gap:4px}
.rv-dist button{width:calc(100% + 12px);display:grid;grid-template-columns:30px 1fr 28px;align-items:center;gap:10px;background:none;border:0;padding:4px 6px;margin:0 -6px;border-radius:8px;font:inherit;font-size:14px;color:var(--ink);cursor:pointer;text-align:left}
.rv-dist button:hover:not(:disabled),.rv-dist button.on{background:var(--amber-soft)}
.rv-dist button:disabled{cursor:default;color:var(--muted)}
.rv-dist button span:last-child{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums}
.rv-bar{height:8px;border-radius:999px;background:#EEECE6;overflow:hidden}.rv-bar i{display:block;height:100%;background:var(--amber);border-radius:999px}
#sm_box[hidden]+.btn{margin-top:0 !important}
.rv-box .btn{width:100%;margin-top:20px;padding:13px 18px;font-size:16px}
.rv-rules{margin:14px 0 0;font-size:13.5px;color:var(--muted);line-height:1.5;text-align:center}
.rv-tools{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px}
.rv-chips{display:flex;gap:6px;flex-wrap:wrap}
.rv-chips button{font:inherit;font-size:14px;padding:6px 13px;border-radius:999px;border:1.5px solid var(--line);background:#fff;color:var(--ink);cursor:pointer}
.rv-chips button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.rv-tools select{font:inherit;font-size:14.5px;padding:8px 38px 8px 12px;border:1.5px solid var(--line);border-radius:10px;color:var(--ink);cursor:pointer;-webkit-appearance:none;appearance:none;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8' fill='none' stroke='%2316232E' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M1 1.5 6 6.5 11 1.5'/%3E%3C/svg%3E") no-repeat right 13px center}
.rv-flt{font-size:14px;color:var(--muted);margin:-4px 0 12px}
.rv-link{background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.rv-list{display:grid;gap:14px}
.rv-card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 22px}
.rv-who{display:flex;gap:12px;align-items:center}
.rv-av{flex:0 0 42px;height:42px;border-radius:50%;background:#EEF0EF;display:flex;align-items:center;justify-content:center;font-weight:600}
.rv-who b{font-weight:600}
.rv-who small{display:block;color:var(--muted);font-size:13.5px;line-height:1.4}
.rv-meta{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:12px 0 8px;font-size:13.5px;color:var(--muted)}
.rv-svc{display:inline-block;font-size:12.5px;font-weight:600;padding:2px 10px;border-radius:999px;background:#EEF0EF;color:var(--ink)}
.rv-svc.codes{background:#ECE8F7;color:#45357A}.rv-svc.avk{background:#E1EDF5;color:#1D4F73}.rv-svc.rev{background:#E6F1E8;color:#2B5A35}
.rv-txt{white-space:pre-line;font-size:16px;line-height:1.6;overflow-wrap:anywhere;margin:0}
.rv-txt.clamp{display:-webkit-box;-webkit-line-clamp:6;-webkit-box-orient:vertical;overflow:hidden}
.rv-more{margin-top:6px;font-size:14.5px}
.rv-reply{margin-top:14px;padding:12px 14px;border-left:3px solid var(--amber);background:var(--paper);border-radius:0 10px 10px 0}
.rv-reply b{font-size:14px}.rv-reply small{color:var(--muted);font-size:13px;margin-left:6px}
.rv-reply p{white-space:pre-line;font-size:15px;line-height:1.55;margin:4px 0 0}
.rv-empty{text-align:center;padding:44px 20px;border:1.5px dashed var(--line);border-radius:14px;color:var(--muted);font-size:15.5px}
.rv-empty b{display:block;color:var(--ink);font-size:18px;margin-bottom:6px}
.rv-moreb{display:flex;margin:18px auto 0;cursor:pointer;font:inherit;font-weight:600}
.rv-skel{height:140px;border-radius:14px;background:linear-gradient(90deg,#F1EFE9 25%,#F7F6F2 50%,#F1EFE9 75%);background-size:200% 100%;animation:rvsk 1.2s infinite}
@keyframes rvsk{to{background-position:-200% 0}}
.rv-panel{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:24px 26px;margin-bottom:22px;box-shadow:var(--shadow);scroll-margin-top:100px}
.rv-panel h2{font-size:22px;margin:0 0 4px;line-height:1.3}
.rv-panel .hint{color:var(--muted);font-size:15px;margin:0}
.rv-f{display:grid;gap:18px;margin-top:18px}
.rv-f label.l,.rv-f legend{display:block;font-weight:600;font-size:15px;margin-bottom:6px;padding:0}
.rv-f .opt{font-weight:400;color:var(--muted)}
.rv-f input[type=text],.rv-f input[type=email],.rv-f select,.rv-f textarea{width:100%;font:inherit;font-size:16px;padding:11px 13px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}
.rv-f select{-webkit-appearance:none;appearance:none;cursor:pointer;padding-right:44px;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8' fill='none' stroke='%2316232E' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M1 1.5 6 6.5 11 1.5'/%3E%3C/svg%3E") no-repeat right 16px center}
.rv-f textarea{min-height:140px;resize:vertical;line-height:1.5}
.rv-f input:focus,.rv-f select:focus,.rv-f textarea:focus{outline:none;border-color:var(--ink)}
.rv-f [aria-invalid=true]{border-color:#C24141 !important}
.rv-f fieldset{border:0;padding:0;margin:0;min-width:0}
.rv-two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.rv-ferr{color:#9B2C2C;font-size:14px;margin-top:6px}
.rv-cnt{font-size:13px;color:var(--muted);text-align:right;margin-left:auto;font-variant-numeric:tabular-nums}.rv-cnt.low{color:#9B2C2C}
/* емодзі під полем відгуку: кнопка відкриває панель, клік вставляє в позицію курсора */
.rv-under{position:relative;display:flex;align-items:center;gap:12px;margin-top:6px}
.rv-emo-b{display:inline-flex;align-items:center;gap:6px;font:inherit;font-size:14px;color:var(--muted);background:#fff;border:1.5px solid var(--line);border-radius:999px;padding:4px 12px 4px 8px;cursor:pointer}
.rv-emo-b span{font-size:18px;line-height:1}.rv-emo-b:hover,.rv-emo-b[aria-expanded=true]{border-color:var(--ink);color:var(--ink)}
.rv-emo{position:absolute;left:0;top:calc(100% + 6px);z-index:5;display:grid;grid-template-columns:repeat(8,40px);gap:2px;padding:8px;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow)}
.rv-emo button{width:40px;height:40px;font-size:22px;line-height:1;background:none;border:0;border-radius:8px;cursor:pointer}
.rv-emo button:hover,.rv-emo button:focus-visible{background:var(--amber-soft)}
@media(max-width:400px){.rv-emo{grid-template-columns:repeat(6,40px)}}
.rv-sub{font-size:13.5px;color:var(--muted);margin-top:6px;line-height:1.45}
.rv-rate{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.rv-srow{display:flex;gap:2px}
.rv-srow input{position:absolute;opacity:0;width:1px;height:1px}
.rv-srow label{font-size:36px;line-height:1;color:#DAD5C8;cursor:pointer;padding:2px;border-radius:8px;transition:color .1s,transform .1s}
.rv-srow label.on{color:var(--amber-dark)}.rv-srow label:hover{transform:scale(1.08)}
.rv-srow input:focus-visible+label{outline:3px solid var(--amber);outline-offset:2px}
.rv-rate .cap{font-size:15px;color:var(--muted)}
.rv-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.rv-acts{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.rv-acts .btn{padding:13px 26px;font-size:16px;cursor:pointer;border:0;font-family:inherit}
.rv-note{font-size:13.5px;color:var(--muted);line-height:1.5;margin:0}
.rv-note a{color:inherit}
.rv-thanks{display:flex;gap:14px;align-items:flex-start}
.rv-thanks svg{flex:0 0 auto;color:#2B7A4B;margin-top:3px}
.sr{position:absolute;left:-9999px}
.spin{display:inline-block;width:16px;height:16px;border:2.5px solid rgba(22,35,46,.25);border-top-color:var(--ink);border-radius:50%;animation:rvspin .8s linear infinite}
@keyframes rvspin{to{transform:rotate(360deg)}}
@media(max-width:560px){.rv-two{grid-template-columns:minmax(0,1fr)}.rv-panel{padding:18px 16px}.rv-acts .btn{width:100%}.rv-srow label{font-size:40px}}
@media(max-width:900px){.rv-grid{grid-template-columns:minmax(0,1fr);gap:20px}.rv-side{position:static}.rv-rules{display:none}}
@media(max-width:560px){.rv-card{padding:16px}}
'''

MAIN = '''<main>
<div class="wrap rv-top">
<div class="crumbs"><a href="/">Головна</a> → Відгуки</div>
<h1>Відгуки</h1>
<p class="lead">Що кажуть клієнти, які працювали з нами.</p>
</div>

<section id="reviews">
<div class="wrap">
<div class="rv-grid">
<aside class="rv-side" aria-label="Підсумок відгуків">
<div class="rv-box">
<div id="sm_box" hidden>
<div class="rv-avg"><big id="sm_avg">—</big><div><span class="rv-stars" id="sm_st" aria-hidden="true">★★★★★<i style="width:0">★★★★★</i></span><small id="sm_n">завантажуємо…</small></div></div>
<ul class="rv-dist" id="sm_dist" aria-label="Фільтр за оцінкою"></ul>
</div>
<a class="btn btn-amber" id="rv_write" href="#write">Написати відгук</a>
<p class="rv-rules">Публікуємо після перевірки, зазвичай протягом доби.</p>
</div>
</aside>

<div>
<section class="rv-panel" id="write" hidden>
<h2>Ваш відгук</h2>
<p class="hint">Розкажіть, що спрацювало, а що варто покращити. Це допомагає іншим і нам.</p>
<form class="rv-f" id="wf" novalidate>
<fieldset>
<legend id="w_rl">Оцінка</legend>
<div class="rv-rate" role="radiogroup" aria-labelledby="w_rl"><div class="rv-srow" id="w_stars"></div><span class="cap" id="w_cap" aria-live="polite">Оберіть від 1 до 5</span></div>
<div class="rv-ferr" id="e_rating" hidden></div>
</fieldset>
<div><label class="l" for="w_svc">Що ми для вас робили</label><select id="w_svc"></select></div>
<div>
<label class="l" for="w_text">Відгук</label>
<textarea id="w_text" maxlength="2000" aria-describedby="w_cnt e_text" placeholder="Що вам допомогло? Скільки часу зекономили? Що було незручно?"></textarea>
<div class="rv-under"><button class="rv-emo-b" id="w_emo_b" type="button" aria-expanded="false" aria-controls="w_emo"><span aria-hidden="true">😊</span>Емодзі</button><div class="rv-emo" id="w_emo" role="group" aria-label="Емодзі" hidden></div><div class="rv-cnt" id="w_cnt">0 / 2000</div></div>
<div class="rv-ferr" id="e_text" hidden></div>
</div>
<div class="rv-two">
<div><label class="l" for="w_name">Як вас підписати</label><input type="text" id="w_name" maxlength="60" autocomplete="name" placeholder="Олена Коваль" aria-describedby="e_name"><div class="rv-ferr" id="e_name" hidden></div></div>
<div><label class="l" for="w_role">Посада або компанія <span class="opt">(необов'язково)</span></label><input type="text" id="w_role" maxlength="80" autocomplete="organization-title" placeholder="кошторисниця, ТОВ «Будмонтаж»"></div>
</div>
<div><label class="l" for="w_email">Пошта <span class="opt">(необов'язково)</span></label><input type="email" id="w_email" maxlength="120" autocomplete="email" placeholder="name@example.com" aria-describedby="w_email_h e_email"><div class="rv-sub" id="w_email_h">На сайті не показуємо. Потрібна, щоб ми могли вам відповісти.</div><div class="rv-ferr" id="e_email" hidden></div></div>
<div class="rv-hp" aria-hidden="true"><label for="w_site">Сайт</label><input type="text" id="w_site" tabindex="-1" autocomplete="off"></div>
<div class="rv-ferr" id="e_form" hidden role="alert"></div>
<div class="rv-acts"><button class="btn btn-amber" id="w_go" type="submit">Надіслати відгук</button><button class="rv-link" id="w_x" type="button">Скасувати</button></div>
<p class="rv-note">Надсилаючи відгук, ви погоджуєтеся на публікацію імені, посади й тексту на цій сторінці (<a href="https://app.budprocess.com/price-analysis/privacy" target="_blank" rel="noopener">політика конфіденційності</a>). Відгук з'явиться після перевірки. Щоб змінити або видалити його, напишіть на <a href="mailto:budprocess@gmail.com">budprocess@gmail.com</a>.</p>
</form>
</section>
<section class="rv-panel" id="thanks" hidden tabindex="-1">
<div class="rv-thanks"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/></svg>
<div><h2>Дякуємо за відгук!</h2><p class="hint">Ми перевіримо його й опублікуємо на цій сторінці, зазвичай протягом доби.</p></div></div>
</section>
<div class="rv-tools" id="tools" hidden>
<div class="rv-chips" id="chips" role="group" aria-label="Послуга"></div>
<select id="sort" aria-label="Сортування"><option value="new">Спершу нові</option><option value="high">Спершу з високою оцінкою</option><option value="low">Спершу з низькою оцінкою</option></select>
</div>
<div class="rv-flt" id="flt" hidden></div>
<div class="rv-list" id="list" aria-live="polite"><div class="rv-skel"></div><div class="rv-skel"></div></div>
<noscript><div class="rv-empty"><b>Відгуки показуються за допомогою JavaScript</b>Увімкніть його в браузері, щоб їх побачити.</div></noscript>
<button class="btn btn-line rv-moreb" id="more" type="button" hidden>Показати ще</button>
</div>
</div>
</div>
</section>
</main>
<script>
(function(){
  var $=function(id){return document.getElementById(id)};
  var local=/^(localhost|127\\.0\\.0\\.1)$/.test(location.hostname);
  var qa=/[?&]api=([^&]+)/.exec(location.search);
  var API=local?(qa?decodeURIComponent(qa[1]):'http://localhost:8091'):'https://app.budprocess.com';
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function plural(n,a,b,c){n=Math.abs(n)%100;var m=n%10;if(n>10&&n<20)return c;if(m>1&&m<5)return b;if(m===1)return a;return c}
  function ga(ev,p){try{if(window.gtag)gtag('event',ev,p||{})}catch(_){}}
  function fmtD(s){var p=String(s||'').slice(0,10).split('-');return p.length===3?p[2]+'.'+p[1]+'.'+p[0]:''}
  function stars(r){return '<span class="rv-stars" role="img" aria-label="Оцінка '+r+' з 5">★★★★★<i style="width:'+(r/5*100)+'%">★★★★★</i></span>'}
  var SVC={codes:'codes',avk:'avk',review:'rev',tender:'rev'}, PAGE=10;
  var data={items:[],count:0,avg:0,dist:{},services:{}}, F={svc:'',rating:0,sort:'new',shown:PAGE};

  var SUMMARY_MIN=10;   // середню і смужки показуємо від 10 відгуків (рішення власника 2026-12-11: при кількох відгуках блок виглядає порожнім)
  function summary(){
    $('sm_box').hidden=data.count<SUMMARY_MIN;
    $('sm_avg').textContent=data.count?data.avg.toFixed(1).replace('.',','):'—';
    $('sm_st').querySelector('i').style.width=(data.avg/5*100)+'%';
    $('sm_n').textContent=data.count?data.count+' '+plural(data.count,'відгук','відгуки','відгуків'):'відгуків ще немає';
    $('sm_dist').innerHTML=[5,4,3,2,1].map(function(k){var n=data.dist[k]||0,p=data.count?n/data.count*100:0;
      return '<li><button type="button" data-r="'+k+'"'+(n?'':' disabled')+' aria-pressed="'+(F.rating===k)+'" class="'+(F.rating===k?'on':'')+'" aria-label="'+k+' '+plural(k,'зірка','зірки','зірок')+': '+n+'"><span>'+k+' ★</span><span class="rv-bar"><i style="width:'+p+'%"></i></span><span>'+n+'</span></button></li>'}).join('');
  }
  function chips(){
    var cnt={};data.items.forEach(function(x){if(x.service)cnt[x.service]=(cnt[x.service]||0)+1});
    var keys=Object.keys(cnt);
    $('tools').hidden=data.count<4;   // фільтри потрібні, коли є з чого вибирати
    var all=[['','Усі послуги']].concat(keys.map(function(k){return [k,data.services[k]||k]}));
    $('chips').innerHTML=keys.length>1?all.map(function(c){return '<button type="button" data-s="'+c[0]+'" aria-pressed="'+(F.svc===c[0])+'">'+esc(c[1])+(c[0]?' · '+cnt[c[0]]:'')+'</button>'}).join(''):'';
  }
  function filtered(){
    var it=data.items.filter(function(x){return (!F.svc||x.service===F.svc)&&(!F.rating||x.rating===F.rating)});
    if(F.sort!=='new')it=it.slice().sort(function(a,b){return (F.sort==='high'?b.rating-a.rating:a.rating-b.rating)||(b.date>a.date?1:-1)});
    return it;
  }
  function card(x){
    var ini=(x.name||'?').trim().charAt(0).toUpperCase(), long=(x.text||'').length>420||(x.text||'').split('\\n').length>6;
    return '<article class="rv-card"><div class="rv-who"><span class="rv-av" aria-hidden="true">'+esc(ini)+'</span><div><b>'+esc(x.name)+'</b>'
      
      +(x.role?'<small>'+esc(x.role)+'</small>':'')+'</div></div>'
      +'<div class="rv-meta">'+stars(x.rating)+'<time datetime="'+esc(x.date)+'">'+fmtD(x.date)+'</time>'+(x.service?'<span class="rv-svc '+(SVC[x.service]||'')+'">'+esc(x.service_name)+'</span>':'')+'</div>'
      +'<p class="rv-txt'+(long?' clamp':'')+'">'+esc(x.text)+'</p>'+(long?'<button class="rv-link rv-more" type="button" aria-expanded="false">Читати повністю</button>':'')
      +(x.reply?'<div class="rv-reply"><b>Відповідь BudProcess</b><small>'+fmtD(x.reply_ts)+'</small><p>'+esc(x.reply)+'</p></div>':'')+'</article>';
  }
  function list(){
    var it=filtered(), fl=[];
    if(F.rating)fl.push(F.rating+' '+plural(F.rating,'зірка','зірки','зірок'));
    if(F.svc)fl.push(data.services[F.svc]||F.svc);
    $('flt').hidden=!fl.length; $('flt').innerHTML=fl.length?'Показано '+it.length+' з '+data.count+': '+esc(fl.join(', '))+' · <button class="rv-link" type="button" data-reset="1">скинути фільтр</button>':'';
    if(!data.count){$('list').innerHTML='<div class="rv-empty"><b>Відгуків ще немає</b>Будьте першим, хто розповість про свій досвід.</div>';$('more').hidden=true;return}
    if(!it.length){$('list').innerHTML='<div class="rv-empty"><b>Таких відгуків немає</b><button class="rv-link" type="button" data-reset="1">Показати всі</button></div>';$('more').hidden=true;return}
    $('list').innerHTML=it.slice(0,F.shown).map(card).join('');
    var rest=it.length-F.shown; $('more').hidden=rest<=0; $('more').textContent='Показати ще · '+Math.min(rest,PAGE)+' з '+Math.max(rest,0);
  }
  document.addEventListener('click',function(e){
    var t=e.target;
    var d=t.closest('#sm_dist button'); if(d){var r=+d.dataset.r;F.rating=F.rating===r?0:r;F.shown=PAGE;summary();list();return}
    var c=t.closest('#chips button'); if(c){F.svc=c.dataset.s;F.shown=PAGE;chips();list();return}
    if(t.closest('[data-reset]')){F.svc='';F.rating=0;F.shown=PAGE;summary();chips();list();return}
    var mo=t.closest('.rv-more'); if(mo){var p=mo.previousElementSibling,cl=p.classList.toggle('clamp');mo.textContent=cl?'Читати повністю':'Згорнути';mo.setAttribute('aria-expanded',String(!cl))}
  });
  $('sort').addEventListener('change',function(){F.sort=this.value;F.shown=PAGE;list()});
  $('more').addEventListener('click',function(){F.shown+=PAGE;list()});
  /* ---------- форма ---------- */
  var CAP=['','Дуже погано','Погано','Нормально','Добре','Чудово'], DRAFT='bp_rv_draft', opened=0, lim={text_min:20,text_max:2000};
  function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch(_){return null}}
  (function(){var h='';for(var i=1;i<=5;i++)h+='<input type="radio" name="rating" id="r'+i+'" value="'+i+'"><label for="r'+i+'" data-v="'+i+'" title="'+CAP[i]+'"><span aria-hidden="true">★</span><span class="sr">'+i+' з 5, '+CAP[i]+'</span></label>';$('w_stars').innerHTML=h})();
  function paint(v){document.querySelectorAll('#w_stars label').forEach(function(l){l.classList.toggle('on',+l.dataset.v<=v)});$('w_cap').textContent=v?CAP[v]:'Оберіть від 1 до 5'}
  function rating(){var r=document.querySelector('#w_stars input:checked');return r?+r.value:0}
  function setRating(v){var r=$('r'+v);if(r)r.checked=true;paint(v)}
  function count(){var n=$('w_text').value.trim().length,min=lim.text_min;$('w_cnt').textContent=n+' / '+lim.text_max+(n&&n<min?' · ще '+(min-n)+' '+plural(min-n,'символ','символи','символів'):'');$('w_cnt').classList.toggle('low',!!n&&n<min)}
  function saveDraft(){ls(DRAFT,JSON.stringify({r:rating(),s:$('w_svc').value,t:$('w_text').value,n:$('w_name').value,o:$('w_role').value,e:$('w_email').value}))}
  function fillSvc(){var sv=data.services||{};$('w_svc').innerHTML='<option value="" disabled selected hidden>Оберіть</option>'+Object.keys(sv).filter(function(k){return k}).concat(['']).map(function(k){return '<option value="'+k+'">'+esc(sv[k]||'Інше')+'</option>'}).join('')}
  function openWrite(){
    ga('review_write_open',{});
    $('thanks').hidden=true; $('write').hidden=false; if(!opened)opened=Date.now();
    var d=null;try{d=JSON.parse(ls(DRAFT)||'null')}catch(_){}
    if(d&&!$('w_text').value){setRating(d.r||0);if(d.s!=null&&$('w_svc').querySelector('option[value="'+d.s+'"]'))$('w_svc').value=d.s;$('w_text').value=d.t||'';$('w_name').value=d.n||'';$('w_role').value=d.o||'';$('w_email').value=d.e||''}
    count(); $('write').scrollIntoView({behavior:'smooth',block:'start'});
    setTimeout(function(){(document.querySelector('#w_stars input:checked')||$('r5')).focus({preventScroll:true})},400);
  }
  function closeWrite(){$('write').hidden=true;try{history.replaceState(null,'',location.pathname+location.search)}catch(_){}}
  $('rv_write').addEventListener('click',function(e){e.preventDefault();openWrite()});
  $('w_x').addEventListener('click',closeWrite);
  $('w_stars').addEventListener('mouseover',function(e){var l=e.target.closest('label');if(l)paint(+l.dataset.v)});
  $('w_stars').addEventListener('mouseleave',function(){paint(rating())});
  $('w_stars').addEventListener('change',function(){paint(rating());$('e_rating').hidden=true;saveDraft()});
  $('w_text').addEventListener('input',function(){count();if(this.value.trim().length>=lim.text_min){$('e_text').hidden=true;this.removeAttribute('aria-invalid')}saveDraft()});
  $('w_name').addEventListener('input',function(){if(this.value.trim().length>=2){$('e_name').hidden=true;this.removeAttribute('aria-invalid')}saveDraft()});
  $('w_email').addEventListener('input',function(){$('e_email').hidden=true;this.removeAttribute('aria-invalid');saveDraft()});
  ['w_role','w_svc'].forEach(function(id){$(id).addEventListener('input',saveDraft);$(id).addEventListener('change',saveDraft)});
  var EMO='👍 👏 🙏 😊 😀 😍 🤩 🔥 💪 ✅ 👌 🤝 ⏱️ 🚀 💯 ❤️ 🙂 😐 🤔 😕 😞 👎 ⚠️ 💡'.split(' ');
  $('w_emo').innerHTML=EMO.map(function(e){return '<button type="button" data-e="'+e+'" aria-label="'+e+'">'+e+'</button>'}).join('');
  function emoOpen(on){$('w_emo').hidden=!on;$('w_emo_b').setAttribute('aria-expanded',String(on))}
  $('w_emo_b').addEventListener('click',function(e){e.stopPropagation();emoOpen($('w_emo').hidden)});
  $('w_emo').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;e.stopPropagation();
    var t=$('w_text'),s=t.selectionStart==null?t.value.length:t.selectionStart,en=t.selectionEnd==null?s:t.selectionEnd,e2=b.dataset.e;
    if(t.value.length-(en-s)+e2.length>t.maxLength)return;
    t.setRangeText(e2,s,en,'end');t.focus();t.dispatchEvent(new Event('input'))});
  document.addEventListener('click',function(e){if(!$('w_emo').hidden&&!e.target.closest('#w_emo'))emoOpen(false)});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!$('w_emo').hidden){emoOpen(false);$('w_emo_b').focus()}});
  function ferr(k,t,el){$('e_'+k).textContent=t;$('e_'+k).hidden=!t;if(el)el.setAttribute('aria-invalid','true')}
  $('wf').addEventListener('submit',function(e){e.preventDefault();
    var bad=null,r=rating(),txt=$('w_text').value.trim(),nm=$('w_name').value.trim(),em=$('w_email').value.trim();
    $('e_form').hidden=true;
    if(!r){ferr('rating','Оберіть оцінку: від 1 до 5 зірок.');bad=bad||$('r5')}
    if(txt.length<lim.text_min){ferr('text',txt?'Додайте ще кілька слів: від '+lim.text_min+' символів.':'Напишіть кілька слів про свій досвід.',$('w_text'));bad=bad||$('w_text')}
    if(nm.length<2){ferr('name','Вкажіть ім’я, яким підписати відгук.',$('w_name'));bad=bad||$('w_name')}
    if(em&&!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]{2,}$/.test(em)){ferr('email','Перевірте пошту або залиште поле порожнім.',$('w_email'));bad=bad||$('w_email')}
    if(bad){bad.focus();return}
    var fd=new FormData();fd.append('rating',r);fd.append('text',txt);fd.append('name',nm);fd.append('role',$('w_role').value.trim());
    fd.append('service',$('w_svc').value||'');fd.append('email',em);fd.append('website',$('w_site').value);fd.append('t',Date.now()-opened);
    var b=$('w_go');b.disabled=true;b.innerHTML='<span class="spin" aria-hidden="true"></span>Надсилаємо…';
    fetch(API+'/price-analysis/reviews',{method:'POST',body:fd}).then(function(x){return x.json().catch(function(){return {}}).then(function(j){if(!x.ok)throw new Error(typeof j.detail==='string'?j.detail:'Не вдалося надіслати. Спробуйте за хвилину.');return j})})
      .then(function(){ls(DRAFT,null);$('wf').reset();setRating(0);count();opened=0;b.disabled=false;b.textContent='Надіслати відгук';
        $('write').hidden=true;$('thanks').hidden=false;$('thanks').focus({preventScroll:true});$('thanks').scrollIntoView({behavior:'smooth',block:'start'});
        ga('review_submit',{rating:r,service:fd.get('service')||'other'})})
      .catch(function(err){b.disabled=false;b.textContent='Надіслати відгук';ferr('form',err.message||'Не вдалося надіслати. Перевірте з’єднання.')});
  });
  fetch(API+'/price-analysis/reviews').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){data=j;if(j.limits)lim=j.limits;fillSvc();summary();chips();list()})
    .catch(function(){$('sm_n').textContent='';$('list').innerHTML='<div class="rv-empty"><b>Не вдалося завантажити відгуки</b>Оновіть сторінку за хвилину.</div>'})
    .then(function(){if(location.hash==='#write')openWrite()});
})();
</script>'''

out = head.replace("</style>", CSS_PAGE + "</style>", 1) + MAIN + tail
io.open(LAND + r"\vidguky.html", "w", encoding="utf-8", newline="").write(out.replace("\n", NL))
print("vidguky.html", len(out), "символів")
