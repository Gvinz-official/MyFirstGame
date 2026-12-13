#!/usr/bin/env python3
"""Собирает уровень «Архив памяти» (MEMORY FOUNDATION): scenes/levels/archive.tscn,
обёртку scenes/main/archive_game.tscn, диалоги (resources/dialogues/archive/) и воспоминания.

Одноразовый генератор; общие функции — tools/level_kit.py, модели — tools/blender/build_archive_props.py,
вывески и записки — tools/generate_archive_textures.py, звуки — tools/generate_archive_audio.py.
ВНИМАНИЕ: после ручных правок сцены в редакторе Godot этот скрипт не перезапускать.

Планировка (X — восток, Z — юг, потолок 3.2 м):
  Вестибюль, турникет               x -8..8,    z 20..34  (старт у южной стены)
  Коридор                           x -2..2,    z -22..20
  Лаборатория записи (каб. 1)       x -12..-2,  z 9..20     дверь z 14.5
  Кабинет Элиаса (каб. 2)           x -12..-2,  z -1..9     дверь z 4
  Комната отдыха (каб. 3)           x -12..-2,  z -12..-1   дверь z -6
  Серверный зал (скрытность)        x 2..26,    z -38..-8   дверь хранилища из коридора z -16
  Кабинет Анны Вайс                 x 26..36,   z -38..-24  дверь из зала z -30
  Палата 6 («Пустая комната»)       x 26..36,   z -50..-38  дверь из кабинета x 31
  Коридор погони                    A x 36..58 z -46..-42 -> B x 54..58 z -80..-42 -> C x 40..58 z -80..-76
  Шлюз ядра                         x 30..40,   z -84..-72
  Зал ядра THE RECALL (8 м)         x 12..30,   z -90..-66
"""
import math
import os
import random

import level_kit
from level_kit import *  # noqa: F401,F403

OUT = os.path.join(ROOT, "scenes", "levels", "archive.tscn")
LEVEL = SCR("levels/archive.gd")
RECEPTACLE = SCR("memory/memory_receptacle.gd")
SACRIFICE = SCR("memory/sacrifice_point.gd")
FLAG_ACTION = SCR("interactables/flag_action.gd")
HIDE = SCR("interactables/hiding_spot.gd")
CARETAKER = SCR("npc/caretaker.gd")
STEALTH = SCR("horror/stealth_event.gd")
CHASE = SCR("horror/chase_event.gd")
NOISE = SCR("horror/noise_zone.gd")
NAV = SCR("horror/nav_graph.gd")
FLICKER = SCR("fx/light_flicker.gd")

RNG = random.Random(1403)
E, L, C, A = "Элиас", "Лина", "Смотритель", "Анна Вайс"
set_height(3.2)


def D(dialogue_id, *lines):
    return write_dialogue("archive", dialogue_id, list(lines))


# ================================================================================================
# Материалы
# ================================================================================================
AR = {
    # Модели архива (имена = материалы в tools/blender/build_archive_props.py).
    "lab_metal": mat("lab_metal", (0.62, 0.64, 0.66), texture="painted_metal_shutter", world=False),
    "lab_white": mat("lab_white", (0.86, 0.87, 0.86), 0.45),
    "rack_black": mat("rack_black", (0.05, 0.055, 0.06), 0.5, metal=0.4),
    "led_green": mat("led_green", (0.2, 1.0, 0.4), 0.4, emission=(0.2, 1.0, 0.4), energy=4.0),
    "led_red": mat("led_red", (1.0, 0.15, 0.1), 0.4, emission=(1.0, 0.12, 0.08), energy=4.0),
    "capsule_glass": mat("capsule_glass", (0.55, 0.8, 0.9), 0.05, metal=0.2, emission=(0.1, 0.25, 0.32), energy=0.6),
    "memory_glow": mat("memory_glow", (0.6, 0.92, 1.0), 0.3, emission=(0.45, 0.85, 1.0), energy=2.6),
    "screen_glow": mat("screen_glow", (0.2, 0.4, 0.6), 0.2, emission=(0.25, 0.55, 0.85), energy=2.0),
    "lab_coat": mat("lab_coat", (0.82, 0.84, 0.85), texture="cotton_jersey"),
    "cake_cream": mat("cake_cream", (0.98, 0.9, 0.82), 0.6),
    "candle": mat("candle", (0.95, 0.65, 0.75), 0.5),
    "gift_red": mat("gift_red", (0.72, 0.1, 0.12), 0.45),
    "ribbon_gold": mat("ribbon_gold", (0.92, 0.72, 0.22), 0.3, metal=0.6),
    "rubber": mat("rubber", (0.03, 0.03, 0.03), 0.8),
    "balloon_red": mat("balloon_red", (0.85, 0.12, 0.12), 0.25),
    "balloon_blue": mat("balloon_blue", (0.2, 0.38, 0.9), 0.25),
    "balloon_yellow": mat("balloon_yellow", (0.98, 0.82, 0.2), 0.25, emission=(0.9, 0.75, 0.2), energy=0.6),
    "lamp_tube": mat("lamp_tube", (1.0, 1.0, 0.95), 0.3, emission=(1.0, 0.98, 0.92), energy=2.5),
    "core_ring": mat("core_ring", (0.3, 0.32, 0.36), texture="rusty_metal_02", world=False),
    # Только сцена.
    "floor_r": mat("ar_floor_r", (0.46, 0.48, 0.5), texture="terrazzo_tiles"),
    "floor_m": mat("ar_floor_m", (0.88, 0.88, 0.86), texture="terrazzo_tiles"),
    "hall_floor_r": mat("ar_hall_floor_r", (0.4, 0.4, 0.42), texture="concrete_floor_worn_001"),
    "hall_floor_m": mat("ar_hall_floor_m", (0.95, 0.95, 0.95), texture="concrete_floor_worn_001"),
    "wall_r": mat("ar_wall_r", (0.5, 0.53, 0.55), texture="worn_plaster_wall"),
    "wall_m": mat("ar_wall_m", (0.8, 0.82, 0.84), texture="white_stucco", normal_scale=0.6),
    "ward_r": mat("ar_ward_r", (0.55, 0.55, 0.58), texture="worn_plaster_wall"),
    "ward_m": mat("ar_ward_m", (1.0, 0.92, 0.94), texture="beige_wall_002"),
    "ceil_r": mat("ar_ceil_r", (0.32, 0.33, 0.35), texture="white_stucco", normal_scale=0.5),
    "ceil_m": mat("ar_ceil_m", (0.78, 0.79, 0.8), texture="white_stucco", normal_scale=0.5),
    "partition": mat("ar_partition_glass", (0.6, 0.75, 0.82, 0.22), 0.05, metal=0.3),
    "stripe_r": mat("ar_stripe_r", (0.35, 0.08, 0.06), 0.7),
    "stripe_m": mat("ar_stripe_m", (0.25, 0.55, 0.75), 0.6),
    "pipe": mat("ar_pipe", (0.42, 0.44, 0.46), texture="rusty_metal_02"),
    "outline": mat("ar_outline", (0.85, 0.85, 0.8, 0.35), 1.0, unshaded=True),
    "void": mat("ar_void", (0.0, 0.0, 0.0), 1.0, unshaded=True),
    "water": mat("ar_water", (0.32, 0.36, 0.4, 0.38), 0.02, metal=0.2),
}
for name in ("ar_partition_glass", "ar_outline", "ar_water"):
    lines = open(os.path.join(MAT_DIR, f"{name}.tres"), encoding="utf-8").read().rstrip("\n").split("\n")
    lines.append("transparency = 1")
    open(os.path.join(MAT_DIR, f"{name}.tres"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
for name in ("capsule_glass",):
    lines = open(os.path.join(MAT_DIR, f"{name}.tres"), encoding="utf-8").read().rstrip("\n").split("\n")
    lines = [ln for ln in lines if not ln.startswith("albedo_color")]
    lines += ["transparency = 1", f"albedo_color = {color(0.55, 0.8, 0.9, 0.28)}"]
    open(os.path.join(MAT_DIR, f"{name}.tres"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

FLOOR = (AR["floor_r"], AR["floor_m"])
HALL_FLOOR = (AR["hall_floor_r"], AR["hall_floor_m"])
WALL = (AR["wall_r"], AR["wall_m"])
WARD = (AR["ward_r"], AR["ward_m"])
CEIL = (AR["ceil_r"], AR["ceil_m"])
STRIPE = (AR["stripe_r"], AR["stripe_m"])
level_kit.TRIM = False      # у лаборатории свои плинтусы (полоса), карнизов нет

# ================================================================================================
# Воспоминания
# ================================================================================================
MEM_BDAY = write_memory(
    "memory_008_birthday", "memory_008", "Восьмой день рождения",
    "Четырнадцатое марта. Она задула свечи без меня: я задержался в лаборатории — запись шла хорошо. "
    "Вечером мне прислали фото торта. На нём было восемь свечей и пустой стул.", "guilt", "Элиас Вейн",
    ["archive", "lina"], 2)
MEM_COAT = write_memory(
    "memory_009_raincoat", "memory_009", "Жёлтый дождевик",
    "Лина в больничном коридоре, жёлтый дождевик поверх пижамы: «Я готова, пойдём домой». "
    "Врачи сказали — ещё неделя. Она повесила дождевик на крючок у двери, чтобы не забыть.", "grief",
    "Элиас Вейн", ["archive", "lina", "ward"], 1)
MEM_SONG = write_memory(
    "memory_010_lullaby", "memory_010", "Колыбельная",
    "Я пою ей колыбельную, путая слова. Она поправляет меня шёпотом и засыпает на середине куплета.",
    "love", "Элиас Вейн", ["archive", "lina", "ward"], 1)
MEM_STARS = write_memory(
    "memory_011_night_light", "memory_011", "Ночник со звёздами",
    "Я принёс из дома её ночник. Медсестра разрешила. Лина сказала, что теперь палата похожа на небо, "
    "и что звёзды не дадут ей потеряться.", "joy", "Элиас Вейн", ["archive", "lina", "ward"], 1)
MEM_LAST = write_memory(
    "memory_012_last_message", "memory_012", "Последнее сообщение",
    "Запись с больничного телефона. Её голос, совсем тихий: «Пап, не грусти. Если я усну надолго — ты всё "
    "равно живи. И включай мне звёзды». Этого не придумал архив. Это сказала она.", "love", "Лина Вейн",
    ["archive", "lina", "last_message"], 3, ["ending_last_memory"])

# ================================================================================================
# Диалоги
# ================================================================================================
DQ = {
    "arrival": D("ar_arrival", (E, "Лестница под ратушей. Я спускался по ней тысячу раз."),
                 (E, "«Memory Foundation». Я здесь работал. Как я мог это забыть?"),
                 (E, "Красный свет... аварийное питание. Здесь давно никого нет.")),
    "stairs": D("ar_stairs", (E, "Наверх пути нет. Дверь заперта с той стороны.")),
    "logo": D("ar_logo", (E, "«Фонд памяти. Проект THE RECALL». Мой проект.")),
    "desk": D("ar_desk", (E, "Стойка ресепшена. Журнал посетителей, последняя запись размыта водой.")),
    "desk_m": D("ar_desk_m", (E, "Ресепшен. Здесь всегда пахло кофе и пластиком новых пропусков.")),
    "badge": D("ar_badge", (E, "Пропуск. «Э. Вейн, ведущий инженер, допуск 2». С моей фотографией."),
               (E, "Я улыбаюсь на ней. Не помню, когда я так улыбался.")),
    "turnstile_need": D("ar_turnstile_need", (E, "Турникет. Красный огонёк. Без пропуска не пройти.")),
    "turnstile_done": D("ar_turnstile_done", (E, "Зелёный. «Добро пожаловать, Элиас»."),
                        (E, "Он помнит меня лучше, чем я его.")),
    "turnstile_after": D("ar_turnstile_after", (E, "Турникет открыт.")),
    "lab": D("ar_lab", (E, "Лаборатория записи. Здесь мы снимали воспоминания с добровольцев."),
             (E, "А потом — с меня.")),
    "console": D("ar_console", (E, "Пульт записи. На экране — моё имя и дата: четырнадцатое марта.")),
    "candles": D("ar_candles", (E, "Свечи. Восемь штук. Я купил их по дороге на работу...")),
    "capsule_deco": D("ar_capsule_deco", (E, "Учебная капсула. Пустая. В ней никогда ничего не хранили.")),
    "office": D("ar_office", (E, "Мой кабинет. Табличка на двери всё ещё с моим именем.")),
    "office_desk": D("ar_office_desk", (E, "Стол завален расчётами. Поверх — фотография: мы с Линой."),
                     (E, "Я смотрел на неё каждый вечер, когда оставался допоздна. То есть каждый вечер.")),
    "gift": D("ar_gift", (E, "Подарок. Красная бумага, золотая лента. Я так и не отдал его."),
              (E, "Внутри — ночник со звёздами. Нет... ночник я принёс позже. Здесь — что-то другое.")),
    "lounge": D("ar_lounge", (E, "Комната отдыха. В воспоминании — шарики и гирлянды."),
                (E, "Это не наш праздник. Это её праздник... он пробивается сквозь стены.")),
    "card": D("ar_card", (E, "Открытка. «Папа! Четырнадцатого марта мне будет восемь! Приходи в четыре»."),
              (E, "«Обещаешь?»")),
    "table_wrong": D("ar_table_wrong", (E, "Обычный стол с пятнами от кружек. В настоящем здесь ничего не было.")),
    "table_missing": D("ar_table_missing", (E, "Этот стол помнит праздник. Но на нём пусто."),
                       (E, "Свечи, подарок, открытка... Всё, что я должен был принести.")),
    "table_done": D("ar_table_done", (E, "Торт. Восемь свечей. Пустой стул."),
                    (L, "Ты обещал. Четырнадцатое марта, в четыре."),
                    (E, "Один-четыре-ноль-три. Её день рождения. Я никогда больше не забуду эти цифры.")),
    "table_after": D("ar_table_after", (E, "Свечи горят и не тают. Восемь свечей.")),
    "fridge": D("ar_fridge", (E, "Холодильник. Подписанные контейнеры: «А. В.», «Э. В. — не трогать!»")),
    "vault_locked": D("ar_vault_locked", (E, "Тяжёлая дверь хранилища. Рядом кодовый замок.")),
    "keypad_need": D("ar_keypad_need", (E, "«Введите код». Подсказка на экране: «день, который ты пропустил»."),
                     (E, "Какой день? Я пропустил слишком много дней.")),
    "keypad_done": D("ar_keypad_done", (E, "Один. Четыре. Ноль. Три."),
                     ("", "(Замок щёлкает. Где-то глубоко загудели вентиляторы.)")),
    "keypad_after": D("ar_keypad_after", (E, "Код принят.")),
    "vault_open": D("ar_vault_open", (E, "Серверный зал. Здесь хранятся все записи. Все мы.")),
    "stealth_start": D("ar_stealth_start", (E, "Там, между стойками... оно. Ходит по кругу."),
                       (E, "Нужно тихо. Очень тихо.")),
    "tray": D("ar_tray", (E, "Нет-нет-нет... Оно услышало. Под стол, быстро!")),
    "stealth_end": D("ar_stealth_end", (E, "Кабинет Анны. Дверь закрылась, и шаги стихли."),
                     (E, "Оно не пошло за мной. Пока.")),
    "capsules": D("ar_capsules", (E, "Три капсулы. Три вечера в палате шесть."),
                  (E, "Где-то щёлкнул замок. Дверь кабинета Анны.")),
    "office_locked": D("ar_office_locked", (E, "Заперто. Кабинет доктора Вайс."),
                       (E, "Дверь не откроется, пока я не заберу то, что лежит в капсулах. Не знаю, откуда я это знаю.")),
    "capsule_broken": D("ar_capsule_broken", (E, "Разбитая капсула. Воспоминание вытекло, как вода.")),
    "rack": D("ar_rack", (E, "Сервер. На табличке номера пациентов. Тысячи записей.")),
    "anna_office": D("ar_anna_office", (E, "Анна Вайс. Она руководила программой. И она пыталась меня остановить.")),
    "note1": D("ar_note1", (E, "Почерк Анны: «Recall не возвращает людей. Он возвращает то, что мы о них помним»."),
               (E, "«Э. говорит с капсулой так, будто она слышит».")),
    "note2": D("ar_note2", (E, "«Протокол 31. Образ Л. В. нестабилен. Донор отказывается прекращать запись»."),
               (E, "«Я отключу ядро сама, если придётся». Донор — это я.")),
    "board": D("ar_board", (E, "Доска с делами. Даниил Кросс, девять лет. Лина Вейн, восемь лет."),
               (E, "Красной ниткой от неё ко мне. «Донор: Вейн Э.». И приписка: «Не возвращать».")),
    "recorder": D("ar_recorder", (A, "Запись тридцать два. Элиас, если ты это слушаешь — значит, ты снова здесь."),
                  (A, "Лины больше нет. Уже давно. То, что ты собрал в ядре, — не она. Это твоя память о ней."),
                  (A, "Каждый раз, когда ты её «возвращаешь», ты забываешь что-то своё. Скоро не останется тебя."),
                  (A, "Палата шесть открыта. Посмотри на неё. Вспомни, как было на самом деле."),
                  (A, "А потом реши. Я больше не могу решать за тебя.")),
    "recorder_after": D("ar_recorder_after", (A, "...Вспомни, как было на самом деле. А потом реши.")),
    "anna_door": D("ar_anna_door", (E, "Палата шесть. Замок на двери щёлкнул сам.")),
    "ward_locked": D("ar_ward_locked", (E, "Палата шесть. Заперто."),
                     (E, "Анна что-то оставила здесь. Сначала — её кабинет.")),
    "ward": D("ar_ward", (E, "Пусто. Ни кровати, ни тумбочки. Голые стены."),
              (E, "Как будто её здесь никогда не было.")),
    "bed_need": D("ar_bed_need", (E, "Здесь, у стены, стояла кровать. На полу — светлый след."),
                  (E, "Я помню, как пел ей здесь... Нет. Пока не помню.")),
    "bed_done": D("ar_bed_done", (E, "Колыбельная. Я путал слова, а она поправляла."),
                  ("", "(Кровать проступает из пустоты — простыни ещё помнят её тепло.)")),
    "bed_after": D("ar_bed_after", (E, "Её кровать. Подушка до сих пор примята.")),
    "coat_need": D("ar_coat_need", (E, "Крючок у двери. На нём ничего не висит."),
                   (E, "Она что-то вешала сюда, чтобы не забыть...")),
    "coat_done": D("ar_coat_done", (E, "Жёлтый дождевик. «Я готова, пойдём домой».")),
    "coat_after": D("ar_coat_after", (E, "Дождевик ещё мокрый. Она так и не надела его снова.")),
    "light_need": D("ar_light_need", (E, "У изголовья — квадратный след, будто стояла тумбочка."),
                    (E, "Здесь что-то светилось ночами.")),
    "light_done": D("ar_light_done", (E, "Ночник. По стенам поплыли звёзды."),
                    (L, "Теперь я не потеряюсь.")),
    "light_after": D("ar_light_after", (E, "Звёзды медленно кружат по потолку.")),
    "room_restored": D("ar_room_restored", (L, "Пап... ты вспомнил мою комнату."),
                       (E, "Я всё помню, Лина. Всё, что смог."),
                       ("", "(Где-то за стеной щёлкнул замок второй двери.)")),
    "exit_locked": D("ar_exit_locked", (E, "Вторая дверь палаты. Заперта."),
                     (E, "Сначала — комната. Я должен её вспомнить.")),
    "chase_start": D("ar_chase_start", (E, "Шаги. Позади. Мои шаги..."), (E, "Бежать!")),
    "chase_hidden": D("ar_chase_hidden", (E, "Оно постояло... и растворилось."),
                      (E, "Идти дальше. К ядру.")),
    "chase_end": D("ar_chase_end", (E, "Дверь захлопнулась. Оно осталось там."),
                   (E, "Шлюз ядра. Дальше — THE RECALL.")),
    "debris": D("ar_debris", (E, "Обвал. Потолок не выдержал. Можно протиснуться слева.")),
    "core_inactive": D("ar_core_inactive", (E, "Дверь ядра. Над ней ладонь из металла."),
                       (E, "Сначала — пройти коридор. Я ещё не готов.")),
    "core_first": D("ar_core_first", (E, "«Вход только в обмен на воспоминание»."),
                    (E, "Так работает ядро: чтобы войти, нужно отдать часть себя.")),
    "core_nothing": D("ar_core_nothing", (E, "Ладонь холодная. Мне нечего ей отдать... Нужно что-то, что мне дорого.")),
    "core_done": D("ar_core_done", (E, "Я отдал его. И уже не помню, что это было."),
                   ("", "(Двери ядра расходятся. Изнутри льётся голубой свет.)")),
    "core_after": D("ar_core_after", (E, "Дверь открыта. Ядро ждёт.")),
    "core_screen": D("ar_core_screen", (E, "«Образ: Лина Вейн. Стабильность тридцать восемь процентов»."),
                     (E, "«Донор: подключён». Я никогда не отключался.")),
    "final": D("ar_final", (E, "THE RECALL. Всё, что я помню о ней, — здесь. И всё, что я потерял."),
               (L, "Пап, ты пришёл."),
               (C, "Теперь выбирай, Элиас. Отпустить. Остаться. Или вспомнить, как было на самом деле.")),
    "staff": D("ar_staff", (E, "Сотрудник лаборатории. Лица не разглядеть — я их почти не замечал.")),
    "water": D("ar_water", (E, "Вода на полу. Трубы текут, а насосы давно встали.")),
    # Смотритель.
    "c0_greet": D("ar_c0_greet", (C, "Ты спустился. Значит, часы на площади всё-таки пошли."),
                  (E, "Вы и здесь?"),
                  (C, "Я везде, где ты что-то помнишь. Здесь ты помнишь больше всего — и больше всего прячешь."),
                  (C, "Пропуск. Он лежит там, где ты оставил его в последний счастливый день.")),
    "c0_talk": D("ar_c0_talk", (C, "Ресепшен помнит тебя молодым. Посмотри на него глазами того дня.")),
    "c1_greet": D("ar_c1_greet", (C, "Ты прошёл. Оно бежало за тобой твоими же шагами."),
                  (C, "За этой дверью — ядро. Оно пустит тебя, только если ты отдашь ему что-то своё."),
                  (C, "Выбирай внимательно. Некоторые воспоминания стоят дороже двери.")),
    "c1_talk": D("ar_c1_talk", (C, "То, что Лина сказала тебе сама, — не отдавай. Если найдёшь это. Если уже нашёл.")),
}

# ================================================================================================
# Корень, окружение, звук
# ================================================================================================
S.node("Archive", "Node3D", None, {"script": LEVEL},
       node_paths=["vault_door", "office_door", "ward_door", "ward_exit_door"])
ROOT_PROPS = S.nodes[-1]
env_r = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.0, 0.0, 0.0),
    "ambient_light_source": "2", "ambient_light_color": color(0.3, 0.32, 0.38), "ambient_light_energy": "0.5",
    "tonemap_mode": "2", "glow_enabled": "true", "glow_intensity": "0.7", "glow_bloom": "0.08",
    "fog_enabled": "true", "fog_light_color": color(0.05, 0.04, 0.045), "fog_density": "0.035"})
# MEMORY: чистая лаборатория, но без пересвета — приглушённый фон, контраст и ACES вместо «белой стены».
env_m = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.3, 0.32, 0.35),
    "ambient_light_source": "2", "ambient_light_color": color(0.8, 0.83, 0.9), "ambient_light_energy": "0.22",
    "tonemap_mode": "3", "tonemap_exposure": "1.02", "tonemap_white": "6.0",
    "glow_enabled": "true", "glow_intensity": "0.32", "glow_bloom": "0.03", "glow_hdr_threshold": "1.2",
    "adjustment_enabled": "true", "adjustment_contrast": "1.12", "adjustment_saturation": "1.06",
    "fog_enabled": "true", "fog_light_color": color(0.5, 0.53, 0.58), "fog_density": "0.006"})
