# Политическая карта мира: голоса в ООН и влияние стран

Сайт: https://ioxoi8.github.io/polmap/

Карта показывает, кто с кем голосует в Генассамблее ООН (1946–2026), кто на кого влияет (индекс FBIC), разбирает сценарии «что будет, если…» — кто встанет на чью сторону, у кого перевес, — и показывает их роликом. Есть игра, досье стран, горячие точки, спорные территории с переключателем «чьи границы», английская версия.

Это модель, а не прогноз.

## ИИ
Разборы сценариев и игра работают через нейросеть посетителя: кнопка «⚙ Подключить ИИ» — свой ключ Gemini, OpenAI, Claude, OpenRouter, DeepSeek, Groq, Mistral, xAI или локальные Ollama / LM Studio. Ключ хранится только в браузере посетителя и отправляется напрямую провайдеру; у сайта нет сервера. Без ключа работает оценка по данным и её показ.

## Что обновляется само
- Линия фронта в Украине (спорные территории) — каждый день в 04:30 UTC: `tools/fetch_front.py` → `tools/prep_disputes.py` → `data/disputes.json` (задача `.github/workflows/site.yml`).

## Источники и лицензии
- Голосования ООН: E. Voeten et al., *United Nations General Assembly Voting Data* (Harvard Dataverse), 1946–2019; 2020–2026 — UN Digital Library (© ООН, некоммерческое использование с указанием источника).
- Индекс влияния FBIC: J. D. Moyer et al., Pardee Institute, Harvard Dataverse, CC0 1.0.
- Сила стран: Всемирный банк (WDI, CC BY 4.0), МВФ World Economic Outlook, SIPRI (военные расходы, ядерное оружие, поставки оружия), NATO, Our World in Data / Energy Institute.
- Границы: Natural Earth (общественное достояние). Линия фронта: DeepState (deepstatemap.live) через github.com/cyterat/deepstate-map-data.
- Флаги: flag-icons (MIT).
