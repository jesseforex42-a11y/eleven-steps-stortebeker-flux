#!/usr/bin/env python3
"""Assemble ELEVEN STEPS (Störtebeker) 75s 1080p24fps FLUX.2 WIP Animatic with VO, TangoFlux SFX, and EBU R128 -14.0 LUFS mix."""
from __future__ import annotations

import asyncio
import gc
import json
import math
import os
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path("/mnt/d/03-ai-content-data/bounty-factory/builds/encode-2026-flux-eleven-steps")
KEY_DIR = ROOT / "keyframes"
TMP_DIR = Path("/tmp/eleven_steps_wip")
TMP_DIR.mkdir(parents=True, exist_ok=True)

OUT_MP4 = ROOT / "eleven_steps_wip_1080p.mp4"
OUT_SHEET = ROOT / "wip_video_contact_sheet.png"

# 10 cinematic beats (~76s total) matching SERIES_BIBLE_AND_STORYBOARD.md
SHOTS = [
    # (id, duration_s, motion, caption_top, vo_voice, vo_text, vo_delay_s)
    ("S01", 7.5, "push_in", "HAMBURG · GRASBROOK SCAFFOLD · 1401",
     "en-GB-RyanNeural", "Hamburg, fourteen oh one. Eleven chained sailors kneeling in the rain.", 1.0),
    ("S02", 8.0, "slow_right", "",
     "en-GB-RyanNeural", "Mayor Miles offers a cruel wager: walk past your crew without a head, and every man you pass lives.", 0.6),
    ("S03", 5.0, "whip_up", "",
     "en-US-AndrewNeural", "Then watch me walk.", 1.2),
    ("S04", 7.5, "pull_out", "SIX MONTHS EARLIER · NORTH SEA",
     "en-US-AndrewNeural", "Six months earlier, the Hanseatic League owned every port, every ship, and every coin on the Baltic.", 0.7),
    ("S05", 7.5, "push_fast", "",
     "en-US-AndrewNeural", "Until Klaus Störtebeker and the Equal Sharers struck from the storm fog.", 0.6),
    ("S06", 8.0, "slow_left", "",
     "en-US-AndrewNeural", "They built empires on empty bellies. We take their gold, and we split every ounce down to the deckhands.", 0.6),
    ("S07", 7.5, "crane_up", "THE LIKEDEELER · EQUAL SHARERS",
     "en-US-AndrewNeural", "Outlaws to the merchants. Legends to the coast.", 0.9),
    ("S08", 7.5, "push_in", "",
     "en-GB-SoniaNeural", "Klaus, Hamburg bought twenty warships and sealed Helgoland. It is a trap!", 0.7),
    ("S09", 8.0, "push_fast", "",
     "en-US-AndrewNeural", "Let them burn the sea. A crew like ours does not surrender.", 0.7),
    ("S10", 9.5, "slow_push_title", "ELEVEN STEPS · STÖRTEBEKER",
     "en-US-AndrewNeural", "One step... for every man who refused to kneel.", 0.8),
]


def run(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"CMD FAILED ({res.returncode}): {' '.join(cmd[:8])}\n{res.stderr[-800:]}")


async def synth_vo() -> list[tuple[str, float, Path]]:
    import edge_tts

    vo_files: list[tuple[str, float, Path]] = []
    t_cursor = 0.0
    for sid, dur, _, _, voice, text, delay in SHOTS:
        mp3 = TMP_DIR / f"vo_{sid}.mp3"
        wav = TMP_DIR / f"vo_{sid}.wav"
        rate = "-6%" if voice == "en-GB-RyanNeural" else "-4%"
        pitch = "-6Hz" if voice == "en-GB-RyanNeural" else ("-4Hz" if voice == "en-US-AndrewNeural" else "+0Hz")
        comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
        await comm.save(str(mp3))
        run(["ffmpeg", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(wav)])
        vo_files.append((sid, t_cursor + delay, wav))
        t_cursor += dur
    return vo_files


