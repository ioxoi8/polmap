"""Спорные территории -> build/disputes.json (пути SVG в той же проекции, что и карта).

Источники (папка data_disputes/):
- ne_50m_admin_0_breakaway_disputed_areas.geojson — Natural Earth 1:50m «Breakaway, disputed areas» (общественное достояние);
- deepstatemap_data_YYYYMMDD.geojson — территория Украины под контролем России по карте DeepState
  (deepstatemap.live), выгрузка github.com/cyterat/deepstate-map-data (обновляется ежедневно);
- ukr_oblasts_ne10m.geojson — Донецкая, Луганская, Запорожская, Херсонская области, Крым и Севастополь
  из Natural Earth 1:10m admin-1 (общественное достояние).
Запуск: python3 -I tools/prep_disputes.py [путь к deepstate geojson] [--out build/disputes.json]

Каждая территория: id, ru/en — название; adm — кто фактически управляет (ISO или 'SELF' — самопровозглашённая власть);
cl — кто ещё претендует; un — чья по международному признанию (резолюции ООН), None — единого решения нет;
rec — кто признаёт независимость (для 'SELF'); nc — управляющий формально не претендует; since — с какого года; nru/nen — пояснение; p — путь SVG.
"""
import json, math, sys, glob
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
M = math.sqrt(3) / 2


def proj(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    t = math.asin(M * math.sin(p)); t2 = t * t; t6 = t2 * t2 * t2
    return (2 * math.sqrt(3) * l * math.cos(t) / (3 * (9 * A4 * t6 * t2 + 7 * A3 * t6 + 3 * A2 * t2 + A1)),
            t * (A1 + A2 * t2 + t6 * (A3 + A4 * t2)))


X0, Y0 = proj(180, 0)[0], proj(0, 90)[1]
S = 1000.0 / (2 * X0)


def P(lon, lat):
    x, y = proj(lon, lat)
    return (x + X0) * S, (Y0 - y) * S


def dp(pts, eps):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); ax, ay = pts[a]; bx, by = pts[b]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9
        best, bi = -1, -1
        for i in range(a + 1, b):
            d = abs(dy * (pts[i][0] - ax) - dx * (pts[i][1] - ay)) / L
            if d > best:
                best, bi = d, i
        if best > eps:
            keep[bi] = True; st.append((a, bi)); st.append((bi, b))
    return [p for p, k in zip(pts, keep) if k]


def area(r):
    return abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2


def path(geom, eps=0.05):
    polys = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom] if geom.geom_type == 'Polygon' else \
        [g for g in getattr(geom, 'geoms', []) if g.geom_type == 'Polygon']
    out = []
    for pg in polys:
        for k, ring in enumerate([pg.exterior, *pg.interiors]):
            pr = [P(x, y) for x, y in ring.coords]
            m = len(pr) // 2
            s = dp(pr[:m + 1], eps)[:-1] + dp(pr[m:], eps)
            if len(s) < 4 or area(s) < 0.004:
                continue
            out.append('M' + 'L'.join('%.2f,%.2f' % p for p in s[:-1]) + 'Z')
    return ''.join(out)


NE = json.load(open('data_disputes/ne_50m_admin_0_breakaway_disputed_areas.geojson'))
F = {f['properties']['BRK_NAME']: shape(f['geometry']).buffer(0) for f in NE['features']}
OBL = {f['properties']['iso_3166_2']: shape(f['geometry']).buffer(0) for f in json.load(open('data_disputes/ukr_oblasts_ne10m.geojson'))['features']}
ARGS = [x for x in sys.argv[1:] if not x.startswith('--')]
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'build/disputes.json'
ARGS = [x for x in ARGS if x != OUT]
ds_file = ARGS[0] if ARGS else sorted(glob.glob('data_disputes/deepstatemap_data_*.geojson'))[-1]
DS_DATE = ds_file.rsplit('_', 1)[-1].split('.')[0]
OCC = unary_union([shape(f['geometry']) for f in json.load(open(ds_file))['features']]).buffer(0)
CRIMEA = unary_union([OBL['UA-43'], OBL['UA-40'], F['Crimea']]).buffer(0)
FOUR = unary_union([OBL[k] for k in ('UA-09', 'UA-14', 'UA-23', 'UA-65')]).buffer(0)
_base = 'data_disputes/base_twn_kos.geojson'
try:
    _bf = json.load(open(_base))['features']
