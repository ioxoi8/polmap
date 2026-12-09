"""Скачать свежую территорию под контролем России по карте DeepState (выгрузка github.com/cyterat/deepstate-map-data,
обновляется ежедневно около 03:00 UTC) в data_disputes/. Старые файлы удаляются. Если свежего файла нет — ничего не меняет.
Запуск: python3 tools/fetch_front.py"""
import datetime, glob, json, os, urllib.request
URL = 'https://raw.githubusercontent.com/cyterat/deepstate-map-data/main/data/deepstatemap_data_{}.geojson'
have = sorted(glob.glob('data_disputes/deepstatemap_data_*.geojson'))
last = have[-1].rsplit('_', 1)[-1].split('.')[0] if have else '00000000'
today = datetime.datetime.now(datetime.timezone.utc).date()
for back in range(0, 10):
    d = (today - datetime.timedelta(days=back)).strftime('%Y%m%d')
    if d <= last:
        print('свежее уже есть:', last); break
    try:
        raw = urllib.request.urlopen(URL.format(d), timeout=60).read()
        j = json.loads(raw)
        assert j.get('features'), 'пустой файл'
    except Exception as e:
        print(d, 'нет:', e); continue
    open(f'data_disputes/deepstatemap_data_{d}.geojson', 'wb').write(raw)
    for old in have:
        os.remove(old)
    print('скачано', d); break