def gen_tangoflux_sfx() -> Path:
    """Generate 3 cinematic SFX beds via local TangoFlux on RTX 4090 and composite into full 76s SFX bed."""
    bed = TMP_DIR / "sfx_bed.wav"
    if bed.exists() and bed.stat().st_size > 1_000_000:
        print("[SFX] Reusing existing TangoFlux sfx_bed.wav", flush=True)
        return bed
    sfx_script = TMP_DIR / "run_tangoflux.py"
    sfx_script.write_text("""
import os, gc, torch, soundfile as sf
os.environ["HF_HOME"] = "/mnt/d/ai-models/huggingface-cache"
from tangoflux import TangoFluxInference

model = TangoFluxInference(name="declare-lab/TangoFlux")
cues = [
    ("sfx_rain_bell.wav", "heavy medieval harbor rainstorm at dusk, distant deep bronze church bell tolling, dark cinematic cello drone, moody atmosphere", 21),
    ("sfx_sea_battle.wav", "roaring North Sea ocean storm gale waves crashing on wooden sailing ship hull, distant naval cannons booming, creaking timber, dramatic epic percussion", 30),
    ("sfx_fire_climax.wav", "raging burning ship sails fire roar, clashing steel swords, dramatic thunderclap fading into tense heavy rain and slow footsteps on wet wood", 26),
]
for fname, prompt, dur in cues:
    audio = model.generate(prompt, steps=25, duration=dur)
    arr = audio.squeeze().cpu().numpy()
    if arr.ndim == 2:
        arr = arr.T
    sf.write(f"/tmp/eleven_steps_wip/{fname}", arr, 44100)
    print("TANGOFLUX OK:", fname, arr.shape, flush=True)
del model
gc.collect()
torch.cuda.empty_cache()
""")
    print("[SFX] Running TangoFlux on RTX 4090...", flush=True)
    res = subprocess.run(["/mnt/d/ai-models/tangoflux-venv/bin/python", str(sfx_script)], capture_output=True, text=True)
    print(res.stdout[-500:], flush=True)
    if res.returncode != 0:
        print("[SFX] TangoFlux failed, falling back to procedural cinema rain/thunder/drone:", res.stderr[-500:], flush=True)
        # Deterministic procedural storm/drone fallback if TangoFlux import differs
        bed = TMP_DIR / "sfx_bed.wav"
        run([
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "anoisesrc=color=brown:duration=77:sample_rate=48000,lowpass=f=420,highpass=f=60,volume=0.28",
            "-f", "lavfi", "-i", "sine=frequency=55:duration=77:sample_rate=48000,volume=0.14",
            "-f", "lavfi", "-i", "sine=frequency=82.4:duration=77:sample_rate=48000,volume=0.08",
            "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:normalize=0,aresample=48000,aformat=channel_layouts=stereo",
            str(bed),
        ])
        return bed

    # Crossfade the 3 TangoFlux stems into one seamless 76s 48kHz stereo cinema SFX bed!
    bed = TMP_DIR / "sfx_bed.wav"
    run([
        "ffmpeg", "-y",
        "-i", str(TMP_DIR / "sfx_rain_bell.wav"),
        "-i", str(TMP_DIR / "sfx_sea_battle.wav"),
        "-i", str(TMP_DIR / "sfx_fire_climax.wav"),
        "-filter_complex",
        "[0:a][1:a]acrossfade=d=1.5:c1=tri:c2=tri[a01];"
        "[a01][2:a]acrossfade=d=1.5:c1=tri:c2=tri,aresample=48000,aformat=channel_layouts=stereo,atrim=0:76.5[out]",
        "-map", "[out]", str(bed),
    ])
    return bed


def build_video_clips() -> Path:
    clips: list[Path] = []
    font_b = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    if not Path(font_b).exists():
        font_b = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

    for idx, (sid, dur, motion, caption, _, _, _) in enumerate(SHOTS):
        img = KEY_DIR / f"{sid}.png"
        clip = TMP_DIR / f"clip_{sid}.mp4"
        if clip.exists() and clip.stat().st_size > 50_000 and sid != "S10":
            clips.append(clip)
            print(f"[CLIP] {sid} cached", flush=True)
            continue
        frames = int(round(dur * 24))
        # Smooth subpixel Ken Burns zoompan at 1920x1080 24fps (upscale input to 2560x1440 first for razor smoothness!)
        if motion == "push_in":
            zp = f"zoompan=z='1+0.12*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
        elif motion == "pull_out":
            zp = f"zoompan=z='1.14-0.12*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
        elif motion == "push_fast":
            zp = f"zoompan=z='1+0.18*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
        elif motion == "slow_right":
            zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*on/{frames}':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
        elif motion == "slow_left":
            zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*(1-on/{frames})':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
        elif motion == "whip_up":
            zp = f"zoompan=z='1.05+0.16*on/{frames}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{frames})':d={frames}:s=1920x1080:fps=24"
        elif motion == "crane_up":
            zp = f"zoompan=z='1.12':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-0.8*on/{frames})':d={frames}:s=1920x1080:fps=24"
        else:  # slow_push_title (S10 cliffhanger -> engraved title card!)
            zp = f"zoompan=z='1+0.10*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"

        vf_parts = [
            "scale=2560:1440:flags=lanczos",
            zp,
            # Anamorphic 2.39:1 cinema letterbox bars (138px top & bottom) for authentic RTL prestige drama feel
            "drawbox=x=0:y=0:w=iw:h=120:color=black@0.98:t=fill",
            "drawbox=x=0:y=ih-120:w=iw:h=120:color=black@0.98:t=fill",
            "eq=contrast=1.05:saturation=1.04",
        ]
        if caption and sid != "S10":
            esc = caption.replace(":", "\\:").replace("'", "\\'")
            vf_parts.append(
                f"drawtext=fontfile={font_b}:text='{esc}':fontcolor=#F3EFE6:fontsize=30:"
                f"x=(w-text_w)/2:y=46:alpha='if(lt(t,0.6),t/0.6,if(lt(t,{dur-0.8}),1,({dur}-t)/0.8))'"
            )
        if sid == "S10":
            # Fade image to deep cinema black at t=5.4s and reveal bold engraved title card!
            vf_parts.append("fade=t=out:st=5.2:d=0.6")
            vf_parts.append(
                f"drawtext=fontfile={font_b}:text='ELEVEN STEPS':fontcolor=#F5EFE0:fontsize=84:"
                f"x=(w-text_w)/2:y=(h-text_h)/2-42:alpha='if(lt(t,5.8),0,min(1,(t-5.8)/0.6))'"
            )
            vf_parts.append(
                f"drawtext=fontfile={font_b}:text='STÖRTEBEKER  ·  AN RTL ORIGINAL SERIES CONCEPT':fontcolor=#D4A853:fontsize=26:"
                f"x=(w-text_w)/2:y=(h-text_h)/2+48:alpha='if(lt(t,6.2),0,min(1,(t-6.2)/0.6))'"
            )
            vf_parts.append(
                f"drawtext=fontfile={font_b}:text='WIP ANIMATIC · BLACK FOREST LABS FLUX.2-KLEIN-4B + TANGOFLUX · ALPHARAIL STUDIO':fontcolor=#9CA3AF:fontsize=18:"
                f"x=(w-text_w)/2:y=h-72:alpha='if(lt(t,6.4),0,min(1,(t-6.4)/0.6))'"
            )
            vf_parts.append(f"fade=t=out:st={dur-0.7}:d=0.7")
        else:
            if idx == 0:
                vf_parts.append("fade=t=in:st=0:d=0.6")
            vf_parts.append(f"fade=t=out:st={dur-0.25}:d=0.25")
            if idx > 0:
                vf_parts.append("fade=t=in:st=0:d=0.22")

        run([
            "ffmpeg", "-y", "-threads", "4",
            "-loop", "1", "-i", str(img),
            "-vf", ",".join(vf_parts),
            "-t", f"{dur:.2f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            str(clip),
        ])
        clips.append(clip)
        print(f"[CLIP] {sid} ({dur}s) ready", flush=True)

    concat_list = TMP_DIR / "concat.txt"
    concat_list.write_text("\n".join(f"file '{c}'" for c in clips) + "\n")
    raw_vid = TMP_DIR / "video_only.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(raw_vid)])
    return raw_vid