except FileNotFoundError:
    _bf = json.load(open('ne50.geojson'))['features']
BASE = {f['properties']['ADM0_A3']: shape(f['geometry']).buffer(0) for f in _bf if f['properties']['ADM0_A3'] in ('TWN', 'KOS')}
UA = 'с {} — по карте DeepState на {}'.format


def clean(g):
    g = g.buffer(0.0005).buffer(-0.0005)
    if g.geom_type == 'GeometryCollection':
        g = unary_union([x for x in g.geoms if x.geom_type in ('Polygon', 'MultiPolygon')])
    return g


D = []


def add(id_, ru, en, geom, adm, cl, un, since, nru, nen, rec=(), eps=0.05, nc=False):
    p = path(clean(geom), eps)
    if p:
        D.append({'id': id_, 'ru': ru, 'en': en, 'adm': adm, 'cl': list(cl), 'un': un, 'rec': list(rec), 'since': since, 'nru': nru, 'nen': nen, 'p': p, **({'nc': 1} if nc else {})})


d8 = f'{DS_DATE[6:8]}.{DS_DATE[4:6]}.{DS_DATE[:4]}'
# --- Украина
add('crimea', 'Крым и Севастополь', 'Crimea and Sevastopol', CRIMEA, 'RUS', ['UKR'], 'UKR', '2014',
    'Россия присоединила Крым в 2014 году и считает его своим. Генассамблея ООН (резолюция 68/262) признала референдум недействительным; Украина и большинство стран считают Крым украинским.',
    'Russia annexed Crimea in 2014 and regards it as its own. The UN General Assembly (resolution 68/262) declared the referendum invalid; Ukraine and most states regard Crimea as Ukrainian.')
add('ua_occ', 'Части Донецкой, Луганской, Запорожской и Херсонской областей под контролем России',
    'Parts of Donetsk, Luhansk, Zaporizhzhia and Kherson regions under Russian control',
    OCC.intersection(FOUR).difference(CRIMEA), 'RUS', ['UKR'], 'UKR', '2014/2022',
    f'Под контролем России (часть Донбасса — с 2014 года, остальное — с 2022-го); граница — по карте DeepState на {d8}. Россия в 2022 году объявила эти области своими; Генассамблея ООН (резолюция ES-11/4, 143 голоса «за») признала это недействительным.',
    f'Under Russian control (part of Donbas since 2014, the rest since 2022); the line follows the DeepState map as of {d8}. In 2022 Russia declared these regions its own; the UN General Assembly (resolution ES-11/4, 143 votes in favour) declared this invalid.',
    eps=0.04)
add('ua_claim', 'Части этих областей под контролем Украины, на которые претендует Россия',
    'Parts of these regions held by Ukraine and claimed by Russia', FOUR.difference(OCC), 'UKR', ['RUS'], 'UKR', '2022',
    f'Контролирует Украина (по карте DeepState на {d8}). Россия по своей конституции с 2022 года считает эти области целиком своими и требует передать оставшиеся части.',
    f'Held by Ukraine (DeepState map as of {d8}). Under its constitution Russia has since 2022 regarded these regions as wholly its own and demands the remaining parts.', eps=0.04)
add('ua_other', 'Районы Харьковской, Сумской и Днепропетровской областей под контролем России',
    'Areas of Kharkiv, Sumy and Dnipropetrovsk regions under Russian control', OCC.difference(FOUR).difference(CRIMEA),
    'RUS', ['UKR'], 'UKR', '2024–2026',
    f'Заняты российскими войсками в ходе войны (по карте DeepState на {d8}); Россия официально своими их не объявляла.',
    f'Taken by Russian forces during the war (DeepState map as of {d8}); Russia has not formally claimed them.', eps=0.04, nc=True)