S.node("WorldEnvironment", "WorldEnvironment", ".", {
    "environment": env_r, "script": R_ENV, "reality_environment": env_r, "memory_environment": env_m})
S.node("Ambience", "Node", ".", {
    "script": R_AMB, "reality_stream": SND("ambience/ambience_archive_reality.ogg"),
    "memory_stream": SND("ambience/ambience_archive_memory.ogg"), "volume_db": "-4.0"})

REAL = reality_group(".", "RealityOnly", REALITY)
MEM = reality_group(".", "MemoryOnly", MEMORY)
STATIC = S.node("Static", "Node3D")
PROPS = S.node("Props", "Node3D")
LIGHTS = S.node("Lights", "Node3D")
DOORS = S.node("Doors", "Node3D")


# ================================================================================================
# Полы и потолки (плиткой: у Compatibility не больше 8 источников света на объект)
# ================================================================================================
def floor(name, x0, x1, z0, z1, reality, surface="tile", tile=5.0, ceiling=True, ceil_h=None):
    nx, nz = max(1, round((x1 - x0) / tile)), max(1, round((z1 - z0) / tile))
    w, d = (x1 - x0) / nx, (z1 - z0) / nz
    ch = ceil_h if ceil_h is not None else level_kit.H
    for i in range(nx):
        for j in range(nz):
            c = (x0 + (i + 0.5) * w, z0 + (j + 0.5) * d)
            mesh(STATIC, f"{name}F{i}_{j}", (c[0], -0.05, c[1]), (w, 0.1, d), reality[0], reality=reality)
            if ceiling:
                mesh(STATIC, f"{name}C{i}_{j}", (c[0], ch + 0.05, c[1]), (w, 0.1, d), CEIL[0], reality=CEIL)
    body = S.node(f"{name}Body", "StaticBody3D", STATIC, {
        "transform": tf(((x0 + x1) / 2, -0.05, (z0 + z1) / 2)), "metadata/surface": f'&"{surface}"'})
    S.node("Collision", "CollisionShape3D", body, {"shape": box_shape((x1 - x0, 0.1, z1 - z0))})
    if ceiling:
        top = S.node(f"{name}CeilBody", "StaticBody3D", STATIC, {"transform": tf(((x0 + x1) / 2, ch + 0.05, (z0 + z1) / 2))})
        S.node("Collision", "CollisionShape3D", top, {"shape": box_shape((x1 - x0, 0.1, z1 - z0))})


floor("Lobby", -8, 8, 20, 34, FLOOR)
floor("Corr", -2, 2, -22, 20, FLOOR, tile=4.0)
floor("Lab", -12, -2, 9, 20, FLOOR)
floor("Office", -12, -2, -1, 9, FLOOR)
floor("Lounge", -12, -2, -12, -1, FLOOR)
floor("Hall", 2, 26, -38, -8, HALL_FLOOR, surface="concrete", tile=6.0)
floor("Anna", 26, 36, -38, -24, FLOOR)
floor("Ward", 26, 36, -50, -38, (AR["floor_m"], AR["floor_m"]))
floor("ChaseA", 36, 58, -46, -42, FLOOR, tile=4.0)
floor("ChaseB", 54, 58, -76, -46, FLOOR, tile=4.0)
floor("ChaseC", 40, 58, -80, -76, FLOOR, tile=4.0)
floor("Lock", 30, 40, -84, -72, HALL_FLOOR, surface="metal")
reverb_zone(PROPS, "HallEcho", (14, 1.6, -23), (24, 3.2, 30), room_size=0.75, wet=0.22)
reverb_zone(PROPS, "CoreEcho", (21, 4.0, -78), (18, 8.0, 24), room_size=0.92, wet=0.3, damping=0.35)
reverb_zone(PROPS, "CorridorEcho", (0, 1.6, -1), (4, 3.2, 42), room_size=0.55, wet=0.16)
floor("Core", 12, 30, -90, -66, HALL_FLOOR, surface="metal", tile=6.0, ceil_h=8.0)

# ================================================================================================
# Стены
# ================================================================================================
WALLS = S.node("Walls", "Node3D", STATIC)
_wall_x, _wall_z = wall_x, wall_z


WALL_CHUNK = 8.0  # В Compatibility на одну поверхность действует не больше 8 ламп: длинные стены режем.


def _chunks(lo, hi, openings):
    """Делит отрезок [lo, hi] на куски не длиннее WALL_CHUNK, не разрезая проёмы."""
    cuts, cur = [lo], lo
    while hi - cur > WALL_CHUNK:
        cut = cur + WALL_CHUNK
        for a, b, _yb, _yt in openings:
            if a - 0.05 <= cut <= b + 0.05:
                cut = b + 0.3
        if cut >= hi - 0.5:
            break
        cuts.append(cut)
        cur = cut
    cuts.append(hi)
    for a, b in zip(cuts, cuts[1:]):
        yield a, b, [o for o in openings if a <= o[0] and o[1] <= b]


