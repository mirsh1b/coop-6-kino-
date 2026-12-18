# Об источниках звука

Все реплики написаны специально для этой вымышленной истории. Роли исполняют синтетические голоса, а не реальные люди, показанные в пародии. Для гостей не используются записи, образцы или голосовые отпечатки гостей. Игроку не нужны ключ, движок синтеза, внешняя сеть или модели. В игру попадают только готовые дорожки. Полный каталог с текстами и соответствиями ролей остаётся на стороне хоста.

**Silero CIS Base v5, префикс cis:** встроенные синтетические дикторы русского языка. В game assets сохранён только результат синтеза нашего текста. Пакет с весами не распространяется. Это именно базовая редакция CIS с лицензией MIT, а не основной v5_ru и не CIS Ext с ограничением NC. Оригинальный источник: [таблица голосов и условия Silero Team](https://github.com/snakers4/silero-models#v5-cis-base-models), [лицензия для этой конкретной редакции](https://github.com/snakers4/silero-models/blob/master/LICENSE_CIS), [официальный перечень файлов](https://github.com/snakers4/silero-models/blob/master/models.yml). Допустимо создание локальных дорожек для публичного игрового проекта при соблюдении указанной лицензии. В аудиоданные не включены строки документации или записи дикторов. Стабильное назначение опубликовано в voices.json; аудио нового персонажа не строится из изменения скорости, высоты или радиофильтра существующего.

Фоли и фоновые петли собственные: воспроизводимый синтез из физических огибающих, фильтрованного шума и резонаторов в tools/audio/build_foley.py. Не используются сторонние записи сирен, передач, игр, стримов, телефонов или микрофонов. Отдельная шина окружения. Каждый готовый файл закодирован как Ogg/Opus и получает имя по содержимому; никакие сетевые сервисы у игрока не вызываются.

Не использованы Piper Irina/Dmitri с неоднозначным статусом датасета, Piper Ruslan (CC BY-NC-SA), RHVoice Lab (CC BY-NC-ND) и обычная русская редакция Silero (NC). Работоспособный движок сам по себе не подтверждает права на конкретный голос или на выпуск его результата.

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