# --- Natural Earth
NEU = [
    ('Golan Heights', 'golan', 'Голанские высоты', 'Golan Heights', 'ISR', ['SYR'], 'SYR', '1967', 'Заняты Израилем в 1967 году, аннексированы в 1981-м; Совбез ООН (резолюция 497) признал аннексию недействительной; признают только США.', 'Taken by Israel in 1967 and annexed in 1981; the UN Security Council (resolution 497) declared the annexation void; only the US recognises it.', ()),
    ('N. Cyprus', 'ncyp', 'Северный Кипр', 'Northern Cyprus', 'SELF', ['CYP'], 'CYP', '1974/1983', 'Самопровозглашённая республика под защитой турецких войск; признаёт только Турция; Совбез ООН (резолюция 541) считает её недействительной.', 'A self-proclaimed republic protected by Turkish troops; recognised only by Turkey; the UN Security Council (resolution 541) deems it invalid.', ('TUR',)),
    ('Abkhazia', 'abk', 'Абхазия', 'Abkhazia', 'SELF', ['GEO'], 'GEO', '1993/2008', 'Самопровозглашённая республика с российскими войсками; независимость признают Россия, Никарагуа, Венесуэла, Науру; ООН и большинство стран считают её частью Грузии.', 'A self-proclaimed republic with Russian troops; independence recognised by Russia, Nicaragua, Venezuela and Nauru; the UN and most states regard it as part of Georgia.', ('RUS', 'NIC', 'VEN', 'NRU')),
    ('South Ossetia', 'sos', 'Южная Осетия', 'South Ossetia', 'SELF', ['GEO'], 'GEO', '1992/2008', 'Самопровозглашённая республика с российскими войсками; независимость признают Россия, Никарагуа, Венесуэла, Науру; ООН и большинство стран считают её частью Грузии.', 'A self-proclaimed republic with Russian troops; independence recognised by Russia, Nicaragua, Venezuela and Nauru; the UN and most states regard it as part of Georgia.', ('RUS', 'NIC', 'VEN', 'NRU')),
    ('Transnistria', 'tmr', 'Приднестровье', 'Transnistria', 'SELF', ['MDA'], 'MDA', '1992', 'Самопровозглашённая республика с российским контингентом; её не признаёт ни одно государство ООН, включая Россию.', 'A self-proclaimed republic with a Russian contingent; not recognised by any UN member, Russia included.', ()),
    ('Somaliland', 'sol', 'Сомалиленд', 'Somaliland', 'SELF', ['SOM'], 'SOM', '1991', 'Самопровозглашённое государство на севере Сомали; Сомали и ООН считают его частью Сомали.', 'A self-declared state in northern Somalia; Somalia and the UN regard it as part of Somalia.', ()),
    ('Kuril Is.', 'kur', 'Южные Курилы', 'Southern Kurils', 'RUS', ['JPN'], None, '1945', 'Под управлением России (СССР) с 1945 года; Япония считает их своими «Северными территориями»; мирного договора нет.', 'Administered by Russia (the USSR) since 1945; Japan claims them as its “Northern Territories”; there is no peace treaty.', ()),
    ('W. Sahara', 'wsah', 'Западная Сахара (под управлением Марокко)', 'Western Sahara (administered by Morocco)', 'MAR', ['ESH'], 'ESH', '1975', 'ООН считает Западную Сахару несамоуправляющейся территорией; около 80 % управляет Марокко (суверенитет признают США, Франция, Израиль и др.), остальное — Полисарио (САДР).', 'The UN lists Western Sahara as a non-self-governing territory; Morocco administers about 80 % (sovereignty recognised by the US, France, Israel and others), the rest is held by the Polisario (SADR).', ()),
    ('Jammu and Kashmir', 'jk', 'Джамму и Кашмир (под управлением Индии)', 'Jammu and Kashmir (administered by India)', 'IND', ['PAK'], None, '1947', 'Индия управляет, Пакистан претендует; спор с 1947 года, резолюции ООН о плебисците не выполнены.', 'Administered by India, claimed by Pakistan; disputed since 1947, UN resolutions on a plebiscite were never implemented.', ()),
    ('Gilgit-Baltistan', 'gb', 'Гилгит-Балтистан (под управлением Пакистана)', 'Gilgit-Baltistan (administered by Pakistan)', 'PAK', ['IND'], None, '1947', 'Пакистан управляет, Индия считает частью Кашмира.', 'Administered by Pakistan, claimed by India as part of Kashmir.', ()),
    ('Siachen Glacier', 'siach', 'Ледник Сиачен', 'Siachen Glacier', 'IND', ['PAK'], None, '1984', 'С 1984 года под контролем Индии, Пакистан претендует.', 'Held by India since 1984, claimed by Pakistan.', ()),
    ('Aksai Chin', 'aksai', 'Аксайчин', 'Aksai Chin', 'CHN', ['IND'], None, '1962', 'Под управлением Китая, Индия претендует.', 'Administered by China, claimed by India.', ()),
    ('Shaksam Valley', 'shaks', 'Долина Шаксгам', 'Shaksgam Valley', 'CHN', ['IND'], None, '1963', 'Передана Китаю Пакистаном в 1963 году, Индия претендует.', 'Ceded to China by Pakistan in 1963, claimed by India.', ()),
    ('Arunachal Pradesh', 'arun', 'Аруначал-Прадеш', 'Arunachal Pradesh', 'IND', ['CHN'], None, '1950-е', 'Штат Индии; Китай считает его «Южным Тибетом».', 'An Indian state; China claims it as “South Tibet”.', ()),
    ('Abyei', 'abyei', 'Абьей', 'Abyei', 'SDN', ['SSD'], None, '2011', 'Спорный район между Суданом и Южным Суданом под присмотром миротворцев ООН.', 'A disputed area between Sudan and South Sudan under UN peacekeepers.', ()),
    ('Ilemi Triangle', 'ilemi', 'Треугольник Илеми', 'Ilemi Triangle', 'KEN', ['SSD'], None, '1914', 'Под управлением Кении, Южный Судан претендует.', 'Administered by Kenya, claimed by South Sudan.', ()),
    ('Junagadh and Manavadar', 'jun', 'Джунагадх и Манавадар', 'Junagadh and Manavadar', 'IND', ['PAK'], None, '1947', 'Часть Индии; Пакистан с 2020 года отмечает их на своей официальной карте.', 'Part of India; since 2020 Pakistan has shown them on its official map.', ()),
    ('North Borneo', 'sabah', 'Сабах', 'Sabah', 'MYS', ['PHL'], None, '1963', 'Штат Малайзии; Филиппины сохраняют претензию.', 'A Malaysian state; the Philippines maintains a claim.', ()),
]
for brk, id_, ru, en, adm, cl, un, since, nru, nen, rec in NEU:
    add(id_, ru, en, F[brk], adm, cl, un, since, nru, nen, rec, eps=0.06)
