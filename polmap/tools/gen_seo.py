"""Поисковые страницы сайта: python3 tools/gen_seo.py [seo.json] [папка сайта] [адрес сайта]

Из data/seo.json (его готовит tools/seo_extract.js той же моделью, что и карта) пишет простые
HTML-страницы, которые поисковики читают без скриптов:
  country/<iso>.html, en/country/<iso>.html   — страна: с кем голосует в ООН, кто влияет, сила, договоры, санкции
  scenario/<id>-<n>.html, en/scenario/...      — горячая точка: «что будет, если…» по данным модели
  country/index.html, scenario/index.html (и en/…) — списки со ссылками
  sitemap.xml                                   — все адреса с языковыми парами
и дописывает в index.html заголовок, описание, превью для соцсетей, разметку schema.org и текстовый блок.
Только стандартная библиотека Python: запускается в GitHub Actions перед выкладкой.
"""
import html, json, os, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'data/seo.json'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
BASE = (sys.argv[3] if len(sys.argv) > 3 else 'https://ioxoi8.github.io/polmap').rstrip('/')
D = json.load(open(SRC, encoding='utf-8'))
E = html.escape

T = {
 'ru': dict(site='Политическая карта мира', tag='голоса в ООН, влияние стран и сценарии «что будет, если…»',
  open_map='Открыть на интерактивной карте', open_sc='Посмотреть сценарий на карте', home='Карта', countries='Страны', scenarios='Сценарии',
  ctitle='{n}: с кем голосует в ООН и кто влияет на страну', ch1='{n}: союзники и соперники в ООН, влияние и сила',
  cdesc='С кем {n} чаще всего голосует в Генассамблее ООН ({y}): {c}. Кто сильнее всего влияет на страну: {f}. Военные расходы, договоры, санкции.',
  un_h='Голосования в Генеральной Ассамблее ООН, {y}', un_p='В {y} году голоса страны чаще всего совпадали с голосами стран: {c}. Реже всего совпадали: {f}. Всего голосований: {v}.',
  close='Ближе всех', far='Дальше всех', share='совпадение голосов', key_h='Совпадение голосов с крупными державами по годам', year='Год',
  fb_h='Влияние: индекс FBIC, {y}', fb_on='Сильнее всего могут влиять на страну', fb_by='Сама сильнее всего может влиять на', fb_note='Индекс FBIC (0–100) показывает возможности влияния одной страны на другую через торговлю, помощь, оружие, союзы и дипломатию — это зависимость и связи, а не прямой контроль.',
  pw_h='Сила страны', gdp='ВВП 2025', mil='Военные расходы 2025', pop='Население', army='Армия (действующая)', nuk='Ядерное оружие', est='оценка',
  bn='млрд $', tn='трлн $', mln='млн', k='тыс.', warheads='боезарядов', none='нет',
  rel_h='Союзы, договоры и санкции', blocs='Блоки', defs='Договоры об обороне', sanc='Под санкциями', sanc_n='{n}', sanc_no='нет крупных',
  geo_h='Актуальная обстановка', dsp_h='Спорные территории', hot_h='Горячие точки и сценарии', same_h='Похожие по голосам страны',
  stitle='Что будет, если: {l} — {n}', sh1='{n}: {l}', sit='Обстановка', who='Кто управляет', feat='Особенности места', sc='Сценарий',
  side_a='На стороне «{a}»', side_b='На стороне «{b}»', side_n='Выжидают', coop_a='Одобряют', coop_b='Против', res='Итог модели', more='Подробности',
  other='Другие варианты', src='Источники', checked='обстановка проверена {d}',
  model='Это модель, а не прогноз: расчёт по данным ООН, FBIC, SIPRI и Всемирного банка. Подробный разбор с вариантами развития даёт нейросеть на карте.',
  list_c='Все страны: голоса в ООН и влияние', list_s='Сценарии «что будет, если…» по горячим точкам',
  idx_title='Политическая карта мира: кто с кем голосует в ООН, влияние стран и сценарии', idx_desc='Интерактивная карта: как страны голосуют в ООН с 1946 года, кто на кого влияет (индекс FBIC), кто встанет на чью сторону в санкциях, войне или союзе — сценарии «что будет, если…» с разбором ИИ.',
  about_h='О карте', about=['Карта показывает, как страны голосуют в Генеральной Ассамблее ООН с 1946 года и насколько их голоса совпадают: кто чей союзник, а кто постоянно голосует против.', 'Режим «Влияние» основан на индексе FBIC: возможности одной страны влиять на другую через торговлю, помощь, оружие, союзы и дипломатию.', 'В режиме «Что будет, если…» можно выбрать две страны и событие — санкции, торговое соглашение, союз, поставки оружия, войну или перемирие — и увидеть, кто встанет на чью сторону и у кого перевес. Есть готовые сценарии по горячим точкам и подробный разбор нейросетью.'],
  faq_h='Вопросы', faq=[('С кем Россия голосует в ООН?', 'В 2025 году голоса России чаще всего совпадали с КНДР, Боливией, Эсватини, Сирией и Белоруссией, реже всего — с США и Израилем. Полный список — на странице России и на карте.', 'country/rus.html'),
   ('Кто союзники Китая по голосованиям в ООН?', 'На странице Китая — страны, чьи голоса чаще всего совпадают с китайскими, и как менялась близость с США, Россией и Индией с 1990 года.', 'country/chn.html'),
   ('Что такое индекс влияния FBIC?', 'Индекс FBIC (Formal Bilateral Influence Capacity) измеряет возможности одной страны влиять на другую через торговлю, помощь, оружие, договоры и дипломатию. Это связи и зависимость, а не прямой контроль.', None),
   ('Что будет, если Китай нападёт на Тайвань?', 'Модель считает союзные обязательства, связи стран, военные расходы, экономику и ядерное сдерживание. Готовые варианты — в разделе сценариев.', 'scenario/'),
   ('Откуда данные?', 'Голосования — UN Digital Library, влияние — FBIC, военные расходы и поставки оружия — SIPRI, экономика — Всемирный банк и МВФ, линия фронта — DeepState.', None)]),
 'en': dict(site='Political world map', tag='UN votes, country influence and “what if…” scenarios',
  open_map='Open on the interactive map', open_sc='See the scenario on the map', home='Map', countries='Countries', scenarios='Scenarios',
  ctitle='{n}: who it votes with at the UN and who influences it', ch1='{n}: allies and rivals at the UN, influence and power',
  cdesc='Who {n} votes with most at the UN General Assembly ({y}): {c}. Who has the most influence over it: {f}. Defence spending, treaties, sanctions.',
  un_h='UN General Assembly votes, {y}', un_p='In {y} the country voted most often the same way as: {c}. Least often — with {f}. Roll-call votes: {v}.',
  close='Closest', far='Farthest', share='vote agreement', key_h='Vote agreement with major powers over time', year='Year',
  fb_h='Influence: FBIC index, {y}', fb_on='Most influence over the country', fb_by='It has the most influence over', fb_note='The FBIC index (0–100) measures one country’s capacity to influence another through trade, aid, arms, alliances and diplomacy — ties and dependence, not direct control.',
  pw_h='National power', gdp='GDP 2025', mil='Defence spending 2025', pop='Population', army='Armed forces (active)', nuk='Nuclear weapons', est='estimate',
  bn='$ bn', tn='$ tn', mln='m', k='k', warheads='warheads', none='none',
  rel_h='Alliances, treaties and sanctions', blocs='Blocs', defs='Defence treaties', sanc='Under sanctions', sanc_n='{n} countries', sanc_no='no major ones',
  geo_h='Current situation', dsp_h='Disputed territories', hot_h='Hot spots and scenarios', same_h='Countries with similar votes',
  stitle='What if: {l} — {n}', sh1='{n}: {l}', sit='Situation', who='Who controls it', feat='Features of the place', sc='Scenario',
  side_a='Backing “{a}”', side_b='Backing “{b}”', side_n='Waiting to see', coop_a='Approving', coop_b='Against', res='Model result', more='Details',
  other='Other variants', src='Sources', checked='situation checked {d}',
  model='This is a model, not a forecast: computed from UN, FBIC, SIPRI and World Bank data. For a detailed analysis with scenarios, use the AI on the map.',
  list_c='All countries: UN votes and influence', list_s='“What if…” scenarios for hot spots',
  idx_title='Political world map', idx_desc='', about_h='', about=[], faq_h='', faq=[]),
}
COOP = {'trade', 'aid', 'arms', 'ally', 'peace'}


