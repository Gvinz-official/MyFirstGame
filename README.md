# The Last One Who Remembers — Horror Prototype (этап 4)

Psychological horror / mystery / puzzle adventure, first person. Godot **4.8**, GDScript, Compatibility renderer.

## Запуск

Откройте папку в Godot 4.8 (Import → `project.godot`) и нажмите F5. Главная сцена: `scenes/main/main.tscn`.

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
| Esc | Меню паузы: продолжить, сохранить, загрузить, чувствительность мыши, выход |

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

- `scenes/main/main.tscn` — точка входа: тестовая комната + игрок.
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
- `assets/audio/sfx/` — звуки, сгенерированные в ElevenLabs (источник и лицензия — `assets/audio/CREDITS.md`). Синтетические заглушки можно вернуть: `python3 tools/generate_audio.py`.
- `scenes/ui/game_ui.tscn` — HUD, журнал, пауза; `GameUI` — единственный владелец паузы и курсора.

## Новое воспоминание

1. ПКМ по `resources/memories/` → New Resource → `MemoryData`, заполнить поля в Inspector.
2. Перетащить `scenes/interactables/memory_fragment.tscn` в уровень и назначить ресурс в поле `memory`.

## Сохранения

Каждая система отдаёт и принимает свои данные (`get_save_data()` / `apply_save_data()`). Загрузка перезагружает
сцену уровня; подбираемые объекты, двери и триггеры при старте сами сверяются с менеджерами.