def mix_audio_and_mux(raw_vid: Path, sfx_bed: Path, vo_files: list[tuple[str, float, Path]]) -> None:
    # Build single VO track with adelay at exact shot timestamps
    # Input 0 = raw_vid, Input 1 = sfx_bed, Inputs 2..11 = VO wavs
    inputs = ["-i", str(sfx_bed)]
    fc_parts = []
    vo_labels = []
    for idx, (sid, start_s, wav) in enumerate(vo_files, start=2):
        inputs += ["-i", str(wav)]
        ms = int(round(start_s * 1000))
        lbl = f"v{idx}"
        fc_parts.append(f"[{idx}:a]adelay={ms}|{ms},volume=1.35[{lbl}]")
        vo_labels.append(f"[{lbl}]")

    # Mix all VO lines -> sidechain-duck SFX bed by ~12 dB under VO -> master to -14.0 LUFS EBU R128!
    fc_parts.append(f"{''.join(vo_labels)}amix=inputs={len(vo_labels)}:normalize=0[vo_raw]")
    fc_parts.append("[vo_raw]asplit=2[vo_sc][vo_mix]")
    fc_parts.append("[1:a]volume=0.45[sfx_lvl]")
    fc_parts.append("[sfx_lvl][vo_sc]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=350[sfx_duck]")
    fc_parts.append("[vo_mix][sfx_duck]amix=inputs=2:normalize=0,afade=t=in:st=0:d=0.6,afade=t=out:st=74.8:d=1.2,loudnorm=I=-14.0:TP=-1.5:LRA=7[aout]")

    run([
        "ffmpeg", "-y", "-threads", "4",
        "-i", str(raw_vid),
        *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        str(OUT_MP4),
    ])
    print(f"[MASTER] {OUT_MP4} ({OUT_MP4.stat().st_size/1e6:.2f} MB)", flush=True)

    # Generate 3x3 visual verification contact sheet
    run([
        "ffmpeg", "-y", "-i", str(OUT_MP4),
        "-vf", "fps=9/75,scale=640:360,tile=3x3:padding=8:margin=8:color=0x0B1014",
        "-frames:v", "1", str(OUT_SHEET),
    ])
    print(f"[SHEET] {OUT_SHEET}", flush=True)


def main() -> None:
    t0 = time.time()
    print("[VO] Synthesizing English dramatic voiceover...", flush=True)
    vo_files = asyncio.run(synth_vo())
    sfx_bed = gen_tangoflux_sfx()
    raw_vid = build_video_clips()
    mix_audio_and_mux(raw_vid, sfx_bed, vo_files)
    shutil.rmtree(TMP_DIR, ignore_errors=True)
    print(f"[ALL DONE] Built ELEVEN STEPS WIP 1080p animatic in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
