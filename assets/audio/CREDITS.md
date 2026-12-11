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

`footstep.wav` (heavier step) is now used only as The Hollow's default footstep.

**License:** generated on the ElevenLabs **Free** plan. Free-plan output is for
non-commercial use and requires attribution to ElevenLabs. Before any commercial
release, regenerate these sounds on a paid plan (or replace them) and re-check the
current ElevenLabs terms.

Credit line for the game's credits: *Sound effects generated with ElevenLabs (elevenlabs.io).*

## Placeholders

`tools/generate_audio.py` still builds the original synthetic placeholder sounds
(no license restrictions). Running it overwrites the files above.