def wall_x(parent, z0, z1, x0, x1, openings=(), reality=WALL):  # noqa: F811
    for a, b, ops in _chunks(x0, x1, list(openings)):
        _wall_x(parent, z0, z1, a, b, ops, reality)


def wall_z(parent, x0, x1, z0, z1, openings=(), reality=WALL):  # noqa: F811
    for a, b, ops in _chunks(z0, z1, list(openings)):
        _wall_z(parent, x0, x1, a, b, ops, reality)


# Вестибюль.
wall_x(WALLS, 34.0, 34.2, -8.2, 8.2, [door_gap(0.0, 1.0)])                     # южная (дверь на лестницу)
wall_z(WALLS, -8.2, -8.0, 20.0, 34.2)
wall_z(WALLS, 8.0, 8.2, 20.0, 34.2)
wall_x(WALLS, 19.8, 20.0, -12.2, 8.2, [(-1.5, 1.5, 0.0, 2.6)])                  # к коридору
# Коридор и западные комнаты.
wall_z(WALLS, -2.2, -2.0, -22.2, 19.8, [door_gap(14.5), door_gap(4.0), door_gap(-6.0)])
wall_z(WALLS, 2.0, 2.2, -38.2, 19.8, [door_gap(-16.0, 1.0)])
wall_x(WALLS, -22.2, -22.0, -2.2, 2.0)
wall_z(WALLS, -12.2, -12.0, -12.2, 19.8)
wall_x(WALLS, 8.9, 9.1, -12.0, -2.2)
wall_x(WALLS, -1.1, -0.9, -12.0, -2.2)
wall_x(WALLS, -12.2, -12.0, -12.0, -2.2)
# Серверный зал, кабинет Анны, палата.
wall_x(WALLS, -8.0, -7.8, 2.2, 26.2)
wall_x(WALLS, -38.2, -38.0, 2.2, 36.2, [door_gap(31.0)])
wall_z(WALLS, 26.0, 26.2, -38.0, -8.0, [door_gap(-30.0)])
wall_x(WALLS, -24.0, -23.8, 26.2, 36.2)
wall_z(WALLS, 36.0, 36.2, -38.0, -23.8)
wall_z(WALLS, 25.8, 26.0, -50.2, -38.2, reality=WARD)
wall_z(WALLS, 36.0, 36.2, -50.0, -38.2, [door_gap(-44.0)], reality=WARD)
wall_x(WALLS, -50.2, -50.0, 25.8, 36.2, reality=WARD)
# Коридор погони.
wall_x(WALLS, -46.2, -46.0, 36.2, 54.0)
wall_x(WALLS, -42.0, -41.8, 36.2, 58.2)
wall_z(WALLS, 53.8, 54.0, -76.0, -46.2)
wall_z(WALLS, 58.0, 58.2, -80.2, -41.8)
wall_x(WALLS, -76.2, -76.0, 40.2, 53.8)
wall_x(WALLS, -80.2, -80.0, 40.2, 58.0)
# Шлюз.
wall_z(WALLS, 40.0, 40.2, -84.2, -71.8, [door_gap(-78.0)])
wall_x(WALLS, -72.2, -72.0, 30.0, 40.0)
wall_x(WALLS, -84.2, -84.0, 30.0, 40.0)
# Зал ядра (8 м); его восточная стена — западная стена шлюза.
set_height(8.0)
wall_z(WALLS, 29.8, 30.0, -90.2, -65.8, [door_gap(-78.0)])
wall_z(WALLS, 11.8, 12.0, -90.2, -65.8)
wall_x(WALLS, -66.0, -65.8, 11.8, 30.0)
wall_x(WALLS, -90.2, -90.0, 11.8, 30.0)
set_height(3.2)
# Над шлюзом зал ядра выше — над дверью стена до 8 м уже построена; потолок шлюза — свой.

# Цветная полоса-плинтус вдоль коридоров (красная в настоящем, голубая в воспоминании).
def _stripe_runs(x, z0, z1, doors, half=0.6):
    """Полоса вдоль стены x от z0 до z1 с разрывами в дверных проёмах."""
    cur, out = z0, []
    for dz in sorted(doors):
        out.append(((x, 0.15, (cur + dz - half) / 2), (0.02, 0.3, dz - half - cur)))
        cur = dz + half
    out.append(((x, 0.15, (cur + z1) / 2), (0.02, 0.3, z1 - cur)))
    return out


for k, (c, s) in enumerate(_stripe_runs(-1.99, -22.0, 20.0, (-6.0, 4.0, 14.5)) +
                           _stripe_runs(1.99, -22.0, 20.0, (-16.0,)) + [
                            ((45, 0.15, -45.99), (18, 0.3, 0.02)), ((47, 0.15, -42.01), (22, 0.3, 0.02)),
                            ((54.01, 0.15, -61), (0.02, 0.3, 30)), ((57.99, 0.15, -61), (0.02, 0.3, 38)),
                            ((47, 0.15, -76.21), (14, 0.3, 0.02)), ((49, 0.15, -79.99), (18, 0.3, 0.02))]):
    mesh(STATIC, f"Stripe{k}", c, s, STRIPE[0], reality=STRIPE)
# Трубы под потолком коридоров: круглые, на хомутах, на поворотах — колено; концы уходят в стены.
PIPE_BRACKET = mat("ar_pipe_bracket", (0.2, 0.21, 0.22), 0.5, metal=0.7)


