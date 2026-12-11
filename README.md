# The Last One Who Remembers — Prototype 0.1

Psychological horror / mystery / puzzle adventure, first person. Godot **4.8**, GDScript, Compatibility renderer.

## Запуск

Откройте папку в Godot 4.8 (Import → `project.godot`) и нажмите F5. Главная сцена: `scenes/main/main.tscn`.

## Управление

| Клавиша | Действие |
|---|---|
| W A S D | Движение |
| Мышь | Обзор |
| Space | Прыжок |
| E | Взаимодействие (подобрать фрагмент памяти) |
| F | Фонарик вкл/выкл |
| Q | Переключить REALITY / MEMORY (пока только логически, вывод в Output) |
| Esc | Освободить курсор; клик мышью — захватить снова |

## Структура

- `scenes/main/main.tscn` — точка входа: тестовая комната + игрок.
- `scenes/player/player.tscn`, `scripts/player/player_controller.gd` — игрок от первого лица.
- `scenes/levels/test_room.tscn`, `scripts/levels/test_room.gd` — тестовая комната.
- `scenes/interactables/memory_fragment.tscn`, `scripts/interactables/memory_fragment.gd` — фрагмент памяти.
- `scripts/reality/reality_manager.gd` — Autoload `RealityManager`, состояние REALITY / MEMORY.
