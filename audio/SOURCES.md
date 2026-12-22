# Об источниках звука

Все реплики написаны специально для этой вымышленной истории. Роли исполняют синтетические голоса, а не реальные люди, показанные в пародии. Для гостей не используются записи, образцы или голосовые отпечатки гостей. Игроку не нужны ключ, движок синтеза, внешняя сеть или модели. В игру попадают только готовые дорожки. Полный каталог с текстами и соответствиями ролей остаётся на стороне хоста.

**Silero CIS Base v5, префикс cis:** встроенные синтетические дикторы русского языка. В game assets сохранён только результат синтеза нашего текста. Пакет с весами не распространяется. Это именно базовая редакция CIS с лицензией MIT, а не основной v5_ru и не CIS Ext с ограничением NC. Оригинальный источник: [таблица голосов и условия Silero Team](https://github.com/snakers4/silero-models#v5-cis-base-models), [лицензия для этой конкретной редакции](https://github.com/snakers4/silero-models/blob/master/LICENSE_CIS), [официальный перечень файлов](https://github.com/snakers4/silero-models/blob/master/models.yml). Допустимо создание локальных дорожек для публичного игрового проекта при соблюдении указанной лицензии. В аудиоданные не включены строки документации или записи дикторов. Стабильное назначение опубликовано в voices.json; аудио нового персонажа не строится из изменения скорости, высоты или радиофильтра существующего.

Фоли и фоновые петли собственные: воспроизводимый синтез из физических огибающих, фильтрованного шума и резонаторов в tools/audio/build_foley.py. Не используются сторонние записи сирен, передач, игр, стримов, телефонов или микрофонов. Отдельная шина окружения. Каждый готовый файл закодирован как Ogg/Opus и получает имя по содержимому; никакие сетевые сервисы у игрока не вызываются.

FX.52 — собственная тихая дальняя перспектива того же стока в оцинкованную тележку, что и у FX.51. Десять секунд фильтрованных капель, затухающих резонансов и отражений синтезируются в tools/audio/build_press_canopy_bed.py; сторонних образцов нет. Сильные драматические варианты сохраняют прежнюю тишину.

FX.53 — собственный контакт лёгкой рамы с мокрым листом. Начальный импульс поставлен к существующей метке касания; сухой скользящий упор FX.33 в другой сцене остался прежним. Скрипт tools/audio/build_wet_frame_contact.py, без сторонних записей и голосов.

`FX.54` — оригинальный мягкий упор поворотной створки: затухающие моды металлической рамы и отфильтрованный удар мягкого ограничителя, без записи извне. Только общий физический контакт сценической створки в E09.S04.

`FX.55` — один оригинальный мягкий щелчок клавиши передачи, без речи, записи извне или тонального сигнала. В E09.S06 он доступен только тому же владельцу, что и соответствующая закрытая реплика; существующие записи и каналы не изменены.

FX.56: звук падения таблички на мокрое покрытие и более слабого повторного касания того же края. Собственные огибающие, резонаторы и шум воды в `tools/audio/build_plaque_splash.py`; записей людей, эфира, стекла и внешних сэмплов нет.

Не использованы Piper Irina с неоднозначным статусом датасета, Piper Ruslan (CC BY-NC-SA), RHVoice Lab (CC BY-NC-ND) и обычная русская редакция Silero (NC). Работоспособный движок сам по себе не подтверждает права на конкретный голос или на выпуск его результата.

### Остальные голоса и восстановление студии

* **Supertone Supertonic 3** (`super`): шесть разных встроенных стилей M1–M5 и F1, не клоны и не пользовательские образцы. [Модель](https://huggingface.co/Supertone/supertonic-3/tree/3cadd1ee6394adea1bd021217a0e650ede09a323); [Open RAIL-M, раздел 6 и приложение A](https://huggingface.co/Supertone/supertonic-3/blob/3cadd1ee6394adea1bd021217a0e650ede09a323/LICENSE). По п. 6 лицензиар не заявляет прав на результат; ограничения использования продолжают действовать. Игра обозначает синтез в лобби, не выдаёт записи за слова реального гостя, не клонирует голоса, не пропагандирует причинение вреда.
* **Piper** (`piper`): [Denis](https://huggingface.co/rhasspy/piper-voices/blob/890beba2eedb4aa016bdea94cd4f8b0b47dfd359/ru/ru_RU/denis/medium/MODEL_CARD) и [Dmitri](https://huggingface.co/rhasspy/piper-voices/blob/890beba2eedb4aa016bdea94cd4f8b0b47dfd359/ru/ru_RU/dmitri/medium/MODEL_CARD). Это разные голоса, каждый отдельно снабжён карточкой: русские исходные голосовые наборы CC0; репозиторий весов MIT. Используем предварительно записанный результат оригинального текста, а не оригинальные записи или веса. Лицензия сборочного приложения Piper GPL не является лицензией всех голосов.
* **Alpha Cephei, Vosk TTS 0.9 multi** (`vosk`): два разных мужских ID конечной модели, 3 и 4. [Официальный выпуск](https://github.com/alphacep/vosk-tts), [архив без ключей](https://alphacephei.com/vosk/models/vosk-model-tts-ru-0.9-multi.zip). Лицензия именно весов 0.9 заявлена в корневом README внутри архива: Apache 2.0. [Карточка семейства](https://huggingface.co/alphacep/vosk-tts-ru-multi) описывает искусственные мужские голоса 0.7; сборка использует файл 0.9 и не принимает карточку другой версии за разрешение для файла 0.9.
* **Mikhail Utrobin, UtrobinTTS** (`utrobin`): голос 1 модели low multispeaker, [первичная карточка Apache 2.0](https://huggingface.co/utrobinmv/tts_ru_free_hf_vits_low_multispeaker/blob/0e9a39581aac24f21487004f7e4f6c4c8c441de2/README.md). Только озвученный оригинальный игровой текст; саму модель не включаем.
* Ударения в произношении помогает расставлять [словарь RUAccent](https://huggingface.co/ruaccent/accentuator/tree/b78ae5ea1e62beaf138bed1865cd8c3b0b5ca855/dictionary), сборочный источник. На устройстве игрока нет словаря, кода синтеза и обращений к этим сервисам. Исключения для имён, омографов и пауз редактируются в листах pronunciation*.tsv; субтитры не содержат технической разметки.

Вне игрового репозитория подготовьте приватный каталог моделей. Скачивание намеренное и опциональное: `python tools/audio/fetch_studio.py --dir /PATH/OUTSIDE/REPO --group cis piper vosk super utrobin accents`. Для уже готовых Ogg этот шаг не нужен. URL с привязанными версиями и SHA-256, а также размеры перечислены в `tools/audio/studio_inputs.json`. Для повторного рендера в Python 3.12: numpy, scipy, ffmpeg с libopus, CPU torch 2.7.1, piper-tts 1.9.2, vosk-tts 0.3.61, tokenizers 0.21.4, supertonic 1.3.1, onnxruntime 1.32.0. `python tools/audio/render_lines.py --models /PATH/OUTSIDE/REPO story/production/lines-E01-pilot.tsv` записывает только строки с изменившимся составом/текстом/режиссурой. `python tools/audio/auditions.py --models /PATH/OUTSIDE/REPO` создаёт три пробы для каждой роли отдельно от игры. Хранить тестовые записи, приёмочные пробы и манифесты с текстами вне статической раздачи браузеру.

Женский голос 0 той же зафиксированной модели UtrobinTTS отведён новой вымышленной посетительнице читального зала; мужской голос 1 остаётся у прежней роли. Это разные исходные дикторы из указанной карточки Apache 2.0, а не сдвиг высоты или заимствование голоса реального человека.

Ещё два независимых вымышленных голоса читального зала:

* Для старшего собеседника использован предустановленный `bel_anatoliy` из тех же проверенных MIT-весов Silero CIS Base. Это ранее не занятый диктор, ни у одной другой роли нет его языкового варианта. Русская реплика передаётся по штатному параметру `lang="ru"`, не переводится; ни голосовая запись человека, ни имитация героя, ни сдвиг высоты не используются. Это отдельный русскоязычный актёрский материал, не утверждение, что исходный пресет маркирован русским.
* Для молодого собеседника взят встроенный мужской `M` из [tiny-voca-ru, Evgeniy Chetvertkov, точная ревизия](https://huggingface.co/egnch/tiny-voca-ru/tree/406538817cc365e55b6571c12b81ca74e4cb878c). Локальный движок и веса Apache-2.0: [LICENSE](https://huggingface.co/egnch/tiny-voca-ru/blob/406538817cc365e55b6571c12b81ca74e4cb878c/LICENSE), [NOTICE](https://huggingface.co/egnch/tiny-voca-ru/blob/406538817cc365e55b6571c12b81ca74e4cb878c/NOTICE); исходная архитектура tiny-voca, Muhammed Nazeem (Apache-2.0). Авторы выпустили [синтетический обучающий набор](https://huggingface.co/datasets/egnch/tiny-voca-ru-dataset) по CC BY 4.0, при создании авторы использовали Qwen3-TTS. Ударения в наших репликах расставлены явно, вспомогательные данные ruaccent MIT. Для игры записан собственный русский текст, данные обучения и веса не распространяются. Не клонировали и не прописывали голос какой-либо реальной личности; скорость и высота штатного тембра не изменены.

Для восстановления последнего источника сборщику нужны группа `tinyru` в `fetch_studio.py` и пакет `tiny-voca-ru==0.2.3` (PyPI; SHA256 колеса `d4ccb9bee32ef77a90bcc87ccbb8ea1feb827349b48623545d496216163349c2`). Модели не нужны в игре.

### Silero CIS Base text of notice

MIT License

Copyright (c) 2025-present Silero Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
