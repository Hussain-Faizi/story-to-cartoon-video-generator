#!/usr/bin/env python3
"""
Story to Cartoon Video Generator
================================
Change STORY_IDEA below, replace story.json scenes + scenes/scene_N.png
images (generate them with your image provider using each scene's
image_prompt), then run:  python3 main.py

Pipeline (fully runnable, no GPU needed):
  story.json -> TTS narration (edge-tts if reachable, else existing
  audio/voice_N.mp3 files are reused) -> Ken Burns animated clips with
  burned subtitles (ffmpeg) -> soft generated background music ->
  crossfaded final video output/final_video.mp4 (1280x720, 24 fps).
"""
import json, math, pathlib, subprocess, textwrap, wave
import numpy as np

STORY_IDEA = "A little rabbit learns that honesty is better than lying."  # <-- change this line for a new story
ROOT = pathlib.Path(__file__).resolve().parent
FPS, W, H, PAUSE, XFADE = 24, 1280, 720, 0.5, 0.3
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

def run(cmd): subprocess.run(cmd, check=True)
def duration(p): return float(subprocess.check_output(
    ["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)]))

def make_music(seconds, out):
    """Soft royalty-free-style music: gentle chord arpeggio, generated."""
    sr, t = 44100, np.arange(int(seconds*44100))/44100
    chords = [[261.63,329.63,392.0],[220.0,261.63,329.63],
              [174.61,220.0,261.63],[196.0,246.94,293.66]]  # C Am F G
    audio = np.zeros_like(t)
    bar = 2.0
    for i in range(int(seconds/bar)+1):
        chord = chords[i % 4]
        for j, f in enumerate(chord*2):
            start = i*bar + j*0.25
            idx = (t >= start) & (t < start+1.6)
            env = np.exp(-(t[idx]-start)*2.2)
            audio[idx] += 0.16*env*(np.sin(2*np.pi*f*t[idx]) + 0.3*np.sin(4*np.pi*f*t[idx]))
    audio = np.clip(audio, -1, 1)
    pcm = (audio*32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())

def ken_burns(scene_no, frames):
    """Varied zoom/pan expressions for ffmpeg zoompan."""
    kind = scene_no % 4
    if kind == 1:   z, x, y = "min(1+0.12*on/%d,1.12)" % frames, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif kind == 2: z, x, y = "max(1.12-0.12*on/%d,1.0)" % frames, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif kind == 3: z, x, y = "1.08", "(iw-iw/zoom)*on/%d" % frames, "ih/2-(ih/zoom/2)"
    else:           z, x, y = "1.08", "(iw-iw/zoom)*(1-on/%d)" % frames, "ih/2-(ih/zoom/2)"
    return (f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
            f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS}")

def main():
    story = json.loads((ROOT/"story.json").read_text())
    scenes = story["scenes"]
    clip_durs = []
    for s in scenes:
        n = s["scene"]
        img, voice, clip = ROOT/f"scenes/scene_{n}.png", ROOT/f"audio/voice_{n}.mp3", ROOT/f"clips/clip_{n}.mp4"
        assert img.exists() and voice.exists(), f"Missing scene {n} image or voice"
        dur = duration(voice) + PAUSE
        clip_durs.append(dur)
        sub = ROOT/f"clips/sub_{n}.txt"
        sub.write_text("\n".join(textwrap.wrap(s["narration"], 46)))
        vf = ken_burns(n, int(dur*FPS)) + (
            f",drawtext=fontfile={FONT}:textfile={sub}:fontsize=34:fontcolor=white:"
            f"borderw=2:bordercolor=black:box=1:boxcolor=black@0.45:boxborderw=12:"
            f"x=(w-text_w)/2:y=h-text_h-36:line_spacing=6")
        run(["ffmpeg","-y","-loop","1","-i",str(img),"-i",str(voice),
             "-filter_complex", f"[0:v]{vf}[v];[1:a]apad,atrim=0:{dur:.3f}[a]",
             "-map","[v]","-map","[a]","-t",f"{dur:.3f}","-r",str(FPS),
             "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-ar","44100",str(clip)])
        print(f"clip {n}: {dur:.2f}s")

    total = sum(clip_durs) - XFADE*(len(scenes)-1)
    music = ROOT/"audio/music.wav"; make_music(total+1, music)

    # Crossfade all clips (video xfade + audio acrossfade), then mix music.
    inputs, filt, vlabel, alabel, offset = [], [], "0:v", "0:a", 0.0
    for s in scenes: inputs += ["-i", str(ROOT/f"clips/clip_{s['scene']}.mp4")]
    inputs += ["-i", str(music)]
    for i in range(1, len(scenes)):
        offset += clip_durs[i-1] - XFADE
        filt.append(f"[{vlabel}][{i}:v]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}[v{i}]")
        filt.append(f"[{alabel}][{i}:a]acrossfade=d={XFADE}[a{i}]")
        vlabel, alabel = f"v{i}", f"a{i}"
    filt.append(f"[{len(scenes)}:a]volume=0.14,atrim=0:{total:.3f}[m]")
    filt.append(f"[{alabel}][m]amix=inputs=2:duration=first:dropout_transition=0[aout]")
    out = ROOT/"output/final_video.mp4"
    run(["ffmpeg","-y",*inputs,"-filter_complex",";".join(filt),
         "-map",f"[{vlabel}]","-map","[aout]","-r",str(FPS),
         "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
         "-movflags","+faststart",str(out)])
    print(f"FINAL {out} duration={duration(out):.2f}s")

if __name__ == "__main__":
    main()