def pipe_run(name, a, b, radius, y):
    """Труба вдоль оси X или Z от точки a до b (x, z) на высоте y, с хомутами каждые 2 м."""
    along_x = abs(a[1] - b[1]) < 0.001
    ln = abs(b[0] - a[0]) if along_x else abs(b[1] - a[1])
    c = ((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2)
    S.node(name, "MeshInstance3D", STATIC, {
        "transform": tf(c, 90 if along_x else 0, 90),
        "mesh": S.sub("CylinderMesh", {"top_radius": f(radius), "bottom_radius": f(radius), "height": f(ln),
                                       "radial_segments": "12", "rings": "1", "material": AR["pipe"]},
                      key=("pipe", radius, round(ln, 3)))})
    for i in range(int(ln / 2.0) + 1):
        t = min(ln, 0.6 + i * 2.0)
        if t > ln - 0.3:
            break
        px = a[0] + (b[0] - a[0]) * t / ln
        pz = a[1] + (b[1] - a[1]) * t / ln
        mesh(STATIC, f"{name}Clamp{i}", (px, y, pz), (0.05, radius * 2 + 0.03, radius * 2 + 0.03) if along_x
             else (radius * 2 + 0.03, radius * 2 + 0.03, 0.05), PIPE_BRACKET)
        mesh(STATIC, f"{name}Hanger{i}", (px, (y + 3.2) / 2 + radius / 2, pz), (0.025, 3.2 - y - radius, 0.025),
             PIPE_BRACKET)


def pipe_elbow(name, x, y, z, radius):
    S.node(name, "MeshInstance3D", STATIC, {"transform": tf((x, y, z)), "mesh": S.sub(
        "SphereMesh", {"radius": f(radius * 1.25), "height": f(radius * 2.5), "radial_segments": "12", "rings": "6",
                       "material": AR["pipe"]}, key=("elbow", radius))})


pipe_run("PipeCorrA", (-1.6, 19.8), (-1.6, -22.0), 0.07, 2.92)
pipe_run("PipeCorrB", (-1.3, 19.8), (-1.3, -22.0), 0.04, 3.0)
pipe_run("PipeChaseA", (36.2, -45.6), (57.6, -45.6), 0.07, 2.92)
pipe_run("PipeChaseB", (57.6, -45.6), (57.6, -79.6), 0.07, 2.92)
pipe_run("PipeChaseC", (57.6, -79.6), (40.2, -79.6), 0.07, 2.92)
pipe_elbow("PipeElbow0", 57.6, 2.92, -45.6, 0.07)
pipe_elbow("PipeElbow1", 57.6, 2.92, -79.6, 0.07)

# ================================================================================================
# Свет
# ================================================================================================
LIGHT_N = [0]


def light(pos, r_col, r_en, m_col, m_en, rng=8.0, shadow=False, flicker=False, parent=LIGHTS, lamp=True,
          lamp_yaw=0.0):
    LIGHT_N[0] += 1
    n = LIGHT_N[0]
    props = {"transform": tf(pos), "omni_range": f(rng), "omni_attenuation": "1.2",
             "light_color": color(*r_col), "light_energy": f(r_en),
             # Дальние лампы гаснут: меньше света на кадр (лимит Compatibility) и выше FPS.
             "distance_fade_enabled": "true", "distance_fade_begin": "22.0", "distance_fade_shadow": "14.0",
             "distance_fade_length": "6.0"}
    if shadow:
        props.update({"shadow_enabled": "true", "shadow_bias": "0.06", "shadow_normal_bias": "1.2",
                      "shadow_blur": "1.0"})
    if flicker:
        props.update({"script": FLICKER, "buzz": SND("sfx/flicker_buzz.wav"), "min_gap": "2.0", "max_gap": "7.0"})
    else:
        props.update({"script": R_LIGHT, "reality_color": color(*r_col), "reality_energy": f(r_en),
                      "memory_color": color(*m_col), "memory_energy": f(m_en * 0.8)})
    path = S.node(f"Light{n}", "OmniLight3D", parent, props)
    if lamp:
        S.node(f"Lamp{n}", None, PROPS, {"transform": tf((pos[0], level_kit.H, pos[2]), lamp_yaw)},
               instance=MODEL("ar_ceiling_lamp"))
    return path


# Вода — полупрозрачная плёнка с бликами (mat() пишет непрозрачные материалы).
_water = os.path.join(level_kit.MAT_DIR, "ar_water.tres")
with open(_water, encoding="utf-8") as _fh:
    _txt = _fh.read()
if "transparency" not in _txt:
    with open(_water, "w", encoding="utf-8") as _fh:
        _fh.write(_txt.replace('resource_name = "ar_water"', 'resource_name = "ar_water"\ntransparency = 1'))
RED, WHITE, COLD = (1.0, 0.16, 0.1), (0.95, 0.97, 1.0), (0.7, 0.8, 1.0)
EMERGENCY = []
# Вестибюль.
light((0, 2.9, 30), COLD, 1.3, WHITE, 1.3, 11, shadow=True)
light((-4.5, 2.9, 24.5), RED, 1.9, WHITE, 1.1, 9)
light((4.5, 2.9, 24.5), COLD, 1.1, WHITE, 1.1, 9, flicker=True)
# Коридор.
for z in (16, 8, 0, -8, -16):
    EMERGENCY.append(light((0, 2.95, z), RED, 2.3, WHITE, 1.05, 8.5, lamp_yaw=90))
# Комнаты.
light((-7, 2.9, 14.5), COLD, 1.1, WHITE, 1.2, 10, shadow=True)
light((-7, 2.9, 4), RED, 1.7, (1.0, 0.95, 0.85), 1.15, 10)
light((-7, 2.9, -6.5), COLD, 1.0, (1.0, 0.9, 0.75), 1.3, 10, flicker=True)
# Серверный зал: красный полумрак, контровой свет по проходам.
HALL_LIGHTS = []
for x in (6, 14.5, 22):
    for z in (-10.5, -23, -36):
        HALL_LIGHTS.append(light((x, 2.95, z), RED, 1.4, WHITE, 0.95, 9, lamp_yaw=0))
light((14.5, 2.95, -16), COLD, 0.6, WHITE, 1.0, 9, shadow=True, flicker=True)
light((14.5, 2.95, -30), COLD, 0.5, WHITE, 1.0, 9, flicker=True)
# Кабинет Анны, палата.
light((31, 2.9, -31), (1.0, 0.85, 0.6), 1.4, (1.0, 0.95, 0.85), 1.15, 11, shadow=True)
light((31, 2.9, -44), (0.75, 0.8, 0.95), 1.3, (1.0, 0.92, 0.9), 1.2, 11, shadow=True)
# Коридор погони.
CHASE_LIGHTS = []
for p in ((41, 2.95, -44), (48, 2.95, -44), (56, 2.95, -50), (56, 2.95, -60), (56, 2.95, -70), (51, 2.95, -78),
          (44, 2.95, -78)):
    CHASE_LIGHTS.append(light(p, RED, 2.1, WHITE, 1.0, 8.5, lamp_yaw=90 if p[0] < 54.5 or p[2] < -75 else 0))
light((35, 2.9, -78), COLD, 1.3, WHITE, 1.0, 10, shadow=True)
# Ядро — свой холодно-голубой свет снизу и сверху (без ламп).
light((20, 2.0, -78), (0.4, 0.8, 1.0), 4.0, (0.6, 0.9, 1.0), 4.0, 16, shadow=True, lamp=False)
light((20, 6.5, -78), (0.35, 0.7, 1.0), 2.0, (0.6, 0.9, 1.0), 2.5, 14, lamp=False)

# ================================================================================================
# Двери
# ================================================================================================
S.node("StairDoor", None, DOORS, {"transform": tf((0.0 - 0.48, 0, 34.1), 90), "door_id": '&"ar_stair_door"',
                                  "locked": "true", "locked_dialogue": DQ["stairs"]}, instance=DOOR)
for name, z, did in (("LabDoor", 14.5, "ar_lab_door"), ("OfficeDoor2", 4.0, "ar_office_door"),
                     ("LoungeDoor", -6.0, "ar_lounge_door")):
    S.node(name, None, DOORS, {"transform": tf((-2.1, 0, z - 0.48)), "door_id": f'&"{did}"'}, instance=DOOR)
S.node("VaultDoor", None, DOORS, {"transform": tf((2.1, 0, -16.0 - 0.48)), "door_id": '&"ar_vault_door"',
                                  "locked": "true", "locked_dialogue": DQ["vault_locked"]}, instance=DOOR)
S.node("AnnaDoor", None, DOORS, {"transform": tf((26.1, 0, -30.0 - 0.48)), "door_id": '&"ar_anna_door"',
                                 "locked": "true", "locked_dialogue": DQ["office_locked"]}, instance=DOOR)
S.node("WardDoor", None, DOORS, {"transform": tf((31.0 - 0.48, 0, -38.1), 90), "door_id": '&"ar_ward_door"',
                                 "locked": "true", "locked_dialogue": DQ["ward_locked"]}, instance=DOOR)
S.node("WardExitDoor", None, DOORS, {"transform": tf((36.1, 0, -44.0 - 0.48)), "door_id": '&"ar_ward_exit"',
                                     "locked": "true", "locked_dialogue": DQ["exit_locked"]}, instance=DOOR)
S.node("LockDoor", None, DOORS, {"transform": tf((40.1, 0, -78.0 - 0.48)), "door_id": '&"ar_lock_door"'},
       instance=DOOR)
S.node("CoreDoor", None, DOORS, {"transform": tf((29.9, 0, -78.0 - 0.48)), "door_id": '&"ar_core_door"',
                                 "locked": "true", "locked_dialogue": DQ["core_inactive"]}, instance=DOOR)
# Таблички у дверей.
for name, img, pos, yaw in (("SignLab", "ar_sign_lab.png", (-1.99, 2.45, 14.5), 90),
                            ("SignOffice", "ar_sign_office.png", (-1.99, 2.45, 4.0), 90),
                            ("SignLounge", "ar_sign_lounge.png", (-1.99, 2.45, -6.0), 90),
                            ("SignVault", "ar_sign_vault.png", (1.99, 2.45, -16.0), -90),
                            ("SignAnna", "ar_sign_anna.png", (25.99, 2.45, -30.0), -90),
                            ("SignWard", "ar_sign_ward.png", (31.0, 2.45, -37.99), 0),
                            ("SignCore", "ar_sign_core.png", (30.01, 2.45, -78.0), 90)):
    picture(PROPS, name, pos, (1.1, 0.275), img, yaw=yaw, emission=0.25)

# ================================================================================================
# Вестибюль: ресепшен, пропуск (в воспоминании), турникет
# ================================================================================================
picture(PROPS, "Logo", (0, 2.9, 20.01), (2.4, 0.6), "ar_logo.png", emission=0.6)
examine_zone(".", "LogoLook", (0, 2.9, 20.15), (2.4, 0.6, 0.1), DQ["logo"], "Прочитать")
examinable(REAL, "Reception", (-4.5, 0, 25.5), [((0, 0.6, 0), (2.5, 1.2, 0.75), None)], DQ["desk"],
           "Осмотреть стойку", model="reception_desk")
examinable(MEM, "ReceptionM", (-4.5, 0, 25.5), [((0, 0.6, 0), (2.5, 1.2, 0.75), None)], DQ["desk_m"],
           "Осмотреть стойку", model="reception_desk")
badge = S.node("Badge", None, MEM, {"transform": tf((-4.2, 1.16, 25.6), 20), "item_flag": '&"archive_pass"',
                                     "display_name": '"пропуск"', "pickup_dialogue": DQ["badge"]}, instance=PICKUP)
S.node("Model", None, badge, {"transform": tf((0, -0.02, 0))}, instance=MODEL("ar_badge"))
prop(PROPS, "ReceptionChair", (-4.5, 0, 24.6), [((0, 0.5, 0), (0.6, 1.0, 0.6), None)], yaw=0,
     model="ar_office_chair")
# Стеклянная перегородка с турникетом (z = 23).
for k, (x0, x1) in enumerate(((-8.0, -1.0), (1.0, 8.0))):
    solid(STATIC, f"Partition{k}", ((x0 + x1) / 2, 1.2, 23.0), (x1 - x0, 2.4, 0.04), AR["partition"])
    mesh(STATIC, f"PartitionTop{k}", ((x0 + x1) / 2, 2.42, 23.0), (x1 - x0, 0.05, 0.08), AR["lab_metal"])
    mesh(STATIC, f"PartitionBase{k}", ((x0 + x1) / 2, 0.04, 23.0), (x1 - x0, 0.08, 0.08), AR["lab_metal"])
turn = prop(PROPS, "Turnstile", (-0.85, 0, 23.0), [((0, 0.5, 0), (0.32, 1.0, 0.92), None)], yaw=0,
            script=FLAG_ACTION, model="ar_turnstile", extra={
                "prompt": '"Осмотреть турникет"', "action_prompt": '"Приложить пропуск"',
                "required_flags": 'Array[StringName]([&"archive_pass"])', "set_flag": '&"archive_turnstile_open"',
                "sound": SND("sfx/memory_pickup.wav"), "missing_dialogue": DQ["turnstile_need"],
                "done_dialogue": DQ["turnstile_done"], "after_dialogue": DQ["turnstile_after"]})
solid(STATIC, "TurnstileR", (0.85, 0.5, 23.0), (0.3, 1.0, 0.9), AR["lab_metal"])
mesh(STATIC, "TurnstileRTop", (0.85, 1.01, 23.0), (0.34, 0.04, 0.94), AR["rack_black"])
gate = flag_group(".", "TurnstileGate", "archive_turnstile_open", when_set=False)
gb = S.node("Barrier", "StaticBody3D", gate, {"transform": tf((0.0, 1.2, 23.0))})
S.node("Collision", "CollisionShape3D", gb, {"shape": box_shape((1.4, 2.4, 0.3))})
# Скамьи, кадки, сотрудники (в воспоминании).
# Скамья 4 м вдоль стены (длина по Z при yaw 0).
for k, (x, z) in enumerate(((7.4, 25.5), (7.4, 30.0), (-7.4, 29.5))):
    prop(PROPS, f"Bench{k}", (x, 0, z), [((0, 0.25, 0), (0.4, 0.5, 4.0), None)], yaw=0, model="school_bench")
for k, (x, z) in enumerate(((-7.3, 21.0), (7.3, 21.0), (-7.3, 33.3), (7.3, 33.3))):
    prop(PROPS, f"Planter{k}", (x, 0, z), [((0, 0.6, 0), (1.4, 1.2, 1.4), None)], model="sq_planter")
for k, (x, z, yaw, mdl) in enumerate(((-3.0, 26.6, 180, "ar_staff"), (2.6, 29.0, 210, "ar_staff_walk"),
                                      (4.8, 21.8, 20, "ar_staff"))):
    examinable(MEM, f"StaffL{k}", (x, 0, z), [((0, 0.9, 0), (0.55, 1.8, 0.45), None)], DQ["staff"],
               "Посмотреть", yaw=yaw, model=mdl)
# Вода на полу (в настоящем).
for k, (x, z, r) in enumerate(((3.5, 30.5, 1.8), (-5.0, 32.0, 1.2), (0.8, 6.0, 1.1), (-0.6, -12.0, 1.5),
                               (12.0, -15.0, 2.0), (20.0, -34.0, 1.6))):
    S.node(f"Water{k}", "MeshInstance3D", REAL, {
        "transform": tf((x, 0.006, z), RNG.uniform(0, 180)),
        "mesh": S.sub("CylinderMesh", {"material": AR["water"], "top_radius": f(r), "bottom_radius": f(r * 0.9),
                                       "height": "0.006", "radial_segments": "20"}, key=("water", r))})
examine_zone(REAL, "WaterLook", (3.5, 0.1, 30.5), (2.4, 0.2, 2.4), DQ["water"], "Осмотреть")

# ================================================================================================
# Лаборатория записи (каб. 1): пульт, учебная капсула, свечи (в воспоминании)
# ================================================================================================
area(".", "LabEnter", (-3.0, 1.0, 14.5), (1.2, 2.0, 1.4), DLG_TRIGGER, {"dialogue": DQ["lab"],
                                                                        "played_flag": '&"ar_lab_entered"'})
examinable(PROPS, "Console", (-7.0, 0, 18.6), [((0, 0.7, -0.1), (2.2, 1.4, 0.8), None)], DQ["console"],
           "Осмотреть пульт", yaw=180, model="ar_console")
examinable(PROPS, "LabCapsule", (-9.8, 0, 12.0), [((0, 1.0, 0), (1.1, 2.0, 1.1), None)], DQ["capsule_deco"],
           "Осмотреть капсулу", model="ar_capsule")
prop(PROPS, "LabChair", (-7.0, 0, 17.4), [((0, 0.5, 0), (0.6, 1.0, 0.6), None)], yaw=200, model="ar_office_chair")
prop(PROPS, "LabCabinet", (-11.6, 0, 18.5), [((0, 0.65, 0), (0.65, 1.3, 0.5), None)], yaw=90,
     model="ar_file_cabinet")
prop(PROPS, "LabDesk", (-6.5, 0, 9.55), [((0, 0.4, 0), (1.6, 0.8, 0.8), None)], yaw=0, model="ar_lab_desk")
examinable(MEM, "StaffLab", (-8.3, 0, 16.6), [((0, 0.9, 0), (0.55, 1.8, 0.45), None)], DQ["staff"], "Посмотреть",
           yaw=20, model="ar_staff")
cand = S.node("Candles", None, MEM, {"transform": tf((-6.4, 0.95, 18.45), 15), "item_flag": '&"archive_candles"',
                                      "display_name": '"свечи"', "pickup_dialogue": DQ["candles"]}, instance=PICKUP)
S.node("Model", None, cand, instance=MODEL("ar_candles"))

# ================================================================================================
# Кабинет Элиаса (каб. 2): стол с фото, подарок (в воспоминании)
# ================================================================================================
area(".", "OfficeEnter", (-3.0, 1.0, 4.0), (1.2, 2.0, 1.4), DLG_TRIGGER, {"dialogue": DQ["office"],
                                                                          "played_flag": '&"ar_office_entered"'})
desk = examinable(PROPS, "EliasDesk", (-8.5, 0, 4.0), [((0, 0.4, 0), (1.6, 0.8, 0.8), None)], DQ["office_desk"],
                  "Осмотреть стол", yaw=-90, model="ar_lab_desk")
picture(PROPS, "EliasPhoto", (-8.7, 0.9, 3.35), (0.2, 0.14), "family_photo_restored.jpg", yaw=-60, pitch=-12)
prop(PROPS, "EliasChair", (-9.4, 0, 4.0), [((0, 0.5, 0), (0.6, 1.0, 0.6), None)], yaw=90, model="ar_office_chair")
for k, z in enumerate((7.8, 7.0)):
    prop(PROPS, f"OfficeCab{k}", (-11.6, 0, z), [((0, 0.65, 0), (0.65, 1.3, 0.5), None)], yaw=90,
         model="ar_file_cabinet")
prop(PROPS, "OfficeShelf", (-11.3, 0, 0.4), [((0, 1.0, 0), (0.6, 2.0, 1.4), None)], model="archive_shelf")
gift = S.node("Gift", None, MEM, {"transform": tf((-8.2, 0.785, 4.45), -20), "item_flag": '&"archive_gift"',
                                   "display_name": '"подарок"', "pickup_dialogue": DQ["gift"]}, instance=PICKUP)
S.node("Model", None, gift, instance=MODEL("ar_gift"))

# ================================================================================================
# Комната отдыха (каб. 3): праздничный стол «День рождения», открытка (в воспоминании)
# ================================================================================================
area(".", "LoungeEnter", (-3.0, 1.0, -6.0), (1.2, 2.0, 1.4), DLG_TRIGGER, {"dialogue": DQ["lounge"],
                                                                           "played_flag": '&"ar_lounge_entered"'})
table = prop(PROPS, "BirthdayTable", (-7.5, 0, -6.5), [((0, 0.38, 0), (1.2, 0.76, 0.9), None)],
             script=FLAG_ACTION, model="kitchen_table", extra={
                 "prompt": '"Осмотреть стол"', "action_prompt": '"Накрыть праздничный стол"',
                 "required_flags": 'Array[StringName]([&"archive_candles", &"archive_gift", &"archive_card"])',
                 "required_state": "1", "set_flag": '&"archive_birthday_done"',
                 "sound": SND("sfx/music_box.wav"), "sound_volume_db": "-8.0",
                 "wrong_state_dialogue": DQ["table_wrong"], "missing_dialogue": DQ["table_missing"],
                 "done_dialogue": DQ["table_done"], "after_dialogue": DQ["table_after"]})
for k, (x, z, yaw) in enumerate(((-8.5, -6.5, 90), (-6.5, -6.5, -90), (-7.5, -7.6, 0))):
    prop(PROPS, f"LoungeChair{k}", (x, 0, z), [((0, 0.45, 0), (0.45, 0.9, 0.45), None)], yaw=yaw, model="chair")
prop(PROPS, "Fridge", (-11.6, 0, -2.0), [((0, 0.9, 0), (0.7, 1.8, 0.7), None)], yaw=180, model="fridge",
     script=EXAMINE, extra={"prompt": '"Осмотреть"', "dialogue": DQ["fridge"]})
party = flag_group(MEM, "BirthdayDone", "archive_birthday_done")
S.node("Cake", None, party, {"transform": tf((-7.5, 0.76, -6.5))}, instance=MODEL("ar_cake"))
S.node("GiftOnTable", None, party, {"transform": tf((-7.0, 0.76, -6.25), 30)}, instance=MODEL("ar_gift"))
picture(party, "CardOnTable", (-7.95, 0.765, -6.25), (0.18, 0.12), "ar_birthday_card.png", yaw=-15, pitch=-90)
S.node("BirthdayMemory", None, party, {"transform": tf((-7.5, 1.25, -6.5)), "memory": MEM_BDAY}, instance=FRAGMENT)
S.node("CakeLight", "OmniLight3D", party, {"transform": tf((-7.5, 1.1, -6.5)), "light_color": color(1.0, 0.75, 0.4),
                                           "light_energy": "1.2", "omni_range": "4.0"})
# Праздник пробивается сквозь стены (в воспоминании): шары, гирлянда, надпись, открытка на доске.
party = S.node("PartyDeco", "Node3D", MEM)
for k, (x, z) in enumerate(((-11.4, -11.4), (-11.4, -1.6), (-2.7, -11.4))):
    S.node(f"Balloons{k}", None, party, {"transform": tf((x, 0, z), k * 60)}, instance=MODEL("ar_balloons"))
label(party, "Banner", (-7.0, 2.6, -11.95), "С ДНЁМ РОЖДЕНИЯ, ЛИНА!", size=72, rgb=(0.95, 0.35, 0.4), pixel=0.004)
# Гирлянда: флажки висят на шнуре, натянутом между боковыми стенами.
CORD_Y, CORD_Z = 2.92, -11.88
mesh(party, "GarlandCord", (-7.0, CORD_Y, CORD_Z), (9.96, 0.012, 0.012), AR["rack_black"])
for k in range(9):
    x = -10.8 + k * 0.95
    S.node(f"Flag{k}", "MeshInstance3D", party, {
        "transform": tf((x, CORD_Y - 0.175, CORD_Z - 0.01), 0, 180),
        "mesh": S.sub("PrismMesh", {"material": [AR["balloon_red"], AR["balloon_blue"], AR["balloon_yellow"]][k % 3],
                                    "size": "Vector3(0.3, 0.35, 0.01)"}, key=("flag", k % 3))})
mesh(MEM, "NoticeBoard", (-11.97, 1.6, -4.0), (0.03, 0.9, 1.2), M["wood_light"])
card = S.node("Card", None, MEM, {"transform": tf((-11.93, 1.6, -4.0)), "item_flag": '&"archive_card"',
                                   "display_name": '"открытку"', "pickup_dialogue": DQ["card"]}, instance=PICKUP)
picture(card, "Pic", (0.0, 0, 0), (0.36, 0.24), "ar_birthday_card.png", yaw=90)

# ================================================================================================
# Наполнение: лаборатория, кабинет Элиаса, комната отдыха, коридор (жилые, обжитые помещения)
# ================================================================================================
TOP = 0.78                                                     # высота столешницы ar_lab_desk
# --- Лаборатория записи: вторая капсула, стойки, кабели, рабочие столы с бумагами.
examinable(PROPS, "LabCapsule2", (-9.8, 0, 15.4), [((0, 1.0, 0), (1.1, 2.0, 1.1), None)], DQ["capsule_deco"],
           "Осмотреть капсулу", model="ar_capsule")
for k, z in enumerate((9.9, 11.0)):
    prop(PROPS, f"LabRack{k}", (-11.5, 0, z), [((0, 1.1, 0), (0.7, 2.2, 1.0), None)], yaw=90, model="ar_server_rack")
for k, (a, b) in enumerate((((-11.1, 10.4), (-10.3, 12.0)), ((-11.1, 11.0), (-10.3, 15.4)), ((-7.0, 18.2), (-9.4, 15.6)),
                            ((-7.0, 18.2), (-9.4, 12.4)))):
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    S.node(f"LabCable{k}", "MeshInstance3D", PROPS, {
        "transform": tf(((a[0] + b[0]) / 2, 0.012, (a[1] + b[1]) / 2), math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))),
        "mesh": box_mesh((0.035, 0.024, ln), AR["rack_black"])})