for k in ('Tirpani Valleys', 'Bara Hotii Valleys', 'Demchok', 'Samdu Valleys'):
    add('inch_' + k.split()[0].lower(), 'Спорный участок Индии и Китая', 'India–China disputed strip', F[k], 'IND', ['CHN'], None, '1962',
        'Под управлением Индии, Китай претендует.', 'Administered by India, claimed by China.', eps=0.06)
add('twn', 'Тайвань', 'Taiwan', BASE['TWN'], 'TWN', ['CHN'], None, '1949',
    'Управляется собственным правительством (Китайская Республика); КНР считает Тайвань своей провинцией; дипломатически признают 12 государств, место в ООН с 1971 года у КНР.',
    'Governed by its own government (Republic of China); the PRC claims Taiwan as a province; 12 states recognise it diplomatically, the UN seat has been held by the PRC since 1971.', eps=0.06)
add('xkx', 'Косово', 'Kosovo', BASE['KOS'], 'XKX', ['SRB'], None, '2008',
    'Провозгласило независимость в 2008 году; признают около половины государств ООН (США, большинство стран ЕС), не признают Сербия, Россия, Китай, Испания и др.; не член ООН.',
    'Declared independence in 2008; recognised by about half of UN members (the US, most EU states), not by Serbia, Russia, China, Spain and others; not a UN member.', eps=0.06)

json.dump({'date': d8, 'src': {'ne': 'Natural Earth 1:50m breakaway & disputed areas; 1:10m admin-1', 'ds': f'DeepState (deepstatemap.live) via github.com/cyterat/deepstate-map-data, {d8}'}, 'a': D},
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('территорий', len(D), 'байт', len(json.dumps(D, ensure_ascii=False)), [x['id'] for x in D])
