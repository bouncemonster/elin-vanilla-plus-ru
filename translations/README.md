# Elin Vanilla+ RU1

## SellPrice

Исходник MIT автора air1068 закреплён commit
af6e831c05930473f29dceb8555bc1547803271f:
https://github.com/air1068/SellPrice/blob/af6e831c05930473f29dceb8555bc1547803271f/SellPrice.cs

Наше изменение: «Ценность: » только при Lang.langCode=RU; исходная формула
GetPrice(CurrencyType.Money, false, PriceType.Default, null) сохранена.
Версия плагина0.1.0, informational revision0.1.0+vanillaplus.ru1.
Лицензия автора сохранена в SELLPRICE-LICENSE.

## FoodInspector

Авторская Workshop-подписка3382730130 содержит src/project/EntryPoint.cs и Patch.cs.
Здесь только наш foodinspector-ru1.patch: восемь сокращений русских характеристик
и синтаксически эквивалентная адаптация к C#5. Питание, числовые формулы,
цвета и функциональные настройки не изменяются. Версия плагина0.1.0.4 сохраняется.

## Локальная сборка

scripts/build_ru.py читает15 игровых/BepInEx ссылок из собственной копии Elin,
проверяет SHA, применяет diff только к точным авторским исходникам и пишет
новую папку. Ключ --prepare-only готовит исходники без компилятора. Без него
нужен Windows .NET Framework C# compiler, поддерживающий C#5. SDK устанавливать
специально для этого рецепта не требуется, если csc.exe уже имеется.

Параметры --elin-directory, --workshop-content и --output указывают соответственно
установленную копию Elin, каталог Steam steamapps/workshop/content и новый
выходной каталог. --csc позволяет задать существующий компилятор; по умолчанию
C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe.

Скрипт не устанавливает DLL в игру. Результаты SellPrice.dll и
flammpfeil.FoodInspector.dll переносите только в свои локальные пакеты
Mod_VanillaPlus_SellPrice и Mod_VanillaPlus_FoodInspector, сохранив прежние файлы.
Вторая копия того же package id в Workshop не должна быть включена одновременно.

Компиляция принятой версии прошла без ошибок и предупреждений против
Elin0.23.362.1. Контрольные суммы installed DLL описывают тот конкретный выпуск;
Windows csc может записать новые идентификаторы при повторной сборке, поэтому
байтовая воспроизводимость DLL между произвольными машинами не обещается.
Полнота визуальной проверки всех масштабов и реальной кнопки Deck не заявлена.

Игровые DLL и полные исходники/DLL FoodInspector не публикуются. Авторский
исходник остаётся в полученном через Steam пакете; репозиторий содержит
собственные изменения и сведения, необходимые для локальной сборки.

## Подпись режима привязки к пикселям

Для Elin 0.23.362.1, Steam build `26882702`, добавлен русский вариант
«По умолчанию» для ключа `Default`. Он используется в настройках привязки
к пикселям на вкладке «Другое». Русский слой сверялся с авторским пакетом
от 8 декабря, Workshop manifest `8069788530238963587`.

Поместите [vanillaplus-pixel-snap-ru.xlsx](vanillaplus-pixel-snap-ru.xlsx)
в `Package/Mod_VanillaPlus_QuickZoom/LangMod/RU/` рядом с
`quickzoom_config_ru.xlsx`. Для Steam Deck и Windows путь одинаков
относительно каталога установленной сборки. Файл содержит одну строку
на листе `General`. Включите русский язык и проверьте подпись на вкладке
«Другое». [Вызов переводчика в этой версии](https://github.com/Elin-Modding-Resources/Elin-Decompiled/blob/c6fd833fa8463a621dbdedb33121b5e86559dc51/Elin/ContentConfigOther.cs#L41)

SHA-256 файла `f4efa8854399e2d52643278716a8260ff1773da54734dad18089b06c5b809342`.