prop(PROPS, "LabDesk2", (-4.3, 0, 9.55), [((0, 0.4, 0), (1.6, 0.8, 0.8), None)], yaw=0, model="ar_lab_desk")
deco(PROPS, "LabRecorder", "portable_cassette_player", (-6.9, TOP, 9.6), yaw=10)
deco(PROPS, "LabBinder", "binder_notebook", (-6.2, TOP, 9.5), yaw=-15)
deco(PROPS, "LabLamp", "desk_lamp_arm_01", (-5.85, TOP, 9.75), yaw=200, scale=0.9)
deco(PROPS, "LabClip", "clipboard", (-4.6, TOP, 9.6), yaw=80)
deco(PROPS, "LabStationery", "stationery_supplies", (-3.85, TOP, 9.7), yaw=20)
deco(PROPS, "LabNotepads", "office_notepads", (-4.2, TOP, 9.45), yaw=-30)
prop(PROPS, "LabChair2", (-4.3, 0, 10.5), [((0, 0.5, 0), (0.6, 1.0, 0.6), None)], yaw=170, model="ar_office_chair")
prop(PROPS, "LabCart", (-4.0, 0, 12.6), [((0, 0.45, 0), (0.6, 0.9, 0.9), None)], yaw=90, model="ar_tray_cart")
picture(PROPS, "LabRules", (-4.6, 1.6, 19.98), (0.6, 0.8), "ar_core_rules.png", yaw=180)
picture(PROPS, "LabWarning", (-11.98, 1.7, 17.0), (0.5, 0.35), "ar_warning_core.png", yaw=90)
picture(PROPS, "LabLogo", (-11.98, 2.1, 13.2), (1.0, 0.5), "ar_logo.png", yaw=90)
potted_plant(PROPS, "LabPlant", (-2.6, 0, 19.4))
deco(REAL, "LabGlass", "trashbag", (-5.0, 0, 15.6), yaw=70, collide=(0.5, 0.5, 0.45))
S.node("LabDebris", None, REAL, {"transform": tf((-8.0, 0, 13.6), 40)}, instance=MODEL("ar_glass_shards"))
prop(REAL, "LabFallenChair", (-5.6, 0, 16.0), [], yaw=130, collide=False, model="chair_fallen")
for k, (x, z, yaw) in enumerate(((-6.8, 13.0, 20), (-5.9, 11.4, 140), (-8.6, 10.6, 75))):
    picture(REAL, f"LabPaper{k}", (x, 0.004, z), (0.21, 0.3), "ar_note_anna1.png", yaw=yaw, pitch=-90)

# --- Кабинет Элиаса: ковёр, книжные шкафы, диван у стены, мелочи на столе, дипломы, часы.
picture(PROPS, "OfficeRug", (-7.6, 0.006, 4.0), (3.2, 2.4), "rug_teacher.png", pitch=-90)
for k, x in enumerate((-6.3, -5.3)):
    prop(PROPS, f"OfficeBooks{k}", (x, 0, 8.75), [((0, 0.95, 0), (0.9, 1.9, 0.4), None)], model="bookshelf")
prop(PROPS, "OfficeSofa", (-6.2, 0, -0.5), [((0, 0.42, 0), (2.2, 0.84, 0.9), None)], yaw=180, model="sofa")
prop(PROPS, "OfficeTable", (-6.2, 0, 0.8), [((0, 0.2, 0), (1.0, 0.4, 0.5), None)], model="coffee_table")
deco(PROPS, "OfficeTea", "tea_set_01", (-6.0, 0.42, 0.8), yaw=-20, scale=0.6)
deco(PROPS, "OfficeLamp", "desk_lamp_arm_01", (-8.75, TOP, 4.65), yaw=140, scale=0.9)
deco(PROPS, "OfficeBinder", "binder_notebook", (-8.35, TOP, 3.55), yaw=95)
deco(PROPS, "OfficeGlasses", "round_spectacles", (-8.3, TOP, 3.95), yaw=30)
deco(PROPS, "OfficeStapler", "vintage_stapler", (-8.75, TOP, 3.7), yaw=-60)
prop(PROPS, "OfficeCoatRack", (-2.7, 0, 7.8), [((0, 0.9, 0), (0.5, 1.8, 0.5), None)], model="coat_rack")
potted_plant(PROPS, "OfficePlant", (-2.7, 0, -0.4))
potted_plant(PROPS, "OfficePlant2", (-11.4, 0, 8.5))
for k, (z, img) in enumerate(((5.6, "ar_diploma1.png"), (2.4, "ar_diploma2.png"))):
    picture(PROPS, f"OfficeDiploma{k}", (-11.98, 1.75, z), (0.42, 0.32), img, yaw=90)
deco(PROPS, "OfficeClock", "wall_clock", (-11.95, 2.35, 4.0), yaw=-90)
picture(PROPS, "OfficeFamily", (-6.5, 1.65, -0.98), (0.7, 0.48), "family_photo_restored.jpg")
deco(REAL, "OfficeBox", "cardboard_box_01", (-4.2, 0, 6.8), yaw=25, collide=(0.5, 0.4, 0.4))
for k, (x, z, yaw) in enumerate(((-7.2, 2.4, 30), (-4.8, 4.9, 160), (-9.9, 6.2, 80), (-5.6, 2.1, 110))):
    picture(REAL, f"OfficePaper{k}", (x, 0.004, z), (0.21, 0.3), "ar_note_anna2.png", yaw=yaw, pitch=-90)

# --- Комната отдыха: кухонный угол, диван и телевизор, кулер, растения.
prop(PROPS, "LoungeCounters", (-9.4, 0, -11.68), [((0, 0.45, 0), (0.6, 0.9, 3.4), None)], yaw=90,
     model="kitchen_counters")
deco(PROPS, "LoungeMicrowave", "vintage_microwave", (-10.6, 0.92, -11.7), yaw=0)
deco(PROPS, "LoungeKettle", "vintage_electric_kettle", (-9.5, 0.92, -11.75), yaw=30)
deco(PROPS, "LoungeTea", "tea_set_01", (-8.6, 0.92, -11.7), yaw=10, scale=0.6)
deco(PROPS, "LoungeApples", "food_apple_01", (-8.0, 0.92, -11.6), yaw=0)
prop(PROPS, "LoungeTv", (-11.7, 0, -9.0), [((0, 0.25, 0), (0.5, 0.5, 1.6), None)], model="tv_stand")
prop(PROPS, "LoungeSofa", (-2.55, 0, -9.0), [((0, 0.42, 0), (2.2, 0.84, 0.9), None)], yaw=90, model="sofa")
prop(PROPS, "LoungeTable", (-3.9, 0, -9.0), [((0, 0.2, 0), (1.0, 0.4, 0.5), None)], yaw=90, model="coffee_table")
deco(PROPS, "LoungeMugs", "russian_food_cans_01", (-3.9, 0.42, -9.2), yaw=40, scale=0.8)
for k, (x, z) in enumerate(((-2.7, -11.4), (-11.4, -3.2), (-2.7, -1.6))):
    potted_plant(PROPS, f"LoungePlant{k}", (x, 0, z))
prop(PROPS, "LoungeCoatRack", (-11.5, 0, -6.2), [((0, 0.9, 0), (0.5, 1.8, 0.5), None)], model="coat_rack")
deco(PROPS, "LoungeClock", "wall_clock", (-7.0, 2.25, -1.05), yaw=180)
deco(REAL, "LoungeTrash", "trashbag", (-5.0, 0, -11.4), yaw=20, collide=(0.5, 0.5, 0.45))
deco(REAL, "LoungeCans", "russian_food_cans_01", (-6.2, 0, -3.2), yaw=80)

# --- Коридор: скамьи, кадки, доски объявлений, часы, огнетушители и плакаты между дверями.
for k, z in enumerate((10.0, -3.0)):
    prop(PROPS, f"CorrBench{k}", (1.6, 0, z), [((0, 0.45, 0), (2.0, 0.9, 0.7), None)], yaw=-90, model="sq_bench")
for k, z in enumerate((18.6, 6.2, -9.4, -20.8)):
    potted_plant(PROPS, f"CorrPlant{k}", (1.55, 0, z))
for k, z in enumerate((9.2, -0.8)):
    mesh(PROPS, f"CorrBoard{k}", (-1.98, 1.6, z), (0.03, 0.9, 1.4), M["wood_light"])
    for j, (dz, dy, img) in enumerate(((-0.4, 0.15, "ar_note_anna1.png"), (0.05, 0.1, "ar_diploma1.png"),
                                       (0.45, 0.18, "ar_note_anna2.png"), (-0.15, -0.25, "ar_warning_glass.png"))):
        picture(PROPS, f"CorrNote{k}_{j}", (-1.96, 1.6 + dy, z + dz), (0.26, 0.32), img, yaw=90)
deco(PROPS, "CorrClock", "wall_clock", (1.95, 2.35, 3.5), yaw=90)
for k, z in enumerate((12.4, -12.6)):
    S.node(f"Extinguisher{k}", None, PROPS, {"transform": tf((-2.0, 0.0, z), 90)}, instance=MODEL("ar_extinguisher"))
for k, (z, img) in enumerate(((1.0, "ar_logo.png"), (-13.5, "ar_core_rules.png"))):
    picture(PROPS, f"CorrPoster{k}", (1.98, 1.7, z), (0.9, 0.6) if img == "ar_logo.png" else (0.5, 0.7), img, yaw=-90)

# ================================================================================================
# Коридор: кодовый замок хранилища
# ================================================================================================
kp = S.node("Keypad", "StaticBody3D", PROPS, {
    "transform": tf((1.97, 1.35, -14.95), -90), "script": FLAG_ACTION, "prompt": '"Осмотреть замок"',
    "action_prompt": '"Ввести код"', "required_flags": 'Array[StringName]([&"archive_birthday_done"])',
    "set_flag": '&"archive_vault_open"', "sound": SND("sfx/clock_mechanism.wav"), "sound_volume_db": "-6.0",
    "missing_dialogue": DQ["keypad_need"], "done_dialogue": DQ["keypad_done"], "after_dialogue": DQ["keypad_after"]})
S.node("Model", None, kp, instance=MODEL("ar_keypad"))
S.node("Collision", "CollisionShape3D", kp, {"shape": box_shape((0.3, 0.35, 0.12))})
picture(PROPS, "VaultScreen", (1.98, 1.75, -14.95), (0.32, 0.2), "ar_screen_vault.png", yaw=-90, emission=1.0)
picture(PROPS, "GlassWarning", (2.21, 1.6, -18.0), (0.4, 0.5), "ar_warning_glass.png", yaw=90, emission=0.15)

# ================================================================================================
# Серверный зал: стойки, капсулы, стекло, укрытия, скрытность
# ================================================================================================
HALL = S.node("Hall", "Node3D", PROPS)
ROWS = (-12.5, -19.5, -26.5, -33.5)
SEGMENTS = ((6.0, 10.0), (12.0, 17.0), (19.0, 24.0))
rack_n = 0
for z in ROWS:
    for x0, x1 in SEGMENTS:
        n = int(round((x1 - x0) / 0.82))
        step = (x1 - x0) / n
        for i in range(n):
            rack_n += 1
            prop(HALL, f"Rack{rack_n}", (x0 + (i + 0.5) * step, 0, z), [], collide=False, model="ar_server_rack")
        body = S.node(f"RackRow{rack_n}", "StaticBody3D", HALL, {"transform": tf(((x0 + x1) / 2, 1.1, z))})
        S.node("Collision", "CollisionShape3D", body, {"shape": box_shape((x1 - x0, 2.2, 1.1))})
examine_zone(".", "RackLook", (8.0, 1.2, -11.9), (4.0, 2.0, 0.1), DQ["rack"], "Осмотреть сервер")
# Капсулы с воспоминаниями о Лине: воспоминание висит у стекла.
for k, (x, z, mem, yaw) in enumerate(((21.5, -20.9, MEM_COAT, 180), (14.5, -24.7, MEM_SONG, 0),
                                      (11.0, -37.2, MEM_STARS, 0))):
    prop(HALL, f"Capsule{k}", (x, 0, z), [((0, 1.0, 0), (1.1, 2.0, 1.1), None)], yaw=yaw, model="ar_capsule")
    fwd = (math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))
    S.node(f"CapsuleMemory{k}", None, ".", {"transform": tf((x + fwd[0] * 0.85, 1.15, z + fwd[1] * 0.85)),
                                            "memory": mem}, instance=FRAGMENT)
    S.node(f"CapsuleGlow{k}", "OmniLight3D", HALL, {"transform": tf((x, 1.2, z)), "light_color": color(0.4, 0.85, 1.0),
                                                    "light_energy": "1.0", "omni_range": "3.5"})
