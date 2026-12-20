# Story to Cartoon Video Generator

Turn a short story idea into a complete cartoon video — scenes, voice
narration, animation, subtitles and music — with one Python pipeline.

![16 scene images](output/scenes_grid.png)

## Demo

**▶️ Watch the demo video:** [final_video.mp4](output/final_video.mp4)
— *"Benny the Rabbit Learns to Tell the Truth"* (2:05, 1280×720, 24 fps,
English narration with burned subtitles).

Story idea: *"A little rabbit learns that honesty is better than lying."*
The story is told in 16 scenes with a clear beginning, middle, climax and
moral ending: Benny eats his mother's carrot cake, lies and blames his
friend Pip, feels guilty, confesses, apologises, and learns that honesty
keeps hearts light and friendships strong.

## Features

- **16-scene story structure** — narration (2–3 sentences per scene) plus a
  detailed image prompt per scene, saved in `story.json`
- **Character consistency** — one fixed character description is included
  word-for-word in every image prompt (plus fixed descriptions for other
  characters and locations)
- **AI-generated cartoon scenes** — one 2D storybook-style image per scene
  in `scenes/`
- **Voice narration** — text-to-speech audio per scene, clip length matched
  to narration plus a natural pause
- **Animation** — Ken Burns zoom/pan with varied directions per scene, so
  no scene feels static or repetitive
- **Burned subtitles** — narration text at the bottom of every clip, white
  with black outline
- **Background music** — soft, programmatically generated chord arpeggio at
  low volume (no copyrighted audio)
- **Crossfade assembly** — clips joined with short crossfades, exported as
  a single MP4
- **Duration control** — final video verified between 2:00 and 2:30

## How the pipeline works

```
Story idea
   │
   ▼
story.json ── 16 scenes: narration + image prompt (fixed character text)
   │
   ├──► AI image generation ──► scenes/scene_1.png … scene_16.png
   ├──► Text-to-speech ───────► audio/voice_1.mp3 … voice_16.mp3
   │
   ▼
Python + FFmpeg: Ken Burns animation + burned subtitles per scene
   │
   ▼
Crossfade assembly + narration/music mix
   │
   ▼
output/final_video.mp4  (1280×720, 24 fps)
```

## Tech stack — where AI, Python and FFmpeg are used

| Piece | Role |
| --- | --- |
| Python | Orchestrates the whole pipeline (`main.py`) |
| AI image generation | Creates the 16 cartoon scene images from prompts |
| Text-to-speech | Generates the English voice narration |
| FFmpeg / ffprobe | Ken Burns animation, subtitle burning, crossfades, audio mixing, final export, duration checks |
| Pillow / NumPy | Image handling and generated background music |
| edge-tts | Optional TTS engine for regenerating narration |

**Honest note on approach:** this was built without a GPU, so instead of
running Stable Diffusion / Stable Video Diffusion locally, the project uses
AI image generation for scenes and a lightweight Ken Burns animation
fallback. That keeps the pipeline runnable on a normal laptop while still
producing a complete, watchable cartoon video.

## Project structure

```
cartoon_video_ai/
├── main.py               Pipeline: TTS reuse/generation, animation,
│                         subtitles, music, crossfade assembly
├── requirements.txt      Python dependencies
├── story.json            16 scenes: narration + image prompts,
│                         fixed character/location descriptions
├── scenes/               scene_1.png … scene_16.png (AI-generated)
├── audio/                voice_1.mp3 … voice_16.mp3 (generated, local)
├── clips/                Animated clips (generated, local)
└── output/
    ├── final_video.mp4   Demo video (2:05, 1280×720)
    └── scenes_grid.png   4×4 grid of all 16 scenes
```

## Installation

Requirements: Python 3.10+, `ffmpeg` and `ffprobe` on PATH.

```bash
git clone https://github.com/Hussain-Faizi/story-to-cartoon-video-generator.git
cd story-to-cartoon-video-generator
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## How to run

```bash
.venv/bin/python main.py
```

Output: `output/final_video.mp4`.

### Make a new story

1. Change `STORY_IDEA` at the top of `main.py`.
2. Write 16 scenes in `story.json` (narration + image prompt; keep one
   fixed character description in every prompt for consistency).
3. Generate `scenes/scene_1.png` … `scene_16.png` with your image provider
   using each scene's prompt.
4. Create `audio/voice_1.mp3` … `voice_16.mp3` with a TTS tool
   (or let `main.py` try edge-tts when reachable).
5. Run `.venv/bin/python main.py` again and check the duration is
   2:00–2:30.

## Example script (summary)

1. Benny the rabbit plays with his friend Pip in a sunny meadow.
2. Mother bakes a carrot cake and asks Benny to wait until lunch.
3. Benny takes a bite, then lies and blames Pip.
4. Pip is sent away; Benny feels guilty all through lunch.
5. Benny confesses to Mother and apologises to Pip.
6. They share fresh cake at sunset — honesty keeps friendships strong.

Full 16-scene narration and prompts are in `story.json`.

## Limitations and future work

- Image and voice generation currently use external AI/TTS tools; a fully
  one-click version (idea in, video out) is the next step.
- Animation is Ken Burns zoom/pan, not true image-to-video; AnimateDiff or
  Stable Video Diffusion could be added with a GPU.
- An Urdu narration version is planned.
- Character consistency depends on prompt discipline; a reference-image or
  LoRA approach would improve it further.

## Author

Built by **Muhammad Hussain Faizi** — Software Engineering student, Pakistan.
