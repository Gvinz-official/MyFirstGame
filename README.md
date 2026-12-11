# The Last One Who Remembers — Vertical Slice (этап 5)

Psychological horror / mystery / puzzle adventure, first person. Godot **4.8**, GDScript, Compatibility renderer.

## Запуск

Откройте папку в Godot 4.8 (Import → `project.godot`) и нажмите F5. Открывается главное меню
(`scenes/main/main_menu.tscn`): «Новая игра» запускает квартиру, «Тестовая комната» — старый полигон прототипов.

## Управление

| Клавиша | Действие |
|---|---|
| W A S D | Движение |
| Мышь | Обзор |
| Space | Прыжок |
| E | Взаимодействие (подсказка появляется под прицелом) |
| F | Фонарик вкл/выкл |
| Q | Переключить REALITY / MEMORY |
| Tab | Журнал воспоминаний (пауза) |
| Esc | Меню паузы: продолжить, сохранить, загрузить, настройки, главное меню, выход |

## Уровень «Квартира» (Vertical Slice)

Элиас просыпается в своей квартире в 03:17. Света нет, все часы стоят. Порядок событий:

1. Спальня: обучение (движение, фонарик, взаимодействие), будильник, первый обрывок фотографии.
2. Коридор: радио в гостиной включается само — голос Лины. Входная дверь заперта.
3. Гостиная: рисунок Лины (первое воспоминание) открывает переключение реальности (Q).
   Семейная фотография порвана — головоломка «Broken Photograph»: три обрывка в спальне (REALITY),
   на кухне (REALITY) и в ванной (только MEMORY).
4. Собранная фотография подсказывает, где ключ: в кошке-копилке на кухне. Копилка цела только в MEMORY —
   ключ берётся в прошлом и остаётся в настоящем («The Locked Room»).
5. Аномалии: дверь спальни захлопывается, на зеркале появляется надпись, после ключа — шаги в пустом коридоре
   и тёмная фигура на фотографии.
6. Комната Лины: музыкальная шкатулка запускает «The First Visitor». Выйти из комнаты нельзя — нужно спрятаться
   в шкаф. После встречи фигура исчезает с фотографии, входная дверь открывается сама.
7. Выход на лестничную площадку — лестница ведёт в школу.

Автосохранение: после первого воспоминания, фотографии, ключа, комнаты Лины и встречи с The Hollow.
Главное меню → «Продолжить» загружает последнее сохранение.

## Уровень «Школа» (Full Production, greybox)

Школа Лины, ночь, 03:17. Головоломка «The Missing Student»: школа «забыла» Лину — её нет на фото класса,
в журнале и на крючках в гардеробе.

1. Холл: фото 2 «Б» с пустым местом, гардероб — бирка «Лина В.» на полу (REALITY), её дождевик (MEMORY).
2. Коридор: в REALITY играет музыкальная шкатулка — на звук в класс 1А, в шкафу рисунок Лины.
3. Оба следа найдены — дверь старого крыла открывается сама.
4. Класс 2 «Б»: на столе учителя осколок «Школьный праздник» (REALITY) — это **ложное воспоминание** Daniel Cross.
   Настоящее — «Парта у окна» — только в MEMORY, на месте её парты.
5. Старое крыло: «Someone Is Following You» — коридор с тремя поворотами, фигура в конце стоит всё ближе.
6. Учительская: к классному журналу **применяется воспоминание**. Ложное вписывает чужое имя (искажение),
   настоящее возвращает «Вейн Лина»; фото в холле восстанавливается.
7. Архив открывается только через **Memory Sacrifice**: стекло у двери просит отдать воспоминание
   (панель выбора; чужие и слишком «дешёвые» не принимаются). Отданное помечается в журнале.
8. Архив: записка Анны Вайс, дверь во двор. Финальная реплика Лины зависит от того, что было отдано.

Автосохранение: прибытие, оба следа, открытое крыло, коридор, имя, архив, записка.
Генератор: `python3 tools/build_school.py` (общие функции генераторов — `tools/level_kit.py`).

## Настройки

Чувствительность мыши; громкость (общая, звуки, окружение, голоса — аудиошины в `default_bus_layout.tres`);
полный экран; VSync; масштаб 3D-рендера 50–100 %; динамическое разрешение с целью 30 или 60 FPS.
В Compatibility (Godot 4.8) масштаб 3D работает только в режиме Bilinear (FSR — только в Forward+), поэтому
динамическое разрешение — простой регулятор: при FPS ниже цели масштаб снижается шагами до 50 %, при запасе
возвращается к выбранному. Интерфейс всегда рисуется в полном разрешении.

## Прохождение тестовой комнаты (Prototype 0.3)

Дверь в комнату Лины заперта (The Locked Room). Порванная фотография на западной стене (Broken Photograph):
один обрывок лежит на коробке только в REALITY, второй — на столе только в MEMORY. Сложенная фотография
даёт подсказку, после которой в MEMORY у ковра появляется ключ Лины. Ключ отпирает дверь; внутри второе воспоминание.

## Хоррор-сцена «The First Visitor» (этап 4)

После шкатулки в комнате Лины мелодия обрывается, гаснет свет, мир возвращается в REALITY (Q заблокирована).
The Hollow приходит из главной комнаты, копируя услышанные ранее звуки (шаги Элиаса, скрип двери), появляется
в проёме и преследует игрока. Спасение — спрятаться в шкаф (E) и не выходить, пока оно не исчезнет, или продержаться
до конца погони. Если поймает — перезапуск с автоматического чекпоинта в начале сцены.