# Битое стекло (зоны шума) и разбитые капсулы.
GLASS = [(11.0, -19.5, None), (18.0, -26.5, None), (8.0, -30.0, (8.0, -31.3)), (24.6, -15.6, (23.0, -14.4)),
         (20.5, -36.2, (21.5, -37.3)), (4.0, -26.5, (2.75, -24.0))]
for k, (x, z, capsule) in enumerate(GLASS):
    if capsule:
        cx, cz = capsule
        examinable(HALL, f"BrokenCapsule{k}", (cx, 0, cz), [((0, 1.0, 0), (1.1, 2.0, 1.1), None)],
                   DQ["capsule_broken"], "Осмотреть капсулу", model="ar_capsule_broken")
    S.node(f"Shards{k}", None, HALL, {"transform": tf((x, 0, z), k * 47)}, instance=MODEL("ar_glass_shards"))
    zone = S.node(f"GlassZone{k}", "Area3D", ".", {"transform": tf((x, 0.6, z)), "script": NOISE})
    S.node("Shape", "CollisionShape3D", zone, {"shape": S.sub("CylinderShape3D", {"radius": "1.15", "height": "1.2"},
                                                               key="glass_zone")})


def hiding_spot(name, pos, yaw, kind):
    """Укрытие: шкаф (locker) или стол (desk). ViewPoint смотрит наружу (по -Z узла маркера)."""
    if kind == "locker":
        body = S.node(name, "StaticBody3D", ".", {"transform": tf(pos, yaw), "script": HIDE,
                                                   "prompt": '"Спрятаться в шкаф"'})
        S.node("Collision", "CollisionShape3D", body, {"transform": tf((0, 1.02, 0)), "shape": box_shape((1.0, 2.05, 0.65))})
        S.node("Model", None, body, instance=MODEL("ar_locker_tall"))
        S.node("ViewPoint", "Marker3D", body, {"transform": tf((0, 1.6, 0.05), 180)})
        S.node("ExitPoint", "Marker3D", body, {"transform": tf((0, 0, 0.95))})
    else:
        body = S.node(name, "StaticBody3D", ".", {"transform": tf(pos, yaw), "script": HIDE,
                                                   "prompt": '"Спрятаться под стол"',
                                                   "enter_sound": SND("sfx/footstep_03.wav")})
        S.node("Collision", "CollisionShape3D", body, {"transform": tf((0, 0.4, 0)), "shape": box_shape((1.6, 0.8, 0.8))})
        S.node("Model", None, body, instance=MODEL("ar_lab_desk"))
        S.node("ViewPoint", "Marker3D", body, {"transform": tf((0.35, 0.45, 0.05), 180)})
        S.node("ExitPoint", "Marker3D", body, {"transform": tf((0.3, 0, 0.95))})
    return body


HALL_SPOTS = [hiding_spot("HideDesk0", (5.0, 0, -8.45), 180, "desk"),
              hiding_spot("HideDesk1", (14.5, 0, -37.55), 0, "desk"),
              hiding_spot("HideDesk2", (21.5, 0, -8.45), 180, "desk"),
              hiding_spot("HideLocker0", (25.62, 0, -11.0), -90, "locker"),
              hiding_spot("HideLocker1", (2.62, 0, -35.5), 90, "locker"),
              hiding_spot("HideLocker2", (25.62, 0, -33.0), -90, "locker")]
# Поднос: стоит на тележке у входа, падает, когда игрок проходит мимо (первый шум).
tray_up = S.node("TrayCart", None, HALL, {"transform": tf((6.2, 0, -17.9), 10)}, instance=MODEL("ar_tray_cart"))
tray_down = S.node("TrayFallen", None, HALL, {"transform": tf((6.4, 0, -17.2), 0)}, instance=MODEL("ar_tray_fallen"))
# Граф проходов для The Hollow: проходы между рядами (z) и поперечные (x).
NAV_NODE = S.node("HallNav", "Node3D", ".", {"script": NAV})
NX, NZ = (4.0, 11.0, 18.0, 25.0), (-10.0, -16.0, -23.0, -30.0, -36.0)
for i, x in enumerate(NX):
    for j, z in enumerate(NZ):
        links = []
        if i + 1 < len(NX):
            links.append(f"N{i + 1}_{j}")
        if j + 1 < len(NZ):
            links.append(f"N{i}_{j + 1}")
        S.node(f"N{i}_{j}", "Marker3D", NAV_NODE, {"transform": tf((x, 0, z)),
                                                   "metadata/links": "PackedStringArray(" + ", ".join(f'"{n}"' for n in links) + ")"})
ROUTE = S.node("HallRoute", "Node3D", ".")
for k, (x, z) in enumerate(((25, -30), (18, -30), (11, -30), (11, -23), (11, -16), (18, -16), (18, -23), (25, -23))):
    S.node(f"R{k}", "Marker3D", ROUTE, {"transform": tf((x, 0, z))})
S.node("HollowHall", None, ".", {"transform": tf((25, 0, -30))}, instance=HOLLOW)
st_start = area(".", "StealthStart", (3.6, 1.0, -16.0), (2.4, 2.0, 3.0), None, {})
st_end = area(".", "StealthEnd", (31.0, 1.0, -31.0), (9.0, 2.0, 12.0), None, {})
st_tray = area(".", "TrayTrigger", (7.6, 1.0, -16.0), (1.4, 2.0, 5.6), None, {})
for p in (st_start, st_end, st_tray):
    i_n = next(i for i, blk in enumerate(S.nodes) if blk.startswith(f'[node name="{p}"'))
    S.nodes[i_n] = S.nodes[i_n].replace("\nscript = None", "")
S.node("Stealth", "Node3D", ".", {
    "script": STEALTH, "required_flag": '&"archive_vault_open"', "start_area": 'NodePath("../StealthStart")',
    "end_area": 'NodePath("../StealthEnd")', "hollow": 'NodePath("../HollowHall")', "route": 'NodePath("../HallRoute")',
    "nav": 'NodePath("../HallNav")', "tray_area": 'NodePath("../TrayTrigger")',
    "tray_upright": 'NodePath("../Props/Hall/TrayCart")', "tray_fallen": 'NodePath("../Props/Hall/TrayFallen")',
    "start_dialogue": DQ["stealth_start"], "tray_dialogue": DQ["tray"], "end_dialogue": DQ["stealth_end"]},
    node_paths=["start_area", "end_area", "hollow", "route", "nav", "tray_area", "tray_upright", "tray_fallen"])

# ================================================================================================
# Кабинет Анны Вайс: записки, доска, магнитофон
# ================================================================================================
area(".", "AnnaEnter", (27.2, 1.0, -30.0), (1.2, 2.0, 1.4), DLG_TRIGGER, {"dialogue": DQ["anna_office"],
                                                                          "played_flag": '&"ar_anna_entered"'})
prop(PROPS, "AnnaDesk", (31.0, 0, -26.5), [((0, 0.4, 0), (1.6, 0.8, 0.8), None)], yaw=0, model="ar_lab_desk")
prop(PROPS, "AnnaChair", (31.0, 0, -25.6), [((0, 0.5, 0), (0.6, 1.0, 0.6), None)], yaw=180, model="ar_office_chair")
rec = S.node("Recorder", "StaticBody3D", PROPS, {
    "transform": tf((30.5, 0.775, -26.65), -10), "script": FLAG_ACTION, "prompt": '"Включить запись"',
    "set_flag": '&"archive_anna_heard"', "sound": SND("sfx/radio_static.wav"), "sound_volume_db": "-12.0",
    "done_dialogue": DQ["recorder"], "after_dialogue": DQ["recorder_after"]})
S.node("Model", None, rec, instance=MODEL("ar_recorder"))
S.node("Collision", "CollisionShape3D", rec, {"transform": tf((0, 0.1, 0)), "shape": box_shape((0.5, 0.22, 0.4))})
for k, (img, pos, yaw, dlg) in enumerate((("ar_note_anna1.png", (30.55, 0.78, -26.3), 200, "note1"),
                                          ("ar_note_anna2.png", (31.62, 0.781, -26.72), 160, "note2"))):
    picture(PROPS, f"AnnaNote{k}", pos, (0.21, 0.29), img, yaw=yaw, pitch=-90)
    examine_zone(".", f"AnnaNoteLook{k}", (pos[0], 0.83, pos[2]), (0.3, 0.1, 0.35), DQ[dlg], "Прочитать")
picture(PROPS, "PatientBoard", (35.98, 1.6, -31.0), (2.4, 1.6), "ar_patient_board.png", yaw=-90, emission=0.1)
examine_zone(".", "BoardLook", (35.9, 1.6, -31.0), (0.1, 1.6, 2.4), DQ["board"], "Осмотреть доску")
for k, z in enumerate((-36.9, -36.2)):
    prop(PROPS, f"AnnaCab{k}", (35.55, 0, z), [((0, 0.65, 0), (0.65, 1.3, 0.5), None)], yaw=-90,
         model="ar_file_cabinet")
prop(PROPS, "AnnaShelf", (26.6, 0, -25.4), [((0, 1.0, 0), (0.6, 2.0, 1.4), None)], model="archive_shelf")
# Обстановка кабинета: ковёр, кресла для посетителей, книжные шкафы, уголок с диваном, дипломы, часы.
picture(PROPS, "AnnaRug", (31.0, 0.006, -26.6), (3.2, 2.4), "rug_teacher.png", pitch=-90)
for k, x in enumerate((30.3, 31.7)):
    prop(PROPS, f"AnnaVisitor{k}", (x, 0, -27.75), [((0, 0.45, 0), (0.5, 0.9, 0.5), None)], yaw=180, model="chair")
for k, z in enumerate((-27.0, -28.0)):
    prop(PROPS, f"AnnaBooks{k}", (26.45, 0, z - 0.4 * k), [((0, 0.95, 0), (0.9, 1.9, 0.4), None)], yaw=-90,
         model="bookshelf")
prop(PROPS, "AnnaSofa", (26.75, 0, -34.6), [((0, 0.42, 0), (2.2, 0.84, 0.9), None)], yaw=-90, model="sofa")
prop(PROPS, "AnnaTable", (28.1, 0, -34.6), [((0, 0.2, 0), (1.0, 0.4, 0.5), None)], yaw=90, model="coffee_table")
deco(PROPS, "AnnaTea", "tea_set_01", (28.1, 0.42, -34.6), yaw=30, scale=0.6)
potted_plant(PROPS, "AnnaPlant0", (26.7, 0, -37.4))
potted_plant(PROPS, "AnnaPlant1", (35.4, 0, -24.6))
prop(PROPS, "AnnaCoatRack", (28.2, 0, -37.4), [((0, 0.9, 0), (0.5, 1.8, 0.5), None)], model="coat_rack")
deco(PROPS, "AnnaClock", "wall_clock", (31.0, 2.25, -23.95))
for k, (x, img) in enumerate(((28.6, "ar_diploma1.png"), (33.4, "ar_diploma2.png"))):
    mesh(PROPS, f"DiplomaFrame{k}", (x, 1.75, -23.99), (0.52, 0.68, 0.02), AR["lab_metal"])
    picture(PROPS, f"Diploma{k}", (x, 1.75, -23.975), (0.45, 0.6), img)
for k, z in enumerate((-26.0, -27.6)):
    prop(PROPS, f"AnnaArchive{k}", (35.6, 0, z), [((0, 1.0, 0), (0.6, 2.0, 1.4), None)], yaw=180, model="archive_shelf")
# Стол для совещаний посреди кабинета: четыре стула, папки и чашки; флипчарт с графиком у стены.
prop(PROPS, "AnnaMeeting", (31.6, 0, -32.4), [((0, 0.38, 0), (1.6, 0.76, 0.9), None)], yaw=90, model="kitchen_table")
for k, (x, z, yaw) in enumerate(((31.6, -33.55, 0), (31.6, -31.25, 180), (30.75, -32.4, 90), (32.45, -32.4, -90))):
    prop(PROPS, f"AnnaMeetChair{k}", (x, 0, z), [((0, 0.45, 0), (0.5, 0.9, 0.5), None)], yaw=yaw, model="chair")
deco(PROPS, "AnnaMeetClip", "clipboard", (31.8, 0.761, -32.2), yaw=-70)
deco(PROPS, "AnnaMeetTea", "tea_set_01", (31.5, 0.76, -32.75), yaw=140, scale=0.45)
FLIP = deco(PROPS, "AnnaFlipchart", "standing_chalkboard_01", (35.0, 0, -34.4), yaw=-60, collide=(0.92, 1.5, 0.76))
picture(FLIP, "Chart", (0.014, 0.88, 0.187), (0.66, 0.5), "ar_screen_core.png", pitch=-12.0)
potted_plant(PROPS, "AnnaPlant2", (35.4, 0, -37.4))
# На столе: лампа, папки, очки, рамка с фото.
deco(PROPS, "AnnaLamp", "desk_lamp_arm_01", (31.65, 0.775, -26.25), yaw=200, scale=0.8)
deco(PROPS, "AnnaClip", "clipboard", (31.25, 0.776, -26.55), yaw=170)
deco(PROPS, "AnnaGlasses", "round_spectacles", (30.9, 0.776 + 0.023, -26.8), yaw=20)
deco(PROPS, "AnnaFrame", "standing_picture_frame_01", (30.2, 0.775, -26.25), yaw=160)
deco(PROPS, "AnnaStapler", "vintage_stapler", (31.95, 0.776, -26.7), yaw=-20)
# В настоящем — разгром: коробки с делами, рассыпанные записки, опрокинутый стул.
for k, (x, z, yaw) in enumerate(((33.4, -36.6, 20), (34.0, -37.4, -15), (28.9, -30.9, 60))):
    deco(REAL, f"AnnaBox{k}", "cardboard_box_01", (x, 0, z), yaw=yaw, collide=(0.45, 0.32, 0.55))
for k, (x, z, yaw) in enumerate(((32.4, -29.8, 30), (30.2, -30.6, -40), (33.1, -31.4, 75), (28.7, -29.3, 120),
                                 (29.6, -35.6, 10), (34.4, -28.9, -60))):
    picture(REAL, f"AnnaPaper{k}", (x, 0.004, z), (0.21, 0.29), f"ar_note_anna{1 + k % 2}.png", yaw=yaw, pitch=-90)
