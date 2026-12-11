# The Last One Who Remembers — Prototype 0.2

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
| Esc | Меню паузы: продолжить, чувствительность мыши, выход |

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
- `scenes/ui/game_ui.tscn` — HUD, журнал, пауза; `GameUI` — единственный владелец паузы и курсора.

## Новое воспоминание

1. ПКМ по `resources/memories/` → New Resource → `MemoryData`, заполнить поля в Inspector.
2. Перетащить `scenes/interactables/memory_fragment.tscn` в уровень и назначить ресурс в поле `memory`.