def plural_c(lang, n):
    if lang == 'en':
        return f'{n} countr{"y" if n == 1 else "ies"}'
    m, h = n % 10, n % 100
    w = 'страна' if m == 1 and h != 11 else 'страны' if 2 <= m <= 4 and not 12 <= h <= 14 else 'стран'
    return f'{n} {w}'


def nm(lang, iso):
    return D[lang]['names'].get(iso, iso)


def num(lang, v, d=1):
    s = f'{v:,.{d}f}'
    return s.replace(',', ' ').replace('.', ',') if lang == 'ru' else s


def money(lang, v):
    if not v:
        return '—'
    t = T[lang]
    return f'{num(lang, v / 1000, 1)} {t["tn"]}' if v >= 1000 else f'{num(lang, v, 0 if v >= 10 else 1)} {t["bn"]}'


def pct(v):
    return '—' if v is None else f'{v}%'


def page(lang, path, title, desc, body, alt=None, crumbs=(), ld=None):
    """path — относительный путь страницы от корня сайта (country/rus.html)."""
    depth = path.count('/')
    up = '../' * depth
    url = f'{BASE}/{path}'
    other = 'en' if lang == 'ru' else 'ru'
    links = f'<link rel="canonical" href="{url}">'
    if alt:
        links += f'<link rel="alternate" hreflang="{lang}" href="{url}"><link rel="alternate" hreflang="{other}" href="{BASE}/{alt}">'
    nav = ' › '.join([f'<a href="{up}{"en/" if lang == "en" else ""}{h}">{E(t)}</a>' if h is not None else f'<a href="{up}{"#lang=en" if lang == "en" else ""}">{E(t)}</a>' for t, h in crumbs])
    sw = f'<a class="lang" href="{up}{alt}" hreflang="{other}">{"English" if lang == "ru" else "Русский"}</a>' if alt else ''
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc[:300])}">{links}
<meta property="og:type" content="article"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc[:300])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/img/og.png"><meta property="og:site_name" content="{E(T[lang]['site'])}"><meta name="twitter:card" content="summary_large_image">
<style>body{{margin:0;background:#0b0e13;color:#e6e9ee;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}main{{max-width:860px;margin:0 auto;padding:18px 18px 40px}}a{{color:#7cc0f0}}h1{{font-size:26px;line-height:1.25;margin:10px 0 8px}}h2{{font-size:19px;margin:26px 0 8px}}.crumb{{font-size:13px;color:#9aa3b2}}.lang{{float:right;font-size:13px}}.cta{{display:inline-block;margin:10px 8px 4px 0;padding:9px 14px;border-radius:10px;background:#f59e42;color:#111;text-decoration:none;font-weight:600}}.cta.s{{background:#1b212b;color:#e6e9ee;border:1px solid #2a3240}}table{{border-collapse:collapse;width:100%;margin:6px 0;font-size:15px}}td,th{{border-bottom:1px solid #222a35;padding:5px 6px;text-align:left}}th{{color:#9aa3b2;font-weight:500}}td.n,th.n{{text-align:right;white-space:nowrap}}.mute{{color:#9aa3b2;font-size:14px}}.cols{{display:grid;grid-template-columns:1fr 1fr;gap:0 24px}}@media(max-width:640px){{.cols{{grid-template-columns:1fr}}}}ul{{padding-left:20px}}li{{margin:3px 0}}.v{{background:#141a22;border:1px solid #222a35;border-radius:12px;padding:12px 14px}}</style>{ldj}
</head><body><main><div class="crumb">{nav}{sw}</div>
{body}
<p class="mute" style="margin-top:28px">{E(T[lang]['model'])}</p></main></body></html>'''


def clink(lang, iso, cur_depth):
    if iso in D[lang]['countries']:
        return f'<a href="{"../" * cur_depth}{"en/" if lang == "en" else ""}country/{iso.lower()}.html">{E(nm(lang, iso))}</a>'
    return E(nm(lang, iso))


def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full) or '.', exist_ok=True)
    open(full, 'w', encoding='utf-8').write(text)


def country_pages(lang):
    t = T[lang]
    pre = 'en/' if lang == 'en' else ''
    depth = 2 if lang == 'en' else 1
    hots = D[lang]['hots']
    urls = []
    for iso, c in sorted(D[lang]['countries'].items(), key=lambda x: x[1]['name']):
        n = c['name']
        path = f'{pre}country/{iso.lower()}.html'
        alt = f'{"" if lang == "en" else "en/"}country/{iso.lower()}.html'
        L = lambda x: clink(lang, x, depth)
        b = [f'<h1>{E(t["ch1"].format(n=n))}</h1>']
        mapq = ('lang=en&' if lang == 'en' else '') + f'd=fb&f=inf&fa={iso}'
        un = c.get('un')
        close3 = ', '.join(f'{nm(lang, i)} ({p}%)' for i, p in (un['close'][:3] if un else []))
        fb = c.get('fb')
        fb3 = ', '.join(nm(lang, i) for i, _ in (fb['on'][:3] if fb else []))
        if un:
            mapq = ('lang=en&' if lang == 'en' else '') + f'd=un&m=one&a={un["code"]}'
            b.append(f'<p>{E(t["un_p"].format(y=un["year"], c=", ".join(f"{nm(lang, i)} ({p}%)" for i, p in un["close"][:5]), f=", ".join(f"{nm(lang, i)} ({p}%)" for i, p in un["far"][:3]), v=un["votes"]))}</p>')
        b.append(f'<a class="cta" href="{"../" * depth}#{mapq}">{E(t["open_map"])}</a><a class="cta s" href="{"../" * depth}#{"lang=en&" if lang == "en" else ""}d=ai&fa={iso}">{E("Что будет, если…" if lang == "ru" else "What if…")}</a>')
        if un:
            rows = lambda arr: ''.join(f'<tr><td>{L(i)}</td><td class="n">{p}%</td></tr>' for i, p in arr)
            b.append(f'<h2>{E(t["un_h"].format(y=un["year"]))}</h2><div class="cols"><div><table><tr><th>{E(t["close"])}</th><th class="n">{E(t["share"])}</th></tr>{rows(un["close"])}</table></div><div><table><tr><th>{E(t["far"])}</th><th class="n">{E(t["share"])}</th></tr>{rows(un["far"])}</table></div></div>')
            yrs = [1990, 2000, 2010, 2020, 2025]
            kr = ''.join(f'<tr><td>{L(k)}</td>' + ''.join(f'<td class="n">{pct(v)}</td>' for v in vals) + '</tr>' for k, vals in un['key'].items() if any(v is not None for v in vals))
            if kr:
                b.append(f'<h2>{E(t["key_h"])}</h2><table><tr><th></th>' + ''.join(f'<th class="n">{y}</th>' for y in yrs) + f'</tr>{kr}</table>')
        if fb:
            rr = lambda arr: ''.join(f'<li>{L(i)} — {num(lang, v)}</li>' for i, v in arr)
            b.append(f'<h2>{E(t["fb_h"].format(y=fb["year"]))}</h2><div class="cols"><div><b>{E(t["fb_on"])}</b><ul>{rr(fb["on"])}</ul></div><div><b>{E(t["fb_by"])}</b><ul>{rr(fb["by"])}</ul></div></div><p class="mute">{E(t["fb_note"])}</p>')
        pw = c['pw']
        rows = []
        if pw.get('gdp'): rows.append((t['gdp'], money(lang, pw['gdp'])))
        if pw.get('mil'): rows.append((t['mil'], money(lang, pw['mil']) + (f' ({t["est"]})' if pw.get('est') else '')))
        if pw.get('pop'): rows.append((t['pop'], f'{num(lang, pw["pop"], 1)} {t["mln"]}'))
        if pw.get('army'): rows.append((t['army'], f'{num(lang, pw["army"], 0)} {t["k"]}'))
        rows.append((t['nuk'], f'≈{num(lang, pw["nuk"], 0)} {t["warheads"]}' if pw.get('nuk') else t['none']))
        b.append(f'<h2>{E(t["pw_h"])}</h2><table>' + ''.join(f'<tr><td>{E(a)}</td><td class="n">{E(v)}</td></tr>' for a, v in rows) + '</table>')
        rel = []
        if c.get('blocs'): rel.append(f'<li>{E(t["blocs"])}: {E(", ".join(c["blocs"]))}</li>')
        if c.get('def'): rel.append(f'<li>{E(t["defs"])}: ' + ', '.join(f'{L(q)} ({E(x)})' for q, x in c['def']) + '</li>')
        rel.append(f'<li>{E(t["sanc"])}: {E(plural_c(lang, c["sanc"]) if c.get("sanc") else t["sanc_no"])}' + (''.join(f'<br><span class="mute">{y}: {E(x)}</span>' for y, x in c.get('sancOn', [])[:4])) + '</li>')
        b.append(f'<h2>{E(t["rel_h"])}</h2><ul>{"".join(rel)}</ul>')
        if c.get('geo'):
            g = c['geo']
            b.append(f'<h2>{E(t["geo_h"])}</h2><p><b>{E(g["t"])}</b> ({E(g["d"])}). {E(g["x"])}</p>')
        if c.get('dsp'):
            b.append(f'<h2>{E(t["dsp_h"])}</h2><ul>' + ''.join(f'<li>{E(x)}</li>' for x in c['dsp']) + '</ul>')
        hs = [h for h in hots if iso in (h['A'], h['B'])]
        if hs:
            b.append(f'<h2>{E(t["hot_h"])}</h2><ul>' + ''.join(f'<li><a href="{"../" * depth}{pre}scenario/{h["id"]}-{h["vi"] + 1}.html">{E(h["n"])}: {E(h["label"])}</a></li>' for h in hs) + '</ul>')
        if un:
            b.append(f'<h2>{E(t["same_h"])}</h2><p>' + ', '.join(L(i) for i, _ in un['close'][:10]) + '</p>')
        desc = t['cdesc'].format(n=n, y=un['year'] if un else '', c=close3 or '—', f=fb3 or '—') if (un or fb) else f'{n}: {t["tag"]}'
        ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': t['ctitle'].format(n=n), 'inLanguage': lang, 'dateModified': '2026-12-09', 'about': {'@type': 'Country', 'name': n}, 'isPartOf': {'@type': 'WebSite', 'name': t['site'], 'url': BASE + '/'}}
        write(path, page(lang, path, t['ctitle'].format(n=n), desc, '\n'.join(b), alt, [(t['home'], None), (t['countries'], 'country/'), (n, f'country/{iso.lower()}.html')], ld))
        urls.append((path, alt))
    # список стран
    path = f'{pre}country/index.html'
    items = ''.join(f'<li>{clink(lang, iso, depth)}</li>' for iso, c in sorted(D[lang]['countries'].items(), key=lambda x: x[1]['name']))
    write(path, page(lang, path, f'{t["list_c"]} — {t["site"]}', t['list_c'], f'<h1>{E(t["list_c"])}</h1><ul class="cols">{items}</ul>', f'{"" if lang == "en" else "en/"}country/index.html', [(t['home'], None), (t['countries'], 'country/')]))
    urls.append((path, f'{"" if lang == "en" else "en/"}country/index.html'))
    return urls


def scenario_pages(lang):
    t = T[lang]
    pre = 'en/' if lang == 'en' else ''
    depth = 2 if lang == 'en' else 1
    urls = []
    hots = D[lang]['hots']
    for h in hots:
        path = f'{pre}scenario/{h["id"]}-{h["vi"] + 1}.html'
        alt = f'{"" if lang == "en" else "en/"}scenario/{h["id"]}-{h["vi"] + 1}.html'
        L = lambda x: clink(lang, x, depth)
        coop = h['act'] in COOP
        b = [f'<h1>{E(t["sh1"].format(n=h["n"], l=h["label"]))}</h1>', f'<p><b>{E(t["sc"])}:</b> {E(h["txt"])}</p>',
             f'<a class="cta" href="{"../" * depth}#{"lang=en&" if lang == "en" else ""}d=ai&hot={h["id"]}&hv={h["vi"]}&act={h["act"]}">{E(t["open_sc"])}</a>',
             f'<h2>{E(t["res"])}</h2><div class="v">{E(h["verdict"])}</div>']
        own = {h['A'], h['B']}
        lst = lambda arr: ', '.join(L(x) for x in arr if x not in own) or '—'
        b.append('<ul>' + f'<li><b>{E(t["coop_a"] if coop else t["side_a"].format(a=h["LA"]))}:</b> {lst(h["sideA"])}</li>' + f'<li><b>{E(t["coop_b"] if coop else t["side_b"].format(b=h["LB"]))}:</b> {lst(h["sideB"])}</li>' + (f'<li><b>{E(t["side_n"])}:</b> {lst(h["sideN"])}</li>' if h['sideN'] else '') + '</ul>')
        if h['lines']:
            b.append(f'<h2>{E(t["more"])}</h2><ul>' + ''.join(f'<li>{E(x)}</li>' for x in h['lines'] if not x.startswith(('За «', 'Backing “'))) + '</ul>')
        b.append(f'<h2>{E(t["sit"])}</h2><p>{E(h["x"])}</p><p><b>{E(t["who"])}:</b> {E(h["w"])}. <b>{E(t["feat"])}:</b> {E(h["f"])}</p><p class="mute">{E(t["checked"].format(d=D[lang]["hotDate"]))}</p>')
        oth = [x for x in hots if x['id'] == h['id'] and x['vi'] != h['vi']]
        if oth:
            b.append(f'<h2>{E(t["other"])}</h2><ul>' + ''.join(f'<li><a href="{x["id"]}-{x["vi"] + 1}.html">{E(x["label"])}</a></li>' for x in oth) + '</ul>')
        b.append(f'<p>{L(h["A"])} · {L(h["B"])}</p>')
        if h.get('src'):
            b.append(f'<p class="mute">{E(t["src"])}: ' + ', '.join(f'<a href="{E(u)}" rel="nofollow noopener">{i + 1}</a>' for i, u in enumerate(h['src'])) + '</p>')
        title = t['stitle'].format(l=h['label'], n=h['n'])
        ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': title, 'inLanguage': lang, 'dateModified': '2026-12-09', 'isPartOf': {'@type': 'WebSite', 'name': t['site'], 'url': BASE + '/'}}
        write(path, page(lang, path, title, h['verdict'] or h['txt'], '\n'.join(b), alt, [(t['home'], None), (t['scenarios'], 'scenario/'), (h['n'], f'scenario/{h["id"]}-{h["vi"] + 1}.html')], ld))
        urls.append((path, alt))
    path = f'{pre}scenario/index.html'
    groups = {}
    for h in hots:
        groups.setdefault((h['r'], h['n'], h['id']), []).append(h)
    items = ''.join(f'<h2>{E(n)} <span class="mute">· {E(r)}</span></h2><ul>' + ''.join(f'<li><a href="{x["id"]}-{x["vi"] + 1}.html">{E(x["label"])}</a></li>' for x in v) + '</ul>' for (r, n, _), v in groups.items())
    write(path, page(lang, path, f'{t["list_s"]} — {t["site"]}', t['list_s'], f'<h1>{E(t["list_s"])}</h1>{items}', f'{"" if lang == "en" else "en/"}scenario/index.html', [(t['home'], None), (t['scenarios'], 'scenario/')]))
    urls.append((path, f'{"" if lang == "en" else "en/"}scenario/index.html'))
    return urls


def patch_index():
    """Заголовок, описание, превью, schema.org и текстовый блок в главную страницу (сама карта не меняется)."""
    f = os.path.join(OUT, 'index.html')
    if not os.path.exists(f):
        return
    s = open(f, encoding='utf-8').read()
    if 'id="seo"' in s:
        return
    t = dict(T['ru'])
    cr = D['ru']['countries'].get('RUS', {}).get('un')
    if cr:
        q0 = (t['faq'][0][0], f'В {cr["year"]} году голоса России чаще всего совпадали с голосами стран: ' + ', '.join(nm('ru', i) for i, _ in cr['close'][:5]) + '; реже всего совпадали: ' + ', '.join(nm('ru', i) for i, _ in cr['far'][:2]) + '. Полный список — на странице России и на карте.', t['faq'][0][2])
        t['faq'] = [q0] + list(t['faq'][1:])
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a, _ in t['faq']]}
    app = {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': t['site'], 'url': BASE + '/', 'applicationCategory': 'EducationalApplication', 'operatingSystem': 'Any', 'inLanguage': ['ru', 'en'], 'description': t['idx_desc'], 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}
    head = (f'<meta name="description" content="{E(t["idx_desc"])}"><link rel="canonical" href="{BASE}/">'
            f'<meta property="og:type" content="website"><meta property="og:title" content="{E(t["idx_title"])}"><meta property="og:description" content="{E(t["idx_desc"])}">'
            f'<meta property="og:url" content="{BASE}/"><meta property="og:image" content="{BASE}/img/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="og:site_name" content="{E(t["site"])}"><meta property="og:locale" content="ru_RU"><meta name="twitter:card" content="summary_large_image">'
            f'<link rel="icon" href="img/icon.svg" type="image/svg+xml">'
            f'<script type="application/ld+json">{json.dumps(app, ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(faq, ensure_ascii=False)}</script>')
    import re
    s = re.sub(r'<title>[^<]*</title>', f'<title>{E(t["idx_title"])}</title>', s, count=1)
    s = s.replace('</head>', head + '</head>', 1)
    hot1 = []
    seen = set()
    for h in D['ru']['hots']:
        if h['id'] not in seen:
            seen.add(h['id'])
            hot1.append(h)
    big = ['RUS', 'USA', 'CHN', 'UKR', 'IND', 'DEU', 'FRA', 'GBR', 'TUR', 'IRN', 'ISR', 'JPN', 'BRA', 'SAU', 'KAZ', 'BLR', 'PRK', 'TWN', 'POL', 'ARM', 'AZE', 'GEO']
    block = (f'<section id="seo" style="max-width:1100px;margin:24px auto 30px;padding:0 18px;color:#9aa3b2;font-size:14px;line-height:1.55">'
             f'<h2 style="font-size:17px;color:#e6e9ee">{E(t["about_h"])}</h2>' + ''.join(f'<p>{E(p)}</p>' for p in t['about']) +
             f'<h2 style="font-size:17px;color:#e6e9ee">{E(t["countries"])}</h2><p>' + ' · '.join(f'<a href="country/{i.lower()}.html">{E(nm("ru", i))}: с кем голосует в ООН</a>' for i in big if i in D['ru']['countries']) + f' · <a href="country/">все страны</a></p>'
             f'<h2 style="font-size:17px;color:#e6e9ee">{E(t["scenarios"])}</h2><p>' + ' · '.join(f'<a href="scenario/{h["id"]}-{h["vi"] + 1}.html">{E(h["n"])}</a>' for h in hot1) + ' · <a href="scenario/">все сценарии</a></p>'
             f'<h2 style="font-size:17px;color:#e6e9ee">{E(t["faq_h"])}</h2>' + ''.join(f'<p><b style="color:#e6e9ee">{E(q)}</b><br>{E(a)}' + (f' <a href="{u}">Подробнее</a>' if u else '') + '</p>' for q, a, u in t['faq']) +
             '<p><a href="en/country/">English: countries</a> · <a href="en/scenario/">English: scenarios</a></p></section>')
    s = s.replace('</body>', block + '</body>', 1)
    open(f, 'w', encoding='utf-8').write(s)


def main():
    urls = [('', None)]
    for lang in ('ru', 'en'):
        urls += country_pages(lang) + scenario_pages(lang)
    patch_index()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path, alt in urls:
        loc = f'{BASE}/{path}'.replace('/index.html', '/')
        x = f'<url><loc>{loc}</loc><lastmod>{D["ru"]["date"][6:]}-{D["ru"]["date"][3:5]}-{D["ru"]["date"][:2]}</lastmod>'
        if alt:
            lang = 'en' if path.startswith('en/') else 'ru'
            other = 'ru' if lang == 'en' else 'en'
            aloc = f'{BASE}/{alt}'.replace('/index.html', '/')
            x += f'<xhtml:link rel="alternate" hreflang="{lang}" href="{loc}"/><xhtml:link rel="alternate" hreflang="{other}" href="{aloc}"/>'
        sm.append(x + '</url>')
    sm.append('</urlset>')
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm))
    print('страниц:', len(urls), '→', OUT)


main()