## Структура

- `scenes/main/main_menu.tscn` — главное меню (точка входа); `scenes/main/game.tscn` — квартира + игрок + интерфейс;
  `scenes/main/main.tscn` — тестовая комната + игрок.
- `scenes/levels/apartment.tscn`, `scripts/levels/apartment.gd` — уровень «Квартира» и его сюжетный порядок.
  Черновая геометрия собрана скриптом `tools/build_apartment.py` (одноразово; после правок в редакторе не запускать).
- `scripts/interactables/anomaly_trigger.gd` — постановочная аномалия в зоне (звук, захлопнуть дверь, диалог);
  `hint_trigger.gd` — подсказка обучения; `scripts/reality/reality_ambience.gd` — фоновый звук REALITY/MEMORY.
- `scenes/ui/settings_panel.tscn` — настройки (меню и пауза); `scenes/ui/demo_end_screen.tscn` — финальная карточка.
- `scenes/player/player.tscn`, `scripts/player/player_controller.gd` — игрок от первого лица.
- `scenes/levels/test_room.tscn`, `scripts/levels/test_room.gd` — тестовая комната.
- `scenes/interactables/memory_fragment.tscn`, `scripts/interactables/memory_fragment.gd` — фрагмент памяти.
- `scripts/reality/reality_manager.gd` — Autoload `RealityManager`, состояние REALITY / MEMORY.
- `scripts/reality/reality_*.gd` — компоненты, реагирующие на смену реальности: видимость (`reality_visibility`), `Environment`, свет, материалы.
- `scripts/memory/memory_data.gd` — ресурс `MemoryData`; экземпляры в `resources/memories/*.tres`.
- `scripts/memory/memory_manager.gd` — Autoload `MemoryManager`, полученные воспоминания.
- `scripts/settings/settings_manager.gd` — Autoload `SettingsManager`, настройки (`user://settings.cfg`).
- `scripts/puzzles/puzzle_manager.gd` — Autoload `PuzzleManager`, флаги прогресса (предметы, решённые головоломки, двери, события).
- `scripts/dialogue/` — Autoload `DialogueManager` и ресурсы `DialogueData` / `DialogueLine` (`resources/dialogues/*.tres`), субтитры.
- `scripts/save/save_manager.gd` — Autoload `SaveManager`, один слот в `user://savegame.json`.
- `scenes/interactables/door.tscn`, `pickup_item.tscn`; компоненты `examinable.gd`, `dialogue_trigger.gd`, `flag_visibility.gd`, `photo_frame_puzzle.gd`.
- `scripts/horror/horror_director.gd` — Autoload `HorrorDirector`: активное событие, блокировка реальности, напряжение (гул/сердцебиение), «пойман → чекпоинт».
- `scripts/audio/sound_manager.gd` — Autoload `SoundManager`: 3D-звуки и `sound_reported` (что «слышит» мир).
- `scenes/horror/hollow.tscn` — The Hollow; `scripts/horror/first_visitor_event.gd` — постановка сцены.
- `scenes/interactables/wardrobe.tscn` (`hiding_spot.gd`) — укрытие; `scripts/player/footsteps.gd` — шаги игрока.
- `assets/textures/` — текстуры Poly Haven (CC0), источники в `assets/textures/CREDITS.md`.
- `assets/materials/` — общие материалы (`.tres`) уровней и моделей; их пишут `tools/build_apartment.py` и `tools/build_school.py` (общие функции — `tools/level_kit.py`, там же плинтусы, карнизы, наличники и подоконники). `contact_shadow.tres` — мягкая тень под мебелью.
- `assets/models/furniture/` — модели мебели квартиры и школы, дверей, штор, радиаторов и шкафа-укрытия (`.glb`), созданные скриптом Blender `tools/blender/build_furniture.py`; сторонних ассетов в них нет. Ткани (одеяла, шторы, подушки) строятся процедурно со складками; затенение в углах (ambient occlusion) запекается в Cycles в цвета вершин, под предметами на полу — сетка контактной тени. Пересборка:
  1. `pip install bpy` (модуль Blender для Python; проверено на Blender 5.3 и Python 3.13);
  2. `python3 tools/build_apartment.py` и `python3 tools/build_school.py` — материалы и сцены уровней;
  3. `python3 tools/blender/build_furniture.py` — модели (можно перечислить имена, например `chair sofa`);
  4. открыть проект в Godot (импорт), затем `python3 tools/blender/set_external_materials.py` и ещё раз открыть проект: модели получат материалы из `assets/materials/`.
  5. Параметры импорта текстур (сжатие для 3D, mipmaps, normal map): `python3 tools/set_texture_imports.py`, затем ещё один импорт.
- `assets/audio/sfx/`, `assets/audio/ambience/` — звуки, сгенерированные в ElevenLabs (источник и лицензия — `assets/audio/CREDITS.md`). Синтетические заглушки можно вернуть: `python3 tools/generate_audio.py`.
- `scenes/ui/game_ui.tscn` — HUD, журнал, пауза; `GameUI` — единственный владелец паузы и курсора.

## Новое воспоминание

1. ПКМ по `resources/memories/` → New Resource → `MemoryData`, заполнить поля в Inspector.
2. Перетащить `scenes/interactables/memory_fragment.tscn` в уровень и назначить ресурс в поле `memory`.

## Сохранения

Каждая система отдаёт и принимает свои данные (`get_save_data()` / `apply_save_data()`). Загрузка перезагружает
сцену уровня; подбираемые объекты, двери и триггеры при старте сами сверяются с менеджерами.
