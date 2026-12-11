# Audio credits

## assets/audio/sfx/

All seven sound effects were generated with **ElevenLabs Sound Effects v3**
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

**License:** generated on the ElevenLabs **Free** plan. Free-plan output is for
non-commercial use and requires attribution to ElevenLabs. Before any commercial
release, regenerate these sounds on a paid plan (or replace them) and re-check the
current ElevenLabs terms.

Credit line for the game's credits: *Sound effects generated with ElevenLabs (elevenlabs.io).*

## Placeholders

`tools/generate_audio.py` still builds the original synthetic placeholder sounds
(no license restrictions). Running it overwrites the files above.
