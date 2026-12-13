# Audio credits

## assets/audio/sfx/ — first batch

These seven sound effects were generated with **ElevenLabs Sound Effects v3**
(`eleven_text_to_sound_v3`) on 2026-12-11, then converted to mono 44.1 kHz WAV,
peak-normalized and (footstep) trimmed with ffmpeg.

| File | Prompt (short) | Length |
|---|---|---|
| footstep.wav | heavy boot heel on a creaky wooden floorboard (trimmed) | 0.4 s |
| door_creak.wav | old wooden door slowly opening, long hinge creak | 1.5 s |
| heartbeat_loop.wav | slow tense heartbeat, ~60 bpm, seamless loop | 4 s |
| drone_loop.wav | dark low horror drone, seamless loop | 10 s |
| music_box.wav | child's wind-up music box, sad lullaby, slowing down | 5 s |
| sting.wav | horror stinger: string screech + impact | 2 s |
| flicker_buzz.wav | flickering fluorescent lamp buzz | 1 s |

## Second batch (Vertical Slice), 2026-12-11

| File | Prompt (short) | Processing |
|---|---|---|
| footstep_01..07.wav | slow calm footsteps in soft indoor shoes on an old wooden floor (one 6 s take) | sliced into 7 steps, 0.38 s, fade-out, peak -6 dB |
| ambience/ambience_reality.ogg | empty abandoned apartment at night, wind, creaks, hum (seamless loop) | stereo Ogg Vorbis, peak -6 dB |
| ambience/ambience_memory.ogg | warm lived-in apartment, fridge hum, clock ticking, distant traffic (seamless loop) | stereo Ogg Vorbis, peak -6 dB |
| radio_static.wav | old radio switching on by itself, static and interference | mono WAV, peak -3 dB |
| door_slam.wav | interior door swinging and shutting by itself | mono WAV, peak -3 dB |

## Third batch (sound update), 2026-12-11

| File | Description | Processing |
|---|---|---|
| steps/tile_01..06.wav | footsteps on ceramic tile floor (kitchen, bathroom) | sliced into 6 steps, 0.38 s, normalized |
| steps/school_01..06.wav | footsteps on school linoleum / terrazzo corridor | sliced into 6 steps, 0.38 s, normalized |
| steps/concrete_01..06.wav | footsteps on a concrete stairwell landing | sliced into 6 steps, 0.38 s, normalized |
| reality_shift.wav | reality-shift whoosh with reversed shimmer | mono WAV |
| memory_pickup.wav | soft glassy chime when a memory is found | mono WAV |
| journal_open.wav | old notebook opened, paper pages | mono WAV |
| memory_sacrifice.wav | memory dissolving, fading choir and glass crackle | mono WAV |
| school_bell.wav | distant old school bell ringing in an empty building | mono WAV |
| hollow_manifest.wav | distorted low impact as a presence appears | mono WAV |
| hollow_whisper.wav | unintelligible breathy whisper | mono WAV |
| hollow_breath_loop.ogg | slow raspy breathing, seamless loop (8 s) | Ogg Vorbis, loop |
| clock_tick_loop.ogg | old wall clock ticking, seamless loop | Ogg Vorbis, loop |
| ambience/ambience_school_night.ogg | empty school at night, fluorescent hum, wind in corridors (loop, 12 s) | Ogg Vorbis, loop |
| ambience/ambience_school_memory.ogg | school daytime, distant children's voices echoing (loop, 12 s) | Ogg Vorbis, loop |

`footstep.wav` (heavier step) is now used only as The Hollow's default footstep.

**License:** generated on the ElevenLabs **Free** plan. Free-plan output is for
non-commercial use and requires attribution to ElevenLabs. Before any commercial
release, regenerate these sounds on a paid plan (or replace them) and re-check the
current ElevenLabs terms.

Credit line for the game's credits: *Sound effects generated with ElevenLabs (elevenlabs.io).*

## Placeholders

`tools/generate_audio.py` still builds the original synthetic placeholder sounds
(no license restrictions). Running it overwrites the files above.

## Voice-over (`voice/`)

131 spoken dialogue lines, generated with **ElevenLabs Text to Speech (Eleven v4)**,
Russian, one take per line.

| Character | ElevenLabs voice | Lines |
|---|---|---|
| Elias | Deniel (library voice) | 117 |
| Lina | Klara (library voice) | 14 |

Files are named `<dialogue_id>_<line index>.ogg` (DialogueManager finds them by this
name). Processing: leading/trailing silence trimmed, loudness normalized to -18 LUFS,
mono 44.1 kHz Ogg Vorbis. Remark lines without a speaker are not voiced.

**License:** generated on the ElevenLabs **Free** plan: non-commercial use only, with
attribution. Regenerate on a paid plan before any commercial release.

Credit line: *Voices generated with ElevenLabs (elevenlabs.io).*

## Menu music and UI sounds

| File | Description | Model |
|---|---|---|
| music/menu_theme_loop.ogg | slow dark piano lullaby over string drones and rain, 56 s seamless loop (crossfaded tail) | ElevenLabs Music v2.5, instrumental |
| ui/ui_hover.wav | muted low piano touch with an airy breath (button hover) | Sound Effects v3 |
| ui/ui_click.wav | dull page-turn snap with a hollow thud (button press) | Sound Effects v3 |

Same Free-plan license as above: non-commercial use, attribution to ElevenLabs.

## Central Square

| File | Description | Model |
|---|---|---|
| sfx/tower_bell.wav | single deep church tower bell strike with long decay | Sound Effects v3 |
| sfx/clock_mechanism.wav | heavy clockwork gear ratchet turning one step | Sound Effects v3 |
| sfx/water_splash.wav | bucket dipped into fountain water | Sound Effects v3 |
| sfx/fire_hiss.wav | water thrown on fire, steam hiss | Sound Effects v3 |
| sfx/fountain_loop.ogg | gentle fountain trickle, seamless loop | Sound Effects v3 |
| ambience/ambience_square_night.ogg | night square, drizzle on stone, distant wind, 22 s loop | Sound Effects v3 |
| ambience/ambience_square_memory.ogg | warm evening square, muffled crowd murmur, distant tram bell, loop | Sound Effects v3 |

Voice: 13 key lines (`voice/sq_*.ogg`) with Eleven v4. New character voice:
**Caretaker (Смотритель)** — Fuad (library voice). Elias and Lina use the same voices as above.

Same Free-plan license: non-commercial use only, attribution to ElevenLabs.

## Memory Archive (synthesized, project's own)

Generated with numpy by `tools/generate_archive_audio.py`, no third-party samples:
`sfx/glass_crunch_01..04.wav` (steps on broken glass), `sfx/tray_crash.wav` (falling instrument tray),
`ambience/ambience_archive_reality.ogg` (ventilation hum, drips, distant metal, 40 s loop),
`ambience/ambience_archive_memory.ogg` (clean lab hum, soft instrument beeps, 40 s loop).

Generated with numpy by `tools/generate_ending_audio.py`, no third-party samples:
`ambience/ambience_ending_reality.ogg` and `ambience/ambience_ending_memory.ogg` (48 s loops),
`sfx/core_hum_loop.ogg` (8 s loop), `sfx/steps/metal_01..06.wav`, `sfx/steps/bridge_01..06.wav`.