prop(REAL, "AnnaChairFallen", (33.6, 0, -30.2), [], yaw=70, collide=False, model="chair_fallen")
deco(REAL, "AnnaTrash", "trashbag", (35.4, 0, -33.2), yaw=40, collide=(0.5, 0.5, 0.45))

# ================================================================================================
# Палата 6 («Пустая комната»): три места, три воспоминания; под кроватью — последнее сообщение Лины
# ================================================================================================
area(".", "WardEnter", (31.0, 1.0, -39.3), (1.4, 2.0, 1.2), DLG_TRIGGER, {"dialogue": DQ["ward"],
                                                                          "played_flag": '&"ar_ward_entered"'})
WARD_N = S.node("Ward", "Node3D", PROPS)


def outline(parent, name, c, size, y=0.004):
    """Светлый след на полу, где стоял предмет (прямоугольная рамка)."""
    w, d = size
    for k, (dx, dz, sw, sd) in enumerate(((0, -d / 2, w, 0.04), (0, d / 2, w, 0.04), (-w / 2, 0, 0.04, d),
                                          (w / 2, 0, 0.04, d))):
        mesh(parent, f"{name}{k}", (c[0] + dx, y, c[1] + dz), (sw, 0.004, sd), AR["outline"])


for key, flag, mem, zone_c, zone_s, prompt in (
        ("bed", "archive_room_bed", "memory_010", (28.0, 0.4, -46.0), (1.0, 0.8, 2.0), "Осмотреть след кровати"),
        ("coat", "archive_room_coat", "memory_009", (33.5, 1.3, -38.35), (0.6, 0.9, 0.25), "Осмотреть крючок"),
        ("light", "archive_room_light", "memory_011", (28.0, 0.35, -47.75), (0.5, 0.7, 0.45), "Осмотреть след")):
    rcp = S.node(f"Spot_{key}", "StaticBody3D", WARD_N, {
        "transform": tf(zone_c), "script": RECEPTACLE, "prompt": f'"{prompt}"',
        "apply_prompt": '"Применить воспоминание"', "accepted_memory_ids": f'Array[StringName]([&"{mem}"])',
        "solved_flag": f'&"{flag}"', "need_memory_dialogue": DQ[f"{key}_need"], "solved_dialogue": DQ[f"{key}_done"],
        "reread_dialogue": DQ[f"{key}_after"]})
    S.node("Collision", "CollisionShape3D", rcp, {"shape": box_shape(zone_s)})
empty = flag_group(WARD_N, "BedOutline", "archive_room_bed", when_set=False)
outline(empty, "BedLine", (28.0, -46.0), (1.0, 2.05))
empty_l = flag_group(WARD_N, "StandOutline", "archive_room_light", when_set=False)
outline(empty_l, "StandLine", (28.0, -47.75), (0.45, 0.4))
S.node("Hook", None, WARD_N, {"transform": tf((33.5, 1.65, -38.2), 180)}, instance=MODEL("ar_ward_hook"))
bed = flag_group(WARD_N, "Bed", "archive_room_bed")
S.node("BedModel", None, bed, {"transform": tf((28.0, 0, -46.0))}, instance=MODEL("ar_hospital_bed"))
bed_body = S.node("BedBody", "StaticBody3D", bed, {"transform": tf((28.0, 0.45, -46.0))})
S.node("Collision", "CollisionShape3D", bed_body, {"shape": box_shape((1.0, 0.9, 2.05))})
coat = flag_group(WARD_N, "Coat", "archive_room_coat")
# Модель дождевика: низ подола ~0.84 м, верх ~1.46 м над началом координат, тонкий по X, лицом на +X.
S.node("Raincoat", None, coat, {"transform": tf((33.5, 0.17, -38.29), 90)}, instance=MODEL("raincoat"))
lamp = flag_group(WARD_N, "NightLight", "archive_room_light")
S.node("Stand", None, lamp, {"transform": tf((28.0, 0, -47.75))}, instance=MODEL("nightstand_small"))
stand_body = S.node("StandBody", "StaticBody3D", lamp, {"transform": tf((28.0, 0.25, -47.75))})
S.node("Collision", "CollisionShape3D", stand_body, {"shape": box_shape((0.45, 0.5, 0.4))})
S.node("Lamp", None, lamp, {"transform": tf((28.0, 0.5, -47.75))}, instance=MODEL("ar_nightlight"))
S.node("StarLight", "OmniLight3D", lamp, {"transform": tf((28.0, 0.9, -47.6)), "light_color": color(0.55, 0.8, 1.0),
                                          "light_energy": "1.4", "omni_range": "6.0"})
# Звёзды на стенах и потолке от ночника.
for k in range(40):
    a = RNG.uniform(0, math.tau)
    p = (RNG.uniform(26.3, 35.7), RNG.uniform(1.6, 3.12), RNG.uniform(-49.7, -38.4))
    on = RNG.choice(("ceil", "wallW", "wallN"))
    if on == "ceil":
        pos, yaw, pitch = (p[0], 3.13, p[2]), 0, 90
    elif on == "wallW":
        pos, yaw, pitch = (26.02, p[1], p[2]), 90, 0
    else:
        pos, yaw, pitch = (p[0], p[1], -49.98), 0, 0
    s = RNG.uniform(0.12, 0.22)
    S.node(f"Star{k}", "MeshInstance3D", lamp, {
        "transform": tf(pos, yaw, pitch), "mesh": S.sub("QuadMesh", {"material": S.ext_res(
            "Material", "res://assets/materials/fx/nightlight_star.tres"),
                                                                     "size": f"Vector2({f(s)}, {f(s)})"},
                                                        key=("star", round(s, 2)))})
restored = flag_group(WARD_N, "Restored", "archive_room_restored")
picture(restored, "Drawing", (31.0, 1.6, -49.98), (0.6, 0.45), "drawing_papa_lina.png")
hidden = reality_group(restored, "UnderBed", MEMORY)
S.node("LastMessage", None, hidden, {"transform": tf((28.62, 0.2, -46.3)), "memory": MEM_LAST}, instance=FRAGMENT)

# ================================================================================================
# Коридор погони: обвал, шкафы в нишах, точки пути The Hollow
# ================================================================================================
examinable(PROPS, "Debris", (56.6, 0, -57.0), [((0.2, 0.9, 0), (2.2, 1.8, 2.4), None)], DQ["debris"],
           "Осмотреть завал", model="ar_debris")
prop(PROPS, "DebrisB", (44.0, 0, -77.0), [((0, 0.4, 0), (1.2, 0.8, 1.2), None)], yaw=40, model="ar_debris")
CHASE_SPOTS = [hiding_spot("HideLocker3", (46.0, 0, -45.62), 0, "locker"),
               hiding_spot("HideLocker4", (57.62, 0, -66.0), -90, "locker"),
               hiding_spot("HideLocker5", (50.0, 0, -79.62), 0, "locker")]
for k, (x, z, yaw) in enumerate(((52.0, -45.6, 0), (54.4, -70.0, 90))):
    prop(PROPS, f"ChaseCab{k}", (x, 0, z), [((0, 0.65, 0), (0.65, 1.3, 0.5), None)], yaw=yaw, model="ar_file_cabinet")
WP = S.node("ChaseWaypoints", "Node3D", ".")
for k, (x, z) in enumerate(((36.8, -44.0), (56.0, -44.0), (55.0, -57.0), (56.0, -78.0), (41.0, -78.0),
                            (38.0, -78.0))):
    S.node(f"W{k}", "Marker3D", WP, {"transform": tf((x, 0, z))})
S.node("ChaseSpawn", "Marker3D", ".", {"transform": tf((36.6, 0, -44.0))})
S.node("HollowChase", None, ".", {"transform": tf((31, 0, -44))}, instance=HOLLOW)
ch_trigger = area(".", "ChaseTrigger", (41.5, 1.0, -44.0), (1.4, 2.0, 3.8), None, {})
ch_finish = area(".", "ChaseFinish", (37.0, 1.0, -78.0), (2.0, 2.0, 4.0), None, {})
for p in (ch_trigger, ch_finish):
    i_n = next(i for i, blk in enumerate(S.nodes) if blk.startswith(f'[node name="{p}"'))
    S.nodes[i_n] = S.nodes[i_n].replace("\nscript = None", "")
S.node("Chase", "Node3D", ".", {
    "script": CHASE, "required_flag": '&"archive_room_restored"', "trigger": 'NodePath("../ChaseTrigger")',
    "finish_area": 'NodePath("../ChaseFinish")', "hollow": 'NodePath("../HollowChase")',
    "spawn": 'NodePath("../ChaseSpawn")', "waypoints": 'NodePath("../ChaseWaypoints")',
    "hiding_spots": "[" + ", ".join(f'NodePath("../{p}")' for p in CHASE_SPOTS) + "]",
    "lights": "[" + ", ".join(f'NodePath("../{p}")' for p in CHASE_LIGHTS) + "]",
    "slam_door": 'NodePath("../Doors/LockDoor")',
    "start_dialogue": DQ["chase_start"], "hidden_dialogue": DQ["chase_hidden"], "end_dialogue": DQ["chase_end"]},
    node_paths=["trigger", "finish_area", "hollow", "spawn", "waypoints", "hiding_spots", "lights", "slam_door"])

# Стены коридора погони: поручни, двери других кабинетов (заперты), вентрешётки, извещатели.
RAIL = mat("ar_handrail", (0.55, 0.57, 0.6), 0.35, metal=0.8)
VENT = mat("ar_vent", (0.16, 0.17, 0.18), 0.6, metal=0.5)
for k, (c, sz) in enumerate([((45.1, 0.9, -45.94), (17.8, 0.05, 0.05)), ((47.1, 0.9, -42.06), (21.8, 0.05, 0.05)),
                             ((54.06, 0.9, -61.0), (0.05, 0.05, 29.8)), ((57.94, 0.9, -61.0), (0.05, 0.05, 37.8)),
                             ((47.1, 0.9, -76.26), (13.8, 0.05, 0.05)), ((49.1, 0.9, -79.94), (17.8, 0.05, 0.05))]):
    mesh(STATIC, f"ChaseRail{k}", c, sz, RAIL)
    along_x = sz[0] > sz[2]
    ln = sz[0] if along_x else sz[2]
    for i in range(int(ln / 2.0)):
        t = -ln / 2 + 1.0 + i * 2.0
        bc = (c[0] + t, 0.9, c[2] + (0.03 if c[2] < -60 and False else 0)) if along_x else (c[0], 0.9, c[2] + t)
        mesh(STATIC, f"ChaseRailBr{k}_{i}", bc, (0.03, 0.03, 0.08) if along_x else (0.08, 0.03, 0.03), RAIL)
# Полотно door_panel: толщина по локальной X, ширина 0.96 по локальной Z от петель (z = 0).
for k, (axis, plane, face, center) in enumerate((("z", -42.08, -42.0, 40.6), ("z", -42.08, -42.0, 49.5),
                                                 ("x", 57.92, 58.0, -51.5), ("x", 54.08, 54.0, -62.5),
                                                 ("z", -76.28, -76.2, 51.0), ("z", -79.92, -80.0, 42.0))):
    pos = (center - 0.48, 0, plane) if axis == "z" else (plane, 0, center - 0.48)
    S.node(f"ChaseOfficeDoor{k}", None, STATIC, {"transform": tf(pos, 90 if axis == "z" else 0)},
           instance=MODEL("door_panel"))
    fz = face + (plane - face) / 8
    fr = (center, 1.08, fz) if axis == "z" else (fz, 1.08, center)
    mesh(STATIC, f"ChaseDoorFrame{k}", fr, (1.1, 2.2, 0.02) if axis == "z" else (0.02, 2.2, 1.1), AR["lab_metal"])
for k, (c, sz) in enumerate([((44.0, 2.75, -42.02), (0.6, 0.3, 0.02)), ((52.0, 2.75, -45.98), (0.6, 0.3, 0.02)),
                             ((57.98, 2.75, -60.0), (0.02, 0.3, 0.6)), ((54.02, 2.75, -71.0), (0.02, 0.3, 0.6)),
                             ((48.0, 2.75, -79.98), (0.6, 0.3, 0.02))]):
    mesh(STATIC, f"ChaseVent{k}", c, sz, VENT)
for k, (x, z, yaw) in enumerate(((38.5, -42.02, 180), (57.98, -70.0, -90), (45.0, -79.98, 0))):
    deco(STATIC, f"ChaseAlarm{k}", "fire_alarm", (x, 1.9, z), yaw=yaw)

# ================================================================================================
# Шлюз и дверь ядра (жертва воспоминанием), зал ядра
# ================================================================================================
sac = S.node("CoreLock", "StaticBody3D", PROPS, {
    "transform": tf((30.12, 1.35, -76.6)), "script": SACRIFICE, "prompt": '"Коснуться ладони"',
    "title": '"Что ты готов забыть?"',
    "description": '"Ядро пропускает только в обмен на воспоминание. То, что ты отдашь, исчезнет навсегда."',
    "required_cost": "2", "required_flag": '&"archive_chase_done"', "solved_flag": '&"archive_core_open"',
    "door": 'NodePath("../../Doors/CoreDoor")', "inactive_dialogue": DQ["core_inactive"],
    "first_dialogue": DQ["core_first"], "nothing_to_give_dialogue": DQ["core_nothing"],
    "done_dialogue": DQ["core_done"], "after_dialogue": DQ["core_after"]}, node_paths=["door"])
S.node("Collision", "CollisionShape3D", sac, {"shape": box_shape((0.12, 0.5, 0.4))})
mesh(sac, "Plate", (0.0, 0, 0), (0.04, 0.45, 0.35), AR["lab_metal"])
S.node("Palm", "MeshInstance3D", sac, {"transform": tf((0.025, 0, 0), 90), "mesh": S.sub("QuadMesh", {
    "material": AR["memory_glow"], "size": "Vector2(0.14, 0.2)"})})
picture(PROPS, "CoreScreen", (30.02, 1.9, -79.6), (0.6, 0.38), "ar_screen_core.png", yaw=90, emission=1.2)
examine_zone(".", "CoreScreenLook", (30.15, 1.9, -79.6), (0.1, 0.4, 0.6), DQ["core_screen"], "Прочитать")
for k, (x, z) in enumerate(((31.0, -73.0), (31.0, -83.0), (39.0, -83.0))):
    prop(PROPS, f"LockCab{k}", (x, 0, z), [((0, 0.65, 0), (0.65, 1.3, 0.5), None)],
         yaw=90 if x < 35 else -90, model="ar_file_cabinet")
S.node("Core", "StaticBody3D", PROPS, {"transform": tf((20.0, 0, -78.0), -90)})
S.node("Model", None, "Props/Core", instance=MODEL("ar_core"))
S.node("Hum", "AudioStreamPlayer3D", "Props/Core", {"transform": tf((0, 2.0, 0)), "stream": SND("sfx/core_hum_loop.ogg"),
                                                  "autoplay": "true", "volume_db": "-4.0", "unit_size": "6.0",
                                                  "max_distance": "30.0", "bus": '&"SFX"'})
S.node("Collision", "CollisionShape3D", "Props/Core", {"transform": tf((0, 2.5, 0)), "shape": S.sub(
    "CylinderShape3D", {"radius": "1.6", "height": "5.0"})})
S.node("CoreBase", "CollisionShape3D", "Props/Core", {"transform": tf((0, 0.2, 0)), "shape": S.sub(
    "CylinderShape3D", {"radius": "2.6", "height": "0.4"})})
for k in range(8):                                             # капсулы вокруг ядра
    a = k / 8 * math.tau
    x, z = 20.0 + math.cos(a) * 7.0, -78.0 + math.sin(a) * 7.0
    if x > 26.0 and abs(z + 78.0) < 2.5:
        continue                                               # проход от двери
    examinable(PROPS, f"CoreCapsule{k}", (x, 0, z), [((0, 1.0, 0), (1.1, 2.0, 1.1), None)], DQ["capsule_deco"],
               "Осмотреть капсулу", yaw=-math.degrees(a) - 90, model="ar_capsule" if k % 3 else "ar_capsule_broken")
# Зал ядра: пульты лицом к ядру, стойки вдоль стен, кабели по полу, галерея с перилами наверху,
# светящееся кольцо на полу и парящие осколки памяти вокруг ядра.
for k in range(4):
    a = math.radians(45 + k * 90)
    x, z = 20.0 + math.cos(a) * 4.4, -78.0 + math.sin(a) * 4.4
    prop(PROPS, f"CoreConsole{k}", (x, 0, z), [((0, 0.7, -0.1), (2.2, 1.4, 0.8), None)],
         yaw=math.degrees(math.atan2(20.0 - x, -78.0 - z)), model="ar_console")
for k, (x, z, yaw) in enumerate([(12.6, -70.0, 90), (12.6, -73.0, 90), (12.6, -83.0, 90), (12.6, -86.0, 90),
                                 (16.0, -89.4, 0), (24.0, -89.4, 0), (16.0, -66.6, 180), (24.0, -66.6, 180)]):
    prop(PROPS, f"CoreRack{k}", (x, 0, z), [((0, 1.1, 0), (0.7, 2.2, 1.0), None)], yaw=yaw, model="ar_server_rack")
CABLE = mat("ar_cable", (0.05, 0.05, 0.06), 0.6)
for k in range(10):                                  # кабели от ядра к капсулам и пультам
    a = k / 10 * math.tau + 0.2
    r0, r1 = 2.7, 6.3
    cx, cz = 20.0 + math.cos(a) * (r0 + r1) / 2, -78.0 + math.sin(a) * (r0 + r1) / 2
    if cx > 25.0 and abs(cz + 78.0) < 2.0:
        continue                                     # проход от двери свободен
    mesh(PROPS, f"Cable{k}", (cx, 0.03, cz), (0.07, 0.06, r1 - r0), CABLE, yaw=-math.degrees(a) + 90)
RING = mat("ar_ring", (0.3, 0.7, 1.0), 1.0, emission=(0.4, 0.8, 1.0), energy=1.6)
for k in range(48):
    a = k / 48 * math.tau
    if abs(math.cos(a) * 5.6) > 4.8 and math.cos(a) > 0 and abs(math.sin(a) * 5.6) < 1.4:
        continue
    mesh(PROPS, f"FloorRing{k}", (20.0 + math.cos(a) * 5.6, 0.012, -78.0 + math.sin(a) * 5.6), (0.08, 0.01, 0.66),
         RING, yaw=-math.degrees(a))
GAL_Y = 4.2                                          # галерея обслуживания вдоль стен (недоступна)
for k, (c, sz) in enumerate([((13.2, GAL_Y, -78.0), (2.4, 0.15, 24.0)), ((28.8, GAL_Y, -78.0), (2.4, 0.15, 24.0)),
                             ((20.8, GAL_Y, -67.2), (13.2, 0.15, 2.4)), ((20.8, GAL_Y, -88.8), (13.2, 0.15, 2.4))]):
    mesh(PROPS, f"Gallery{k}", c, sz, AR["lab_metal"])
for k, (a, b) in enumerate([((14.4, -66.0), (14.4, -90.0)), ((27.6, -66.0), (27.6, -90.0)),
                            ((14.4, -68.4), (27.6, -68.4)), ((14.4, -87.6), (27.6, -87.6))]):
    along_x = abs(a[1] - b[1]) < 0.01
    ln = math.dist(a, b)
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    mesh(PROPS, f"GalRail{k}", (c[0], GAL_Y + 1.0, c[1]), (ln, 0.05, 0.05) if along_x else (0.05, 0.05, ln),
         PIPE_BRACKET)
    for i in range(int(ln / 1.2) + 1):
        t = i * 1.2 / ln
        mesh(PROPS, f"GalPost{k}_{i}", (a[0] + (b[0] - a[0]) * t, GAL_Y + 0.5, a[1] + (b[1] - a[1]) * t),
             (0.04, 1.0, 0.04), PIPE_BRACKET)
for k, (x, z) in enumerate([(14.4, -68.4), (27.6, -68.4), (14.4, -87.6), (27.6, -87.6)]):
    mesh(PROPS, f"GalLeg{k}", (x, GAL_Y / 2, z), (0.16, GAL_Y, 0.16), PIPE_BRACKET)
for k in range(6):                                   # кабели свисают с потолка к ядру
    a = k / 6 * math.tau
    mesh(PROPS, f"HangCable{k}", (20.0 + math.cos(a) * 1.9, 6.6, -78.0 + math.sin(a) * 1.9), (0.06, 2.8, 0.06), CABLE)
SHARD_GLASS = S.sub("StandardMaterial3D", {"transparency": "1", "cull_mode": "2",
                                           "albedo_color": "Color(0.75, 0.9, 1.0, 0.25)", "metallic": "0.6",
                                           "roughness": "0.05", "emission_enabled": "true",
                                           "emission": "Color(0.4, 0.7, 1.0, 1)", "emission_energy_multiplier": "0.5"})
DRIFT = SCR("fx/drift.gd")
for k in range(22):                                  # осколки памяти вокруг ядра — выше головы
    a = RNG.uniform(0, math.tau)
    rr = RNG.uniform(2.6, 6.5)
    n = S.node(f"CoreShard{k}", "Node3D", PROPS, {
        "transform": tf((20.0 + math.cos(a) * rr, RNG.uniform(2.6, 6.8), -78.0 + math.sin(a) * rr),
                        RNG.uniform(0, 360), RNG.uniform(-50, 50)),
        "script": DRIFT, "seed": str(k), "bob_height": "0.2", "spin_speed": f(RNG.uniform(4, 10))})
    S.node("Glass", "MeshInstance3D", n, {"mesh": S.sub("PrismMesh", {
        "left_to_right": f(RNG.uniform(0.1, 0.9)),
        "size": f"Vector3({f(RNG.uniform(0.25, 0.7))}, {f(RNG.uniform(0.35, 0.9))}, 0.012)", "material": SHARD_GLASS})})
for k, (x, z, yaw) in enumerate([(24.5, -73.0, 30), (15.2, -84.5, -60), (16.0, -72.6, 120)]):
    prop(REAL, f"CoreGlass{k}", (x, 0, z), [], yaw=yaw, collide=False, model="ar_glass_shards")
picture(PROPS, "CoreWarning", (29.78, 1.7, -74.6), (0.5, 0.62), "ar_warning_core.png", yaw=-90)
picture(PROPS, "CoreRulesIn", (29.78, 1.7, -81.4), (0.9, 0.6), "ar_core_rules.png", yaw=-90)

# Шлюз: шкафчики персонала, скамья, тележка, разметка у двери ядра, правила допуска, кабели.
for k in range(4):
    prop(PROPS, f"LockLocker{k}", (32.0 + k * 0.62, 0, -72.45), [((0, 1.0, 0), (0.6, 2.0, 0.5), None)], yaw=180,
         model="ar_locker_tall")
prop(PROPS, "LockBench", (34.4, 0, -73.6), [((0, 0.42, 0), (0.35, 0.05, 2.4), None)], yaw=90, model="school_bench")
S.node("LockCart", None, PROPS, {"transform": tf((38.4, 0, -81.3), 200)}, instance=MODEL("ar_tray_cart"))
S.node("LockGurney", None, PROPS, {"transform": tf((36.0, 0, -83.0), 90)}, instance=MODEL("ar_hospital_bed"))
gb = S.node("LockGurneyBody", "StaticBody3D", PROPS, {"transform": tf((36.0, 0.5, -83.0))})
S.node("Collision", "CollisionShape3D", gb, {"shape": box_shape((2.1, 1.0, 1.0))})
HAZ_Y = mat("ar_hazard_y", (0.85, 0.65, 0.05), 0.7)
HAZ_K = mat("ar_hazard_k", (0.05, 0.05, 0.05), 0.7)
for k in range(8):
    mesh(PROPS, f"Hazard{k}", (30.9, 0.006, -79.75 + k * 0.5), (1.2, 0.008, 0.25), HAZ_Y if k % 2 == 0 else HAZ_K)
picture(PROPS, "LockRules", (35.0, 1.6, -83.98), (1.2, 0.8), "ar_core_rules.png")
picture(PROPS, "LockWarning", (30.02, 1.75, -74.8), (0.45, 0.56), "ar_warning_core.png", yaw=90)
for k, (c, sz) in enumerate([((39.8, 0.03, -76.0), (0.07, 0.06, 3.0)), ((37.5, 0.03, -74.55), (4.6, 0.06, 0.07)),
                             ((35.2, 0.03, -76.0), (0.07, 0.06, 2.9))]):
    mesh(PROPS, f"LockCable{k}", c, sz, CABLE)
for k, (x, z, yaw) in enumerate(((33.0, -82.6, 30), (38.8, -73.2, -20))):
    S.node(f"LockStaff{k}", None, MEM, {"transform": tf((x, 0, z), yaw)}, instance=MODEL("ar_staff"))
deco(REAL, "LockBox", "cardboard_box_01", (39.2, 0, -73.4), yaw=25, collide=(0.45, 0.32, 0.55))
prop(REAL, "LockGlass", (32.5, 0, -80.8), [], yaw=10, collide=False, model="ar_glass_shards")
area(".", "CoreTrigger", (24.0, 1.0, -78.0), (1.4, 2.0, 7.0), None, {})
i_n = next(i for i, blk in enumerate(S.nodes) if blk.startswith('[node name="CoreTrigger"'))
S.nodes[i_n] = S.nodes[i_n].replace("\nscript = None", "")

# ================================================================================================
# Смотритель
# ================================================================================================
care = S.node("Caretaker", "StaticBody3D", ".", {"transform": tf((5.0, 0, 27.0)), "script": CARETAKER,
                                                  "stations": 'NodePath("../CaretakerStations")',
                                                  "met_flag": '&"archive_caretaker_met"',
                                                  "appear_sound": SND("sfx/hollow_whisper.wav")},
              node_paths=["stations"])
S.node("Model", None, care, instance=MODEL("sq_caretaker"))
S.node("Collision", "CollisionShape3D", care, {"transform": tf((0, 0.95, 0)),
                                               "shape": S.sub("CapsuleShape3D", {"radius": "0.35", "height": "1.9"})})
S.node("OnScreen", "VisibleOnScreenNotifier3D", care, {"aabb": "AABB(-0.6, 0, -0.6, 1.2, 2.1, 1.2)"})
STATIONS = S.node("CaretakerStations", "Node3D", ".")
for k, (pos, yaw, need) in enumerate([((5.0, 0, 27.0), 200, ""), ((37.5, 0, -74.0), 230, "archive_chase_done")]):
    props = {"transform": tf(pos, yaw), "metadata/greet": DQ[f"c{k}_greet"], "metadata/talk": DQ[f"c{k}_talk"]}
    if need:
        props["metadata/required_flag"] = f'&"{need}"'
    S.node(f"Station{k}", "Marker3D", STATIONS, props)

# Свойства корня и сигнал зоны ядра.
i_root = S.nodes.index(ROOT_PROPS)
S.nodes[i_root] += "\n" + "\n".join([
    'vault_door = NodePath("Doors/VaultDoor")', 'office_door = NodePath("Doors/AnnaDoor")',
    'ward_door = NodePath("Doors/WardDoor")', 'ward_exit_door = NodePath("Doors/WardExitDoor")',
    f'arrival_dialogue = {DQ["arrival"]}', f'vault_dialogue = {DQ["vault_open"]}',
    f'capsules_dialogue = {DQ["capsules"]}', f'anna_door_dialogue = {DQ["anna_door"]}',
    f'room_restored_dialogue = {DQ["room_restored"]}', f'final_dialogue = {DQ["final"]}',
])
S.nodes.append('[connection signal="body_entered" from="CoreTrigger" to="." method="_on_core_trigger_body_entered"]')

S.write(OUT)
print(f"written {OUT}: {len(S.ext)} ext, {len(S.subs)} sub, {len(S.nodes)} nodes, {rack_n} racks")

GAME = os.path.join(ROOT, "scenes", "main", "archive_game.tscn")
with open(GAME, "w", encoding="utf-8") as fh:
    fh.write("""[gd_scene load_steps=4 format=3]

[ext_resource type="PackedScene" path="res://scenes/levels/archive.tscn" id="1_level"]
[ext_resource type="PackedScene" path="res://scenes/player/player.tscn" id="2_player"]
[ext_resource type="PackedScene" path="res://scenes/ui/game_ui.tscn" id="3_ui"]

[node name="ArchiveGame" type="Node3D"]

[node name="Archive" parent="." node_paths=PackedStringArray("game_ui") instance=ExtResource("1_level")]
game_ui = NodePath("../GameUI")

[node name="Player" parent="." instance=ExtResource("2_player")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.05, 32)

[node name="GameUI" parent="." node_paths=PackedStringArray("player") instance=ExtResource("3_ui")]
player = NodePath("../Player")
""")
print(f"written {GAME}")
